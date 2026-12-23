import argparse
import gc
import importlib.util
import json
import os
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


TELA_ROOT = Path(__file__).resolve().parent.parent
TELA_BIN_DIR = TELA_ROOT / "bin"
if TELA_BIN_DIR.is_dir():
    os.environ["PATH"] = str(TELA_BIN_DIR) + os.pathsep + os.environ.get("PATH", "")


def _discover_comfy_code_root(comfy_models: Path | None = None) -> Path:
    candidates = []
    if comfy_models is not None:
        candidates.append(comfy_models.parent)
    py_root = Path(sys.executable).resolve().parent.parent
    candidates += [
        py_root / "ComfyUI",
        TELA_ROOT.parent / "ComfyUI_windows_portable" / "ComfyUI",
        TELA_ROOT.parent / "ComfyUI",
    ]
    if os.name == "nt":
        if TELA_ROOT.anchor:
            anc = Path(TELA_ROOT.anchor)
            candidates += [
                anc / "ComfyUI_windows_portable" / "ComfyUI",
                anc / "ComfyUI",
            ]
        for drv in ("D:\\", "C:\\", "E:\\", "F:\\"):
            dp = Path(drv)
            candidates += [
                dp / "ComfyUI_windows_portable" / "ComfyUI",
                dp / "ComfyUI",
            ]
    else:
        candidates += [
            Path("/workspace/ComfyUI"),
            Path("/root/ComfyUI"),
            Path("/opt/ComfyUI"),
            Path.home() / "ComfyUI",
        ]
    for c in candidates:
        try:
            if (c / "comfy").is_dir():
                return c
        except Exception:
            pass
    return py_root / "ComfyUI"


DEFAULT_COMFY_ROOT = _discover_comfy_code_root()
COMFY_ROOT = DEFAULT_COMFY_ROOT
TELA_MODELS = Path(os.environ.get("TELA_MODELS", str(TELA_ROOT / "models")))
COMFY_MODELS = Path(os.environ.get("COMFYUI_MODELS", str(DEFAULT_COMFY_ROOT / "models")))
COMFY_ROOT = _discover_comfy_code_root(COMFY_MODELS)


def apply_job_paths(job: dict) -> None:
    global COMFY_ROOT, TELA_MODELS, COMFY_MODELS
    if job.get("tela_models_dir"):
        TELA_MODELS = Path(str(job["tela_models_dir"]).strip())
    if job.get("comfy_models_dir"):
        COMFY_MODELS = Path(str(job["comfy_models_dir"]).strip())
    COMFY_ROOT = _discover_comfy_code_root(COMFY_MODELS)

DEFAULT_UPSCALER_NAME = "minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors"
DEFAULT_STAGE1_SCHEDULER = "beta"
DEFAULT_STAGE2_SIGMAS = "0.9035, 0.6316, 0.3158, 0.0000"

# 1-to-1 mapping from Tela C++ HSVD NVFP4 checkpoints to ComfyUI INT8 diffusion models
NVFP4_TO_COMFY_DIFFUSION = {
    "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors": "Minimax-h3_Singularity_ref2va_v2_pruned_int8_convrot_r2.safetensors",
    "MiniMax-H3_DenoMix_ref2va_v3_nvfp4.safetensors": "MiniMax-H3_DenoMix_ref2va_pruned_int8_v3.safetensors",
    "minimax_h3_hybrid_fl2va_ref2va_b20-49_nvfp4.safetensors": "minimax_h3_hybrid_fl2va_ref2va_b20-49-int8.safetensors",
    "minimax_h3_image_nvfp4.safetensors": "minimax_h3_image_pruned_int8_convrot.safetensors",
}


def log_out(msg: str) -> None:
    print(msg, flush=True)


def preflight_comfy_vram_check(comfy_api_url: str = "http://127.0.0.1:8188", auto_free: bool = True) -> None:
    """
    Checks if a local ComfyUI instance is holding GPU VRAM:
    - If ComfyUI is completely idle (0 running & 0 pending jobs) and auto_free is True, politely invokes
      ComfyUI's official `/free` endpoint so cached VRAM is released before 2-Stage rendering starts.
    - If ComfyUI is actively executing another workflow simultaneously, warns the user clearly
      about GPU VRAM contention without interrupting ComfyUI.
    """
    base_url = (comfy_api_url or "http://127.0.0.1:8188").strip().rstrip("/")
    if not base_url:
        return
    try:
        req = urllib.request.Request(f"{base_url}/queue", method="GET")
        with urllib.request.urlopen(req, timeout=1.2) as resp:
            q_data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return

    running = q_data.get("queue_running") or []
    pending = q_data.get("queue_pending") or []
    if running or pending:
        log_out(
            f"⚠ คำเตือนสำคัญ: พบว่า ComfyUI ({base_url}) กำลังเรนเดอร์งานอื่นอยู่พร้อมกันบนการ์ดจอใบเดียวกัน! "
            "การแย่ง VRAM 16 GB พร้อมกัน 2 โปรแกรมจะทำให้ความเร็วตก 5–10 เท่าหรือค้างใน Stage 2 (แนะนำให้รอ ComfyUI เสร็จก่อนครับ)"
        )
        return

    if not auto_free:
        return

    try:
        body = json.dumps({"unload_models": True, "free_memory": True}).encode("utf-8")
        free_req = urllib.request.Request(
            f"{base_url}/free",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(free_req, timeout=2.5):
            pass
        time.sleep(0.35)
        log_out(f"ℹ คืนพื้นที่ VRAM ที่ค้างอยู่ใน ComfyUI ({base_url} สถานะว่าง) ให้อัตโนมัติแล้ว เพื่อให้เรนเดอร์เต็มความเร็ว")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Reference Media Loaders (Image / Audio / Video -> ComfyUI Tensor Contracts)
# ---------------------------------------------------------------------------
def load_image_tensor(path_str: str, torch_mod):
    with Image.open(path_str) as im:
        im_fixed = ImageOps.exif_transpose(im).convert("RGB")
        arr = np.asarray(im_fixed, dtype=np.float32) / 255.0
    return torch_mod.from_numpy(np.ascontiguousarray(arr)).unsqueeze(0)  # [1, H, W, 3]


def decode_audio_f32_stereo(path_str: str, rate: int = 48000) -> np.ndarray:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        path_str,
        "-vn",
        "-f",
        "f32le",
        "-acodec",
        "pcm_f32le",
        "-ar",
        str(rate),
        "-ac",
        "2",
        "-",
    ]
    res = subprocess.run(
        cmd,
        capture_output=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if res.returncode != 0 or not res.stdout:
        return np.zeros((0, 2), dtype=np.float32)
    n_floats = (len(res.stdout) // 8) * 2
    pcm = np.frombuffer(res.stdout[: n_floats * 4], dtype=np.float32).copy().reshape(-1, 2)
    return np.ascontiguousarray(pcm)


def load_audio_dict(path_str: str, torch_mod, rate: int = 48000) -> dict:
    pcm = decode_audio_f32_stereo(path_str, rate)
    if pcm.shape[0] == 0:
        raise RuntimeError(f"ไม่สามารถอ่านไฟล์เสียงอ้างอิงได้: {path_str}")
    waveform = torch_mod.from_numpy(np.ascontiguousarray(pcm.T)).unsqueeze(0)  # [1, 2, Samples]
    return {"waveform": waveform, "sample_rate": rate}


def load_video_tensor_and_audio(path_str: str, torch_mod) -> tuple[object, dict | None]:
    probe_cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height",
        "-of",
        "json",
        path_str,
    ]
    pr = subprocess.run(
        probe_cmd,
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if pr.returncode != 0:
        raise RuntimeError(f"ffprobe failed on reference video: {path_str}")
    info = json.loads(pr.stdout or "{}")
    streams = info.get("streams") or []
    if not streams:
        raise RuntimeError(f"No video stream in reference video: {path_str}")
    w = int(streams[0]["width"])
    h = int(streams[0]["height"])

    v_cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        path_str,
        "-r",
        "24",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    vr = subprocess.run(
        v_cmd,
        capture_output=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if vr.returncode != 0 or not vr.stdout:
        raise RuntimeError(f"ffmpeg failed decoding reference video: {path_str}")
    frame_bytes = w * h * 3
    n_frames = len(vr.stdout) // frame_bytes
    if n_frames < 1:
        raise RuntimeError(f"Reference video contains 0 frames: {path_str}")
    rgb_u8 = np.frombuffer(vr.stdout[: n_frames * frame_bytes], dtype=np.uint8).reshape(n_frames, h, w, 3)
    frames_t = torch_mod.from_numpy(np.ascontiguousarray(rgb_u8, dtype=np.float32) / 255.0)

    pcm = decode_audio_f32_stereo(path_str, 48000)
    aud_dict = None
    if pcm.shape[0] > 0:
        aud_dict = {
            "waveform": torch_mod.from_numpy(np.ascontiguousarray(pcm.T)).unsqueeze(0),
            "sample_rate": 48000,
        }
    return frames_t, aud_dict


def write_wav_f32(wav_path: Path, pcm: np.ndarray, sample_rate: int) -> None:
    if pcm.ndim == 1:
        pcm = pcm[:, None]
    channels = int(pcm.shape[1])
    pcm_c = np.ascontiguousarray(pcm, dtype=np.float32)
    raw_bytes = pcm_c.tobytes()
    bits_per_sample = 32
    byte_rate = sample_rate * channels * (bits_per_sample // 8)
    block_align = channels * (bits_per_sample // 8)
    data_size = len(raw_bytes)
    fmt_chunk = struct.pack(
        "<4sIHHIIHH",
        b"fmt ",
        16,
        3,
        channels,
        sample_rate,
        byte_rate,
        block_align,
        bits_per_sample,
    )
    data_hdr = struct.pack("<4sI", b"data", data_size)
    riff_hdr = struct.pack("<4sI4s", b"RIFF", 4 + len(fmt_chunk) + len(data_hdr) + data_size, b"WAVE")
    with open(wav_path, "wb") as f:
        f.write(riff_hdr)
        f.write(fmt_chunk)
        f.write(data_hdr)
        f.write(raw_bytes)


# ---------------------------------------------------------------------------
# Model Path Resolvers
# ---------------------------------------------------------------------------
def resolve_comfy_diffusion_model(checkpoint_name: str) -> Path:
    ckpt = (checkpoint_name or "").strip()
    mapped = NVFP4_TO_COMFY_DIFFUSION.get(ckpt, "")
    if mapped:
        for root in (COMFY_MODELS / "diffusion_models", TELA_MODELS / "diffusion_models"):
            cand = root / mapped
            if cand.is_file():
                log_out(f"ℹ จับคู่โมเดลสำหรับ 2-Stage ComfyUI Pipeline: {ckpt} → {cand.name}")
                return cand

    p_direct = Path(ckpt)
    if p_direct.is_file() and not ckpt.lower().endswith("_nvfp4.safetensors"):
        return p_direct

    for root in (COMFY_MODELS / "diffusion_models", TELA_MODELS / "diffusion_models"):
        if not root.is_dir():
            continue
        cand = root / ckpt
        if cand.is_file() and not cand.name.lower().endswith("_nvfp4.safetensors"):
            return cand
        for sub in root.rglob(Path(ckpt).name):
            if sub.is_file() and not sub.name.lower().endswith("_nvfp4.safetensors"):
                return sub

    raise FileNotFoundError(
        f"ไม่พบไฟล์โมเดล Diffusion สำหรับ ComfyUI 2-Stage ที่ตรงกับ '{ckpt}' ใน {COMFY_MODELS / 'diffusion_models'}"
    )


def resolve_qwen_text_encoder() -> Path:
    pref_names = [
        "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
        "qwen3vl_32b_minimax_h3_fp8_e4m3fn.safetensors",
        "qwen3vl_32b_minimax_h3_bf16.safetensors",
    ]
    roots = [COMFY_MODELS / "text_encoders", TELA_MODELS / "text_encoders", COMFY_MODELS / "clip"]
    for name in pref_names:
        for r in roots:
            cand = r / name
            if cand.is_file():
                return cand
    for r in roots:
        if r.is_dir():
            for f in sorted(r.glob("*qwen3*minimax*.safetensors")):
                return f
    raise FileNotFoundError(
        f"ไม่พบโมเดล Text Encoder (qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) ใน {COMFY_MODELS / 'text_encoders'}"
    )


def resolve_video_or_image_vae(out_kind: str, checkpoint_name: str) -> Path:
    low_ck = (checkpoint_name or "").lower()
    roots = [COMFY_MODELS / "vae", TELA_MODELS / "vae"]
    if out_kind == "image":
        if "p-h3-image" in low_ck or "ph3" in low_ck:
            pref_names = [
                "p-h3-image_vae_int8_convrot.safetensors",
                "minimax_h3_image_vae_fp16.safetensors",
                "ostris_h3_image_vae_fp16.safetensors",
                "minimax_h3_video_vae_int8_convrot.safetensors",
                "minimax_h3_video_vae_fp16.safetensors",
            ]
        else:
            pref_names = [
                "minimax_h3_image_vae_fp16.safetensors",
                "ostris_h3_image_vae_fp16.safetensors",
                "minimax_h3_video_vae_int8_convrot.safetensors",
                "minimax_h3_video_vae_fp16.safetensors",
            ]
    else:
        pref_names = [
            "minimax_h3_video_vae_int8_convrot.safetensors",
            "minimax_h3_mt_video_vae_int8_convrot.safetensors",
            "minimax_h3_video_vae_fp16.safetensors",
        ]

    for name in pref_names:
        for r in roots:
            cand = r / name
            if cand.is_file():
                return cand
    raise FileNotFoundError(f"ไม่พบไฟล์ MiniMax-H3 VAE ใน {COMFY_MODELS / 'vae'}")


def resolve_audio_vae() -> Path:
    pref_names = [
        "minimax_h3_audio_vae_fp32.safetensors",
        "minimax_h3_audio_vae_fp16.safetensors",
    ]
    for name in pref_names:
        for r in (COMFY_MODELS / "vae", TELA_MODELS / "vae"):
            cand = r / name
            if cand.is_file():
                return cand
    raise FileNotFoundError(
        f"ไม่พบไฟล์ Audio VAE (minimax_h3_audio_vae_fp32.safetensors) ใน {COMFY_MODELS / 'vae'}"
    )


def resolve_upscaler_path(model_name: str) -> Path:
    for r in (COMFY_MODELS / "latent_upscale_models", TELA_MODELS / "latent_upscale_models"):
        cand = r / model_name
        if cand.is_file():
            return cand
    raise FileNotFoundError(
        f"ไม่พบไฟล์โมเดล Latent Upscaler '{model_name}' ใน {COMFY_MODELS / 'latent_upscale_models'}"
    )


def parse_shift_pair(shift_str: str, default_v: float = 12.0, default_a: float = 3.0) -> tuple[float, float]:
    s = (shift_str or "").strip()
    if not s:
        return default_v, default_a
    if "/" in s:
        p1, p2 = s.split("/", 1)
        try:
            return float(p1.strip()), float(p2.strip())
        except Exception:
            return default_v, default_a
    try:
        v = float(s)
        return v, v
    except Exception:
        return default_v, default_a


# ---------------------------------------------------------------------------
# ComfyUI Native Engine Bootstrap (Full DynamicVRAM + ModelPatcherDynamic)
# ---------------------------------------------------------------------------
def bootstrap_comfy_runtime(extra_lora_dirs: list[str]) -> None:
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("DO_NOT_TRACK", "1")
    if os.name == "nt":
        os.environ.setdefault("MIMALLOC_PURGE_DELAY", "0")
        os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")

    if str(COMFY_ROOT) not in sys.path:
        sys.path.insert(0, str(COMFY_ROOT))

    # Step 1: Must run BEFORE torch is imported (installs cudaMallocAsync + aimdo CUDA detour hooks)
    import cuda_malloc  # noqa: F401
    from comfy.cli_args import args, enables_dynamic_vram
    import comfy_aimdo.control

    if enables_dynamic_vram():
        headroom = None if args.reserve_vram is None else int(args.reserve_vram * 1024**3)
        comfy_aimdo.control.init(
            simple_vram_headroom=headroom,
            nvml_pressure=not args.disable_nvml_pressure,
        )

    import folder_paths

    folder_map = {
        "diffusion_models": [COMFY_MODELS / "diffusion_models", TELA_MODELS / "diffusion_models"],
        "text_encoders": [COMFY_MODELS / "text_encoders", TELA_MODELS / "text_encoders"],
        "vae": [COMFY_MODELS / "vae", TELA_MODELS / "vae"],
        "latent_upscale_models": [COMFY_MODELS / "latent_upscale_models", TELA_MODELS / "latent_upscale_models"],
        "loras": [COMFY_MODELS / "loras", TELA_MODELS / "loras"] + [Path(p) for p in (extra_lora_dirs or []) if p],
    }
    for key, dirs in folder_map.items():
        for d in dirs:
            if d.is_dir():
                folder_paths.add_model_folder_path(key, str(d))

    # Step 2: Activate comfy-aimdo per-device DynamicVRAM & switch CoreModelPatcher -> ModelPatcherDynamic
    #         (Matches ComfyUI main.py lines 294-323: enables zero-copy ModelMMAP + 2-stream async prefetch!)
    import comfy.memory_management
    import comfy.model_management
    import comfy.model_patcher

    dyn_supported = comfy.model_management.is_nvidia() or (
        comfy.model_management.is_amd() and comfy.model_management.rocm_version >= (7, 14)
    )
    if args.enable_dynamic_vram or (enables_dynamic_vram() and dyn_supported):
        try:
            aimdo_ok = comfy_aimdo.control.init_devices(
                (d.index, int(args.vram_headroom * 1024**3))
                for d in comfy.model_management.get_all_torch_devices()
            )
        except TypeError:
            aimdo_ok = comfy_aimdo.control.init_devices(
                d.index for d in comfy.model_management.get_all_torch_devices()
            )
        if aimdo_ok:
            comfy_aimdo.control.set_log_warning()
            comfy.model_patcher.CoreModelPatcher = comfy.model_patcher.ModelPatcherDynamic
            comfy.memory_management.aimdo_enabled = True
            log_out("ℹ เปิดระบบ DynamicVRAM (comfy-aimdo · ModelPatcherDynamic · Async 2-Stream Prefetch) สำเร็จ")


def load_upscaler_custom_node():
    node_py = (
        COMFY_ROOT
        / "custom_nodes"
        / "Comfyui_Minimax_h3_latent_Upscaler"
        / "nodes"
        / "minimax_h3_latent_upscaler_3d.py"
    )
    if not node_py.is_file():
        return None
    spec = importlib.util.spec_from_file_location("comfyui_minimax_h3_latent_upscaler_3d", str(node_py))
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_two_stage_workflow(job: dict) -> Path:
    t_total = time.monotonic()
    apply_job_paths(job)
    preflight_comfy_vram_check(
        comfy_api_url=str(job.get("comfy_api_url") or "http://127.0.0.1:8188"),
        auto_free=bool(job.get("auto_free_comfy_vram", True)),
    )
    bootstrap_comfy_runtime(job.get("lora_dirs") or [])

    import torch

    with torch.inference_mode():
        return _run_two_stage_workflow_inner(job, t_total)


def _run_two_stage_workflow_inner(job: dict, t_total: float) -> Path:
    import torch
    import folder_paths
    import node_helpers
    import comfy.ldm.modules.attention
    import comfy.model_management
    import comfy.nested_tensor
    import comfy.quant_ops
    import comfy.sample
    import comfy.samplers
    import comfy.sd
    import comfy.utils

    from comfy_extras.nodes_audio import VAEDecodeAudio
    from comfy_extras.nodes_custom_sampler import (
        BasicGuider,
        BasicScheduler,
        CFGGuider,
        KSamplerSelect,
        ManualSigmas,
        RandomNoise,
    )
    from comfy_extras.nodes_lt import LTXVConcatAVLatent, LTXVSeparateAVLatent
    from comfy_extras.nodes_minimax_h3 import (
        MiniMaxH3AddGuide,
        MiniMaxH3ImageConditioning,
        MiniMaxH3ImageToVideo,
        MiniMaxH3ReferenceToVideo,
        MiniMaxH3SigmaShift,
        PH3ImageConditioning,
        _empty_av_latent,
        _resize,
        temporal_shape,
    )
    from comfy_extras.nodes_model_advanced import ModelAttentionBackend
    from comfy_extras.nodes_sparse_attention import BlockSparseAttention

    out_kind = (job.get("out_kind") or "video").strip()
    tab = (job.get("tab") or "ref2va").strip()
    prompt = job.get("prompt") or ""
    seed = int(job["seed"])
    frames = int(job["frames"])
    w1, h1 = int(job["stage1_w"]), int(job["stage1_h"])
    w2, h2 = int(job["stage2_w"]), int(job["stage2_h"])
    cfg = float(job.get("cfg_scale") or 1.0)
    audio_mode = (job.get("audio_mode") or "generate").strip().lower()
    spark_on = bool(job.get("spark", True))
    ref_image_size = (job.get("ref_image_size") or "match").strip()
    if ref_image_size not in ("match", "max"):
        ref_image_size = "match"

    # Resolve all model files upfront
    unet_path = resolve_comfy_diffusion_model(job.get("checkpoint") or "")
    clip_path = resolve_qwen_text_encoder()
    vae_path = resolve_video_or_image_vae(out_kind, unet_path.name)
    audio_vae_path = resolve_audio_vae() if out_kind == "video" else None
    upscaler_name = (job.get("upscaler_model") or DEFAULT_UPSCALER_NAME).strip()
    upscaler_path = resolve_upscaler_path(upscaler_name)

    if job.get("refmods"):
        log_out("ℹ หมายเหตุ: RefMod รองรับเฉพาะโหมด 1-Stage (Tela C++) — ในโหมด 2-Stage แนะนำใช้ภาพอ้างอิง <Picture 1..N> และเสียงอ้างอิง <Audio 1..N> ครับ")

    ref_image_paths = [p for p in (job.get("ref_images") or []) if p]
    ref_video_paths = [p for p in (job.get("ref_videos") or []) if p]
    ref_audio_paths = [p for p in (job.get("ref_audios") or []) if p]
    first_frame_path = (job.get("first_frame") or "").strip()
    last_frame_path = (job.get("last_frame") or "").strip()

    # -----------------------------------------------------------------------
    # Phase 1: Qwen3-VL Text/Multimodal Conditioning + Reference VAE Encoding
    #          Load VAEs ONLY if visual/audio references exist so Phase 1 stays ultra-lean!
    # -----------------------------------------------------------------------
    log_out("[T2S_ENCODE]")
    log_out(f"▶ [เตรียมข้อมูล] โหลด Text Encoder ({clip_path.name})...")
    t_enc = time.monotonic()

    need_cond_video_vae = bool(ref_image_paths or ref_video_paths or first_frame_path or last_frame_path)
    need_cond_audio_vae = bool(
        out_kind == "video" and audio_mode != "none" and (ref_audio_paths or ref_video_paths)
    )

    cond_video_vae = None
    if need_cond_video_vae:
        vae_sd, vae_meta = comfy.utils.load_torch_file(str(vae_path), safe_load=True, return_metadata=True)
        cond_video_vae = comfy.sd.VAE(sd=vae_sd, metadata=vae_meta)
        del vae_sd

    cond_audio_vae = None
    if need_cond_audio_vae and audio_vae_path is not None:
        avae_sd, avae_meta = comfy.utils.load_torch_file(str(audio_vae_path), safe_load=True, return_metadata=True)
        cond_audio_vae = comfy.sd.VAE(sd=avae_sd, metadata=avae_meta)
        del avae_sd

    clip = comfy.sd.load_clip(
        ckpt_paths=[str(clip_path)],
        embedding_directory=folder_paths.get_folder_paths("embeddings"),
        clip_type=comfy.sd.CLIPType.MINIMAX,
    )

    positive_s1 = None
    positive_s2 = None
    stage1_latent = None

    if out_kind == "image":
        img_dict = {
            f"image_{idx}": load_image_tensor(p, torch)
            for idx, p in enumerate(ref_image_paths, 1)
        }
        if "p-h3-image" in unet_path.name.lower() or "ph3" in unet_path.name.lower():
            cond_out = PH3ImageConditioning.execute(
                clip=clip,
                prompt=prompt,
                width=w1,
                height=h1,
                vae=cond_video_vae,
                images=img_dict or None,
            )
        else:
            cond_out = MiniMaxH3ImageConditioning.execute(
                clip=clip,
                prompt=prompt,
                width=w1,
                height=h1,
                vae=cond_video_vae,
                images=img_dict or None,
            )
        positive_s1 = cond_out[0]
        positive_s2 = positive_s1
        stage1_latent = cond_out[1]
    elif tab == "t2v" and (first_frame_path or last_frame_path or not (ref_image_paths or ref_video_paths or ref_audio_paths)):
        ff_t = load_image_tensor(first_frame_path, torch) if first_frame_path else None
        lf_t = load_image_tensor(last_frame_path, torch) if last_frame_path else None
        cond_out = MiniMaxH3ImageToVideo.execute(
            clip=clip,
            vae=cond_video_vae,
            prompt=prompt,
            width=w1,
            height=h1,
            length=frames,
            first_frame=ff_t,
            last_frame=lf_t,
        )
        positive_s1 = cond_out[0]
        stage1_latent = cond_out[1]

        if (ff_t is not None or lf_t is not None) and cond_video_vae is not None:
            _, frame_count_aligned = _empty_av_latent(w2, h2, frames)
            kf_s2 = []
            if ff_t is not None:
                im_s2 = _resize(ff_t[:1], w2, h2, "disabled")
                kf_s2.append({"resolved_frame_index": 0, "latent": cond_video_vae.encode(im_s2)})
            if lf_t is not None:
                im_s2 = _resize(lf_t[:1], w2, h2, "center")
                kf_s2.append({"resolved_frame_index": frame_count_aligned - 1, "latent": cond_video_vae.encode(im_s2)})
            positive_s2 = node_helpers.conditioning_set_values(positive_s1, {"minimax_keyframes": kf_s2})
        else:
            positive_s2 = positive_s1

        if audio_mode == "forced" and len(ref_audio_paths) == 1 and cond_audio_vae is not None:
            forced_aud = load_audio_dict(ref_audio_paths[0], torch, 48000)
            positive_s1 = MiniMaxH3AddGuide.execute(
                positive=positive_s1,
                latent=stage1_latent,
                frame_idx=0,
                audio_vae=cond_audio_vae,
                audio=forced_aud,
            )[0]
            positive_s2 = MiniMaxH3AddGuide.execute(
                positive=positive_s2,
                latent=stage1_latent,
                frame_idx=0,
                audio_vae=cond_audio_vae,
                audio=forced_aud,
            )[0]
    else:
        ref_imgs_dict = {
            f"ref_image_{idx}": load_image_tensor(p, torch)
            for idx, p in enumerate(ref_image_paths, 1)
        }
        ref_vids_dict = {}
        ref_vid_auds_dict = {}
        for idx, vp in enumerate(ref_video_paths, 1):
            vf_t, va_d = load_video_tensor_and_audio(vp, torch)
            ref_vids_dict[f"ref_video_{idx}"] = vf_t
            if va_d is not None and audio_mode != "none":
                ref_vid_auds_dict[f"ref_video_audio_{idx}"] = va_d

        use_forced_guide_audio = (
            audio_mode == "forced" and len(ref_audio_paths) == 1 and not ref_video_paths
        )
        ref_auds_dict = {}
        if audio_mode != "none" and not use_forced_guide_audio:
            for idx, ap in enumerate(ref_audio_paths, 1):
                ref_auds_dict[f"ref_audio_{idx}"] = load_audio_dict(ap, torch, 48000)

        cond_out = MiniMaxH3ReferenceToVideo.execute(
            clip=clip,
            prompt=prompt,
            width=w1,
            height=h1,
            length=frames,
            ref_image_size=ref_image_size,
            vae=cond_video_vae,
            audio_vae=cond_audio_vae,
            ref_images=ref_imgs_dict or None,
            ref_videos=ref_vids_dict or None,
            ref_video_audios=ref_vid_auds_dict or None,
            ref_audios=ref_auds_dict or None,
        )
        positive_s1 = cond_out[0]
        stage1_latent = cond_out[1]

        if use_forced_guide_audio and cond_audio_vae is not None:
            forced_aud = load_audio_dict(ref_audio_paths[0], torch, 48000)
            positive_s1 = MiniMaxH3AddGuide.execute(
                positive=positive_s1,
                latent=stage1_latent,
                frame_idx=0,
                audio_vae=cond_audio_vae,
                audio=forced_aud,
            )[0]

        positive_s2 = positive_s1

    negative_cond = None
    if cfg > 1.0:
        negative_cond = clip.encode_from_tokens_scheduled(clip.tokenize(""))

    # Completely unload Qwen3-VL AND conditioning VAEs so ONLY the DiT occupies RAM/VRAM in Phases 2-5
    del clip, cond_video_vae, cond_audio_vae
    comfy.model_management.unload_all_models()
    comfy.model_management.cleanup_models_gc()
    comfy.model_management.soft_empty_cache()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()

    enc_sec = time.monotonic() - t_enc
    log_out(f"✔ [เตรียมข้อมูล] เข้ารหัส Qwen3-VL & ไฟล์อ้างอิงเสร็จใน {enc_sec:.1f}s")

    # -----------------------------------------------------------------------
    # Phase 2: Load Diffusion Model + LoRAs + SigmaShift + Kitchen & Sol-Attn
    # -----------------------------------------------------------------------
    log_out("[T2S_LOAD_DIT]")
    log_out(f"▶ [โหลดโมเดลหลัก] UNETLoader: {unet_path.name}")
    t_load = time.monotonic()
    model = comfy.sd.load_diffusion_model(str(unet_path))

    loras = job.get("loras") or []
    for lr in loras:
        l_path = (lr.get("path") or "").strip()
        if not l_path:
            continue
        l_strength = float(lr.get("strength", 1.0))
        if l_strength == 0.0:
            continue
        log_out(f"  + LoraLoaderModelOnly: {Path(l_path).name} (strength={l_strength:g})")
        lora_sd = comfy.utils.load_torch_file(l_path, safe_load=True)
        model, _ = comfy.sd.load_lora_for_models(model, None, lora_sd, l_strength, 0.0)
        del lora_sd

    default_sv = (
        1.0
        if ("p-h3-image" in unet_path.name.lower() or "ph3" in unet_path.name.lower())
        else (3.0 if out_kind == "image" else 12.0)
    )
    default_sa = 1.0 if default_sv == 1.0 else 3.0
    shift_v, shift_a = parse_shift_pair(job.get("shift") or "", default_sv, default_sa)
    model_shifted = MiniMaxH3SigmaShift.execute(model, shift_v, shift_a)[0]

    has_kitchen_int8 = bool(comfy.ldm.modules.attention.COMFY_KITCHEN_INT8_ATTENTION_IS_AVAILABLE)
    attn_backend_name = "comfy kitchen attention" if has_kitchen_int8 else "pytorch attention"
    model_dense = ModelAttentionBackend.execute(model_shifted, attn_backend_name)[0]

    # Patch MiniMax-H3 token-wise MLP (fc1 -> SwiGLU -> fc2) to run in 24,576-token slices whenever
    # sequence length > 85,000 tokens (e.g. Stage 2 >= 0.85 MP @ 15s, such as 1.50 MP = ~162k tokens).
    # Stage 1 (<= 85k tokens) runs unchunked at full native GEMM speed, while Stage 2 1.50+ MP drops
    # single-layer FFN activation peak from ~16.2 GB down to ~2.4 GB so 16 GB GPUs never stall!
    MLP_CHUNK_THRESHOLD = 85000
    MLP_CHUNK_TOKENS = 24576
    diffusion_obj = model_dense.get_model_object("diffusion_model")
    if hasattr(diffusion_obj, "blocks"):
        model_dense = model_dense.clone()
        for blk_idx, blk in enumerate(diffusion_obj.blocks):
            mlp_mod = getattr(blk, "mlp", None)
            if mlp_mod is not None and hasattr(mlp_mod, "fc1") and hasattr(mlp_mod, "fc2"):
                def _make_chunked_mlp(m_ref):
                    def _chunked_mlp_fwd(x_in):
                        n_tok = x_in.shape[0]
                        if n_tok <= MLP_CHUNK_THRESHOLD:
                            return comfy.ops.linear_input_act(m_ref.fc2, m_ref.fc1(x_in), "swiglu")
                        out_buf = torch.empty_like(x_in)
                        for s0 in range(0, n_tok, MLP_CHUNK_TOKENS):
                            s1 = min(n_tok, s0 + MLP_CHUNK_TOKENS)
                            out_buf[s0:s1] = comfy.ops.linear_input_act(
                                m_ref.fc2, m_ref.fc1(x_in[s0:s1]), "swiglu"
                            )
                        return out_buf
                    return _chunked_mlp_fwd

                model_dense.add_object_patch(
                    f"diffusion_model.blocks.{blk_idx}.mlp.forward",
                    _make_chunked_mlp(mlp_mod),
                )

    has_sol_attn = bool(
        torch.cuda.is_available()
        and comfy.quant_ops.ck.sol_attn_is_available(torch.device("cuda"))
    )

    # Estimate Stage 2 video token count (`T_lat * (H2/32) * (W2/32)`) to guard 16 GB VRAM at >=1.3 MP 15s
    _, s2_lat_t, _ = temporal_shape(frames) if out_kind == "video" else (1, 1, 0)
    s2_video_tokens = s2_lat_t * max(1, (h2 // 16 + 1) // 2) * max(1, (w2 // 16 + 1) // 2)
    total_vram_mb = (
        comfy.model_management.get_total_memory(comfy.model_management.get_torch_device()) // (1024 * 1024)
        if torch.cuda.is_available()
        else 0
    )

    if out_kind == "video" and has_sol_attn and spark_on:
        # Spark Attention ON -> Native ComfyUI BlockSparseAttention (sol-attn, 4K-chunked QKV producer, exact audio/text/ref sinks)
        model_exec_s1 = BlockSparseAttention.execute(
            model=model_dense,
            selection={"selection": "sol-attn", "tau": 1.3},
            start_percent=0.15,
            end_percent=1.0,
            dense_blocks="",
            min_tokens=12288,
            extra_tokens=256,
            sink_conditioning="exact_kv_and_rows",
            verbose=False,
        )[0]
        model_exec_s2 = model_exec_s1
        attn_desc = f"{attn_backend_name} + Sol-Attn 4K-Chunked (Spark ON)"
    elif out_kind == "video" and has_sol_attn and s2_video_tokens >= 125000 and 0 < total_vram_mb <= 18500:
        # Spark Attention OFF, but Stage 2 sequence is huge (>=1.25 MP @ 15s = 125k-165k+ tokens) on a 16 GB GPU:
        # Keep Stage 1 100% dense, and use ultra-tight tau=0.95 4K-chunked Sol-Attn in Stage 2 to avoid the 8 GB dense QKV spill!
        model_exec_s1 = model_dense
        model_exec_s2 = BlockSparseAttention.execute(
            model=model_dense,
            selection={"selection": "sol-attn", "tau": 0.95},
            start_percent=0.0,
            end_percent=1.0,
            dense_blocks="",
            min_tokens=12288,
            extra_tokens=256,
            sink_conditioning="exact_kv_and_rows",
            verbose=False,
        )[0]
        attn_desc = f"{attn_backend_name} (Stage 2 4K-Chunked VRAM Guard สำหรับ {job['stage2_mp']:.2f} MP บน VRAM 16 GB)"
    else:
        model_exec_s1 = model_dense
        model_exec_s2 = model_dense
        attn_desc = attn_backend_name

    log_out(
        f"✔ [ตั้งค่าโมเดล] SigmaShift=({shift_v:g}, {shift_a:g}) · Attention='{attn_desc}' "
        f"(โหลดใน {time.monotonic() - t_load:.1f}s)"
    )

    req_sampler = (job.get("sampler") or "euler").strip()
    if req_sampler not in comfy.samplers.KSAMPLER_NAMES:
        log_out(f"ℹ Sampler '{req_sampler}' ไม่มีใน ComfyUI — สลับใช้ 'euler' ตาม workflow มาตรฐาน")
        req_sampler = "euler"
    sampler_obj = KSamplerSelect.execute(req_sampler)[0]
    noise_obj = RandomNoise.execute(seed)[0]

    s1_scheduler = (job.get("stage1_scheduler") or DEFAULT_STAGE1_SCHEDULER).strip()
    if s1_scheduler not in comfy.samplers.SCHEDULER_NAMES:
        s1_scheduler = DEFAULT_STAGE1_SCHEDULER
    s1_steps = max(1, int(job.get("steps") or 6))
    s1_sigmas = BasicScheduler.execute(model_shifted, s1_scheduler, s1_steps, 1.0)[0]

    s2_sigmas_raw = (job.get("stage2_sigmas") or DEFAULT_STAGE2_SIGMAS).strip()
    s2_sigmas = ManualSigmas.execute(s2_sigmas_raw)[0]
    if s2_sigmas.numel() < 2:
        s2_sigmas_raw = DEFAULT_STAGE2_SIGMAS
        s2_sigmas = ManualSigmas.execute(s2_sigmas_raw)[0]
    s2_steps = int(s2_sigmas.shape[-1] - 1)

    def run_sampler_custom_advanced(noise_node, guider, sampler_node, sigmas_t, latent_dict, stage_tag: str):
        latent = latent_dict.copy()
        li = comfy.sample.fix_empty_latent_channels(
            guider.model_patcher,
            latent["samples"],
            latent.get("downscale_ratio_spacial", None),
            latent.get("downscale_ratio_temporal", None),
        )
        latent["samples"] = li
        noise_mask = latent.get("noise_mask", None)

        tot_expected = max(1, int(sigmas_t.shape[-1] - 1))
        x0_output: dict[str, object] = {}
        timer = {"last_ts": time.monotonic()}

        def on_step(step_idx, x0, _x, total_steps):
            if x0 is not None:
                x0_output["x0"] = x0
            now = time.monotonic()
            dt = max(0.01, now - timer["last_ts"])
            timer["last_ts"] = now
            eff_tot = max(1, int(total_steps) if total_steps else tot_expected)
            log_out(f"[{stage_tag}] {step_idx + 1}/{eff_tot} {dt:.2f}")

        samples = guider.sample(
            noise_node.generate_noise(latent),
            li,
            sampler_node,
            sigmas_t,
            denoise_mask=noise_mask,
            callback=on_step,
            disable_pbar=True,
            seed=noise_node.seed,
        )
        samples = samples.to(comfy.model_management.intermediate_device())

        out = latent.copy()
        out.pop("downscale_ratio_spacial", None)
        out.pop("downscale_ratio_temporal", None)
        out["samples"] = samples

        if "x0" in x0_output:
            x0 = x0_output["x0"]
            if samples.is_nested and not x0.is_nested:
                latent_shapes = [t.shape for t in samples.unbind()]
                x0 = comfy.nested_tensor.NestedTensor(comfy.utils.unpack_latents(x0, latent_shapes))
            x0_out = guider.model_patcher.model.process_latent_out(x0.cpu())
            out_denoised = latent.copy()
            out_denoised["samples"] = x0_out
        else:
            out_denoised = out
        return out, out_denoised

    # -----------------------------------------------------------------------
    # Phase 3: Stage 1 Base Sampling -> denoised_output
    # -----------------------------------------------------------------------
    log_out(f"[T2S_S1_START] {s1_steps}")
    log_out(
        f"▶ [Stage 1/2] SamplerCustomAdvanced ที่ {w1}×{h1} ({job['stage1_mp']:.2f} MP, {frames} เฟรม) "
        f"· sampler={req_sampler} · scheduler={s1_scheduler} · steps={s1_steps}"
    )
    t_s1 = time.monotonic()
    guider_s1 = (
        CFGGuider.execute(model_exec_s1, positive_s1, negative_cond, cfg)[0]
        if cfg > 1.0 and negative_cond is not None
        else BasicGuider.execute(model_exec_s1, positive_s1)[0]
    )
    _, s1_denoised = run_sampler_custom_advanced(
        noise_obj, guider_s1, sampler_obj, s1_sigmas, stage1_latent, "T2S_S1_STEP"
    )
    del guider_s1, stage1_latent, positive_s1
    s1_sec = time.monotonic() - t_s1
    log_out(f"✔ [Stage 1/2] สร้าง denoised_output เสร็จใน {s1_sec:.1f}s ({s1_sec / max(1, s1_steps):.1f}s/step)")

    comfy.model_management.unload_all_models()
    comfy.model_management.soft_empty_cache()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()

    # -----------------------------------------------------------------------
    # Phase 4: Separate AV Latent -> MinimaxH3LatentUpscaler3D -> Concat AV Latent
    # -----------------------------------------------------------------------
    log_out(f"[T2S_UPSCALE] {w1}x{h1} -> {w2}x{h2}")
    eff_scale = ((w2 / max(1, w1)) + (h2 / max(1, h1))) * 0.5
    log_out(
        f"▶ [Latent Upscale] ขยาย Video Latent ด้วย {upscaler_path.name} "
        f"({w1}×{h1} → {w2}×{h2}, scale ×{eff_scale:.2f}, bf16, temporal_chunking=True)..."
    )
    t_up = time.monotonic()

    is_nested_av = bool(s1_denoised["samples"].is_nested)
    if is_nested_av:
        video_lat_s1, audio_lat_s1 = LTXVSeparateAVLatent.execute(s1_denoised)
    else:
        video_lat_s1, audio_lat_s1 = s1_denoised, None
    del s1_denoised

    up_mod = load_upscaler_custom_node()
    if up_mod is not None:
        up_out = up_mod.MinimaxH3LatentUpscaler3D.execute(
            latent=video_lat_s1,
            model_name=upscaler_path.name,
            mode={
                "mode": up_mod.UpscaleMode.TARGET_DIMENSIONS,
                "width": w2,
                "height": h2,
            },
            align=32,
            enable_temporal_chunking=True,
            force_unload=True,
            device="cuda" if torch.cuda.is_available() else "cpu",
            precision="bf16" if torch.cuda.is_available() else "fp32",
        )[0]
        up_mod.MODEL_CACHE.clear()
        del up_mod
    else:
        from comfy.ldm.minimax.latent_upscaler import MiniMaxH3LatentUpscaler

        dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        up_dt = torch.bfloat16 if dev.type == "cuda" else torch.float32
        sd = comfy.utils.load_torch_file(str(upscaler_path), safe_load=True)
        if any(k.startswith("upscaler.") for k in sd):
            sd = {k[len("upscaler.") :]: v for k, v in sd.items() if k.startswith("upscaler.")}
        upscaler = MiniMaxH3LatentUpscaler(
            in_channels=int(sd["conv_in.weight"].shape[1]),
            channels=int(sd["conv_in.weight"].shape[0]),
            in_blocks=len({k.split(".")[1] for k in sd if k.startswith("in_blocks.") and ".in_layers." in k}),
            out_blocks=len({k.split(".")[1] for k in sd if k.startswith("out_blocks.") and ".in_layers." in k}),
            temporal_kernel=int(sd["in_blocks.1.dwconv.weight"].shape[2]),
            dtype=up_dt,
            device=dev,
            operations=comfy.ops.disable_weight_init,
        )
        upscaler.load_state_dict(sd, assign=True)
        upscaler = upscaler.to(device=dev, dtype=up_dt).eval()
        del sd
        src_t = video_lat_s1["samples"]
        z2 = upscaler(
            src_t.to(device=dev, dtype=up_dt),
            (int(src_t.shape[2]), h2 // 16, w2 // 16),
        ).to(device="cpu", dtype=src_t.dtype)
        del upscaler
        up_out = {"samples": z2}

    del video_lat_s1
    comfy.model_management.soft_empty_cache()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()

    if is_nested_av and audio_lat_s1 is not None:
        stage2_input_latent = LTXVConcatAVLatent.execute(up_out, audio_lat_s1)[0]
    else:
        stage2_input_latent = up_out
    del up_out, audio_lat_s1

    up_sec = time.monotonic() - t_up
    log_out(f"✔ [Latent Upscale] ขยายและรวม AV Latent เสร็จใน {up_sec:.2f}s")

    # -----------------------------------------------------------------------
    # Phase 5: Stage 2 High-Res DiT Re-Sampling / Refinement -> output
    # -----------------------------------------------------------------------
    log_out(f"[T2S_S2_START] {s2_steps}")
    log_out(
        f"▶ [Stage 2/2] High-Res DiT Refinement ที่ {w2}×{h2} ({job['stage2_mp']:.2f} MP, ~{s2_video_tokens:,} tokens) "
        f"· sampler={req_sampler} · ManualSigmas=[{s2_sigmas_raw}] ({s2_steps} สเต็ป)..."
    )
    t_s2 = time.monotonic()
    guider_s2 = (
        CFGGuider.execute(model_exec_s2, positive_s2, negative_cond, cfg)[0]
        if cfg > 1.0 and negative_cond is not None
        else BasicGuider.execute(model_exec_s2, positive_s2)[0]
    )
    s2_output, _ = run_sampler_custom_advanced(
        noise_obj, guider_s2, sampler_obj, s2_sigmas, stage2_input_latent, "T2S_S2_STEP"
    )
    s2_sec = time.monotonic() - t_s2
    log_out(f"✔ [Stage 2/2] รีไฟน์ DiT ความละเอียดสูงเสร็จใน {s2_sec:.1f}s ({s2_sec / max(1, s2_steps):.1f}s/step)")

    # Completely release DiT before loading Video VAE & Audio VAE for final decode
    del guider_s2, stage2_input_latent, positive_s2, negative_cond
    del model_exec_s1, model_exec_s2, model_dense, model_shifted, model
    comfy.model_management.unload_all_models()
    comfy.model_management.cleanup_models_gc()
    comfy.model_management.soft_empty_cache()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()

    # -----------------------------------------------------------------------
    # Phase 6: Final High-Res Video & Audio VAE Decode + FFmpeg 24fps Mux
    # -----------------------------------------------------------------------
    log_out(f"[T2S_DECODE] {vae_path.name}")
    log_out(f"▶ [ถอดรหัสภาพ & เสียง] VAEDecode ({vae_path.name}) ที่ {w2}×{h2}...")
    t_dec = time.monotonic()

    s2_samples = s2_output["samples"]
    s2_vid_tensor = s2_samples.unbind()[0] if s2_samples.is_nested else s2_samples

    vae_sd, vae_meta = comfy.utils.load_torch_file(str(vae_path), safe_load=True, return_metadata=True)
    decode_video_vae = comfy.sd.VAE(sd=vae_sd, metadata=vae_meta)
    del vae_sd

    raw_pixels = decode_video_vae.decode(s2_vid_tensor)  # [1, F, H2, W2, 3] or [1, H2, W2, 3]
    decoded_images = raw_pixels[0] if raw_pixels.ndim == 5 else raw_pixels
    del decode_video_vae, s2_vid_tensor
    comfy.model_management.unload_all_models()
    comfy.model_management.cleanup_models_gc()
    comfy.model_management.soft_empty_cache()

    audio_pcm_np: np.ndarray | None = None
    audio_sr = 48000
    if out_kind == "video" and audio_mode != "none" and audio_vae_path is not None and s2_samples.is_nested:
        avae_sd, avae_meta = comfy.utils.load_torch_file(str(audio_vae_path), safe_load=True, return_metadata=True)
        decode_audio_vae = comfy.sd.VAE(sd=avae_sd, metadata=avae_meta)
        del avae_sd
        decoded_aud = VAEDecodeAudio.execute(decode_audio_vae, s2_output)[0]
        wf = decoded_aud["waveform"]
        audio_sr = int(decoded_aud["sample_rate"])
        audio_pcm_np = np.ascontiguousarray(wf[0].detach().cpu().to(torch.float32).numpy().T)
        del decode_audio_vae, decoded_aud, wf

    del s2_samples, s2_output
    comfy.model_management.unload_all_models()
    comfy.model_management.cleanup_models_gc()
    comfy.model_management.soft_empty_cache()
    gc.collect()

    dec_sec = time.monotonic() - t_dec
    target_out = Path(job["target_out"])
    target_out.parent.mkdir(parents=True, exist_ok=True)

    if out_kind == "image":
        frame_t = decoded_images[0] if decoded_images.ndim == 4 else decoded_images
        rgb_u8 = (frame_t.clamp(0.0, 1.0) * 255.0 + 0.5).to(torch.uint8).cpu().numpy()
        Image.fromarray(rgb_u8, mode="RGB").save(str(target_out), format="PNG")
        log_out(
            f"★ เสร็จสมบูรณ์ทั้ง 2 Stage! (enc {enc_sec:.1f}s · s1 {s1_sec:.1f}s · up {up_sec:.1f}s · s2 {s2_sec:.1f}s · dec {dec_sec:.1f}s · รวม {time.monotonic() - t_total:.1f}s)"
        )
        log_out(f"saved {target_out}")
        return target_out

    total_f = min(int(decoded_images.shape[0]), frames)
    actual_h = int(decoded_images.shape[1])
    actual_w = int(decoded_images.shape[2])
    tmp_wav: Path | None = None

    try:
        ff_cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{actual_w}x{actual_h}",
            "-r",
            "24",
            "-i",
            "-",
        ]
        if audio_pcm_np is not None and audio_pcm_np.size > 0:
            max_samples = int(round((total_f / 24.0) * audio_sr))
            if audio_pcm_np.shape[0] > max_samples > 0:
                audio_pcm_np = audio_pcm_np[:max_samples]
            fd, wav_str = tempfile.mkstemp(prefix="_t2s_aud_", suffix=".wav", dir=str(target_out.parent))
            os.close(fd)
            tmp_wav = Path(wav_str)
            write_wav_f32(tmp_wav, audio_pcm_np, audio_sr)
            ff_cmd += ["-i", str(tmp_wav)]

        ff_cmd += [
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
        ]
        if tmp_wav is not None:
            ff_cmd += ["-c:a", "aac", "-b:a", "192k"]
        ff_cmd += ["-movflags", "+faststart", str(target_out)]

        proc = subprocess.Popen(
            ff_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        assert proc.stdin is not None
        for fi in range(total_f):
            f_u8 = (decoded_images[fi].clamp(0.0, 1.0) * 255.0 + 0.5).to(torch.uint8).cpu().numpy()
            proc.stdin.write(np.ascontiguousarray(f_u8).tobytes())
        proc.stdin.close()
        stderr_bytes = proc.stderr.read() if proc.stderr else b""
        rc = proc.wait()
        if rc != 0 or not target_out.is_file():
            err_txt = stderr_bytes.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"FFmpeg encode failed (rc={rc}): {err_txt}")

        log_out(
            f"★ เสร็จสมบูรณ์ทั้ง 2 Stage! {actual_w}×{actual_h} ({total_f} เฟรม) "
            f"(enc {enc_sec:.1f}s · s1 {s1_sec:.1f}s · up {up_sec:.1f}s · s2 {s2_sec:.1f}s · dec {dec_sec:.1f}s · รวม {time.monotonic() - t_total:.1f}s)"
        )
        log_out(f"saved {target_out}")
        return target_out
    finally:
        if tmp_wav is not None and tmp_wav.exists():
            tmp_wav.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Tela Studio Pro 2-Stage ComfyUI Pipeline Runner")
    parser.add_argument("--job", required=True, help="Path to 2-stage render job JSON")
    args = parser.parse_args()

    job_path = Path(args.job).resolve()
    job = json.loads(job_path.read_text(encoding="utf-8"))
    run_two_stage_workflow(job)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"✖ 2-Stage Error: {exc}", flush=True)
        raise SystemExit(1)
