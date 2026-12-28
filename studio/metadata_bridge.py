import datetime
import json
import os
import shutil
import struct
import subprocess
import tempfile
import time
import urllib.parse
import uuid
import zlib
from pathlib import Path

PNG_SIG = b"\x89PNG\r\n\x1a\n"
TELA_BIN_DIR = Path(__file__).resolve().parent.parent / "bin"
RUNTIME_DIR = Path(__file__).resolve().parent / "_runtime"
SIDECAR_INDEX_FILENAME = "_metadata_index.json"
RUNTIME_SIDECAR_INDEX = RUNTIME_DIR / SIDECAR_INDEX_FILENAME


def _resolve_media_tool(tool_name: str) -> str:
    if os.name == "nt":
        local_exe = TELA_BIN_DIR / f"{tool_name}.exe"
        if local_exe.is_file():
            return str(local_exe)
    else:
        local_nix = TELA_BIN_DIR / tool_name
        if local_nix.is_file():
            return str(local_nix)
    found = shutil.which(tool_name)
    return found or tool_name


def _safe_replace_with_retry(src: Path, dst: Path, retries: int = 18, delay: float = 0.22) -> tuple[bool, str]:
    last_err = ""
    for attempt in range(retries):
        try:
            os.replace(src, dst)
            return True, "ok"
        except OSError as exc:
            last_err = str(exc)
            if attempt + 1 < retries:
                time.sleep(delay)
    return False, last_err


def save_sidecar_metadata(media_path: Path, tela_meta: dict) -> None:
    try:
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        idx_path = RUNTIME_SIDECAR_INDEX
        store: dict = {}
        if idx_path.is_file():
            try:
                loaded = json.loads(idx_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    store = loaded
            except Exception:
                store = {}
        meta_copy = dict(tela_meta)
        meta_copy.setdefault("version", 1)
        meta_copy.setdefault("rendered_at", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        store[media_path.name] = meta_copy
        if len(store) > 500:
            keep_keys = list(store.keys())[-500:]
            store = {k: store[k] for k in keep_keys}
        tmp_idx = idx_path.with_suffix(".tmp.json")
        tmp_idx.write_text(json.dumps(store, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        os.replace(tmp_idx, idx_path)
    except Exception:
        pass


def _lookup_sidecar_metadata(file_path: Path, output_dir: Path, original_filename: str = "") -> dict | None:
    keys_to_try = [k for k in (file_path.name, (original_filename or "").strip()) if k]
    idx_candidates = [
        RUNTIME_SIDECAR_INDEX,
        file_path.parent / SIDECAR_INDEX_FILENAME,
        output_dir / SIDECAR_INDEX_FILENAME,
    ]
    for idx_path in idx_candidates:
        if not idx_path.is_file():
            continue
        try:
            store = json.loads(idx_path.read_text(encoding="utf-8"))
            if isinstance(store, dict):
                for key_name in keys_to_try:
                    if isinstance(store.get(key_name), dict):
                        return store[key_name]
        except Exception:
            continue
    return None

NVFP4_TO_COMFY_HINT = {
    "Minimax-h3_Singularity_ref2va_v3_nvfp4.safetensors": "Minimax-h3_Singularity_ref2va_v3_pruned_int8.safetensors",
    "Minimax-h3_Singularity_ref2va_v3_int4.safetensors": "Minimax-h3_Singularity_ref2va_v3_pruned_int8.safetensors",
    "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors": "Minimax-h3_Singularity_ref2va_v2_pruned_int8_convrot_r2.safetensors",
    "MiniMax-H3_DenoMix_ref2va_v3_nvfp4.safetensors": "MiniMax-H3_DenoMix_ref2va_pruned_int8_v3.safetensors",
    "minimax_h3_hybrid_fl2va_ref2va_b20-49_nvfp4.safetensors": "minimax_h3_hybrid_fl2va_ref2va_b20-49-int8.safetensors",
    "minimax_h3_image_nvfp4.safetensors": "minimax_h3_image_pruned_int8_convrot.safetensors",
    "minimax-h3-ref2va-nvfp4.safetensors": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
    "minimax-h3-fl2va-nvfp4.safetensors": "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
    "minimax-h3-image-nvfp4.safetensors": "minimax_h3_image_pruned_int8_convrot.safetensors",
}

VALID_COMFY_SAMPLERS = {
    "euler",
    "euler_ancestral",
    "heun",
    "dpm_2",
    "dpm_2_ancestral",
    "lms",
    "dpm_fast",
    "dpm_adaptive",
    "dpmpp_2s_ancestral",
    "dpmpp_sde",
    "dpmpp_2m",
    "dpmpp_2m_sde",
    "dpmpp_3m_sde",
    "ddim",
    "lcm",
    "er_sde",
    "res_multistep",
}


def _discover_comfy_models_dir() -> Path | None:
    tela_root = TELA_BIN_DIR.parent
    settings_file = tela_root / "studio" / "settings.json"
    if settings_file.is_file():
        try:
            cfg = json.loads(settings_file.read_text(encoding="utf-8"))
            cm = cfg.get("comfy_models_dir")
            if cm and Path(cm).is_dir():
                return Path(cm)
        except Exception:
            pass
    for cand in (
        tela_root.parent / "ComfyUI_windows_portable" / "ComfyUI" / "models",
        Path("D:/ComfyUI_windows_portable/ComfyUI/models"),
        Path("C:/ComfyUI_windows_portable/ComfyUI/models"),
    ):
        if cand.is_dir():
            return cand
    return None


def _resolve_comfy_unet_name(ckpt: str, tab: str) -> str:
    ckpt_clean = Path(ckpt).name if ckpt else ""
    cm_dir = _discover_comfy_models_dir()
    diff_dir = (cm_dir / "diffusion_models") if cm_dir else None

    if ckpt_clean and diff_dir and (diff_dir / ckpt_clean).is_file():
        return ckpt_clean
    mapped = NVFP4_TO_COMFY_HINT.get(ckpt_clean, "")
    if mapped and (not diff_dir or (diff_dir / mapped).is_file()):
        return mapped
    if ckpt_clean and diff_dir and diff_dir.is_dir():
        stem_base = (
            ckpt_clean.replace("_nvfp4.safetensors", "")
            .replace("-nvfp4.safetensors", "")
            .replace("_int4.safetensors", "")
            .replace("-int4.safetensors", "")
            .lower()
        )
        for f in sorted(diff_dir.glob("*.safetensors")):
            if stem_base and stem_base in f.name.lower():
                return f.name
    if ckpt_clean and "nvfp4" not in ckpt_clean.lower() and "int4" not in ckpt_clean.lower():
        return ckpt_clean
    if tab == "image":
        return "minimax_h3_image_pruned_int8_convrot.safetensors"
    if tab == "t2v":
        return "minimax_h3_fl2va_pruned_int8_convrot.safetensors"
    return mapped or "Minimax-h3_Singularity_ref2va_v2_pruned_int8_convrot_r2.safetensors"


def _resolve_comfy_clip_name(meta: dict | None = None) -> str:
    cm_dir = _discover_comfy_models_dir()
    te_dir = (cm_dir / "text_encoders") if cm_dir else None
    m = meta or {}
    prefer_int8 = (
        str(m.get("quant_preset") or "").lower() in {"int8", "bf16"}
        or str(m.get("text_quant") or "").lower() in {"int8", "bf16"}
        or str(m.get("plato_mode") or "").lower() == "full_32b"
        or "<d>[Thai]" in str(m.get("prompt") or "")
    )
    preferred = (
        [
            "qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
            "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
            "qwen3vl_32b_minimax_h3_int4.safetensors",
        ]
        if prefer_int8
        else [
            "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
            "qwen3vl_32b_minimax_h3_int4.safetensors",
            "qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
        ]
    )
    if te_dir and te_dir.is_dir():
        for name in preferred:
            if (te_dir / name).is_file():
                return name
        for f in sorted(te_dir.glob("*minimax*.safetensors")):
            return f.name
    return preferred[0]


def _resolve_comfy_image_vae_name() -> str:
    cm_dir = _discover_comfy_models_dir()
    vae_dir = (cm_dir / "vae") if cm_dir else None
    for name in (
        "ostris_h3_image_vae_fp16.safetensors",
        "minimax_h3_image_vae_fp16.safetensors",
        "minimax_h3_video_vae_int8_convrot.safetensors",
    ):
        if vae_dir and (vae_dir / name).is_file():
            return name
    return "ostris_h3_image_vae_fp16.safetensors"


def _parse_wh(size_str: str, fallback_w: int = 1312, fallback_h: int = 736) -> tuple[int, int]:
    s = str(size_str or "").lower().replace("×", "x")
    if "x" in s:
        parts = s.split("x", 1)
        try:
            w = max(32, int(parts[0].strip()))
            h = max(32, int(parts[1].strip()))
            return w, h
        except Exception:
            pass
    return fallback_w, fallback_h


def _parse_shift_pair(shift_val: object) -> tuple[float, float]:
    s = str(shift_val or "12/3").strip()
    if "/" in s:
        a, b = s.split("/", 1)
        try:
            return float(a.strip()), float(b.strip())
        except Exception:
            return 12.0, 3.0
    try:
        v = float(s)
        return v, 3.0
    except Exception:
        return 12.0, 3.0


class _LiteGraphBuilder:
    def __init__(self) -> None:
        self.nodes: list[dict] = []
        self.links: list[list] = []
        self._node_map: dict[int, dict] = {}
        self._next_node_id = 1
        self._next_link_id = 1

    def add_node(
        self,
        ntype: str,
        pos: list[int | float],
        size: list[int | float],
        *,
        inputs: list[dict] | None = None,
        outputs: list[dict] | None = None,
        widgets_values: list | None = None,
        title: str | None = None,
        properties: dict | None = None,
        color: str | None = None,
        bgcolor: str | None = None,
    ) -> int:
        nid = self._next_node_id
        self._next_node_id += 1
        in_list = []
        for inp in inputs or []:
            item = {"name": inp["name"], "type": inp["type"], "link": None}
            if "shape" in inp:
                item["shape"] = inp["shape"]
            if "widget" in inp:
                item["widget"] = inp["widget"]
            in_list.append(item)
        out_list = []
        for out in outputs or []:
            out_list.append({"name": out["name"], "type": out["type"], "links": []})

        props = dict(properties or {"cnr_id": "comfy-core", "Node name for S&R": ntype})
        props.setdefault("Node name for S&R", ntype)
        node: dict = {
            "id": nid,
            "type": ntype,
            "pos": [float(pos[0]), float(pos[1])],
            "size": [float(size[0]), float(size[1])],
            "flags": {},
            "order": len(self.nodes),
            "mode": 0,
            "inputs": in_list,
            "outputs": out_list,
            "properties": props,
        }
        if title:
            node["title"] = title
        if widgets_values is not None:
            node["widgets_values"] = widgets_values
        if color:
            node["color"] = color
        if bgcolor:
            node["bgcolor"] = bgcolor
        self.nodes.append(node)
        self._node_map[nid] = node
        return nid

    def connect(self, src_id: int, src_slot: int, dst_id: int, dst_slot: int, dtype: str) -> int:
        lid = self._next_link_id
        self._next_link_id += 1
        src_node = self._node_map[src_id]
        dst_node = self._node_map[dst_id]
        src_node["outputs"][src_slot]["links"].append(lid)
        dst_node["inputs"][dst_slot]["link"] = lid
        self.links.append([lid, src_id, src_slot, dst_id, dst_slot, dtype])
        return lid

    def finalize(self, groups: list[dict] | None = None) -> dict:
        for nd in self.nodes:
            for out in nd.get("outputs", []):
                if not out["links"]:
                    out["links"] = None
        return {
            "id": str(uuid.uuid4()),
            "revision": 0,
            "last_node_id": self._next_node_id - 1,
            "last_link_id": self._next_link_id - 1,
            "nodes": self.nodes,
            "links": self.links,
            "groups": groups or [],
            "config": {},
            "extra": {"ds": {"scale": 0.78, "offset": [120, 80]}},
            "version": 0.4,
        }


def build_comfy_summary_workflow(meta: dict) -> dict:
    """
    Builds a complete, fully-wired ComfyUI v0.4 LiteGraph node workflow (1-Stage Video,
    2-Stage Latent Upscale Video, or H3 Still Image) pre-filled with the clip's exact
    models, LoRAs, prompt, seed, resolution, duration/frames, sampler, steps, and shift,
    plus recipe & Thai-draft Note nodes — so dropping the MP4/PNG onto ComfyUI Canvas
    immediately loads the full connected node graph ready to inspect or queue!
    """
    tab = str(meta.get("tab") or "ref2va").strip()
    is_image_mode = (tab == "image") or int(meta.get("frames") or 362) == 1
    render_stages = 2 if (int(meta.get("render_stages") or 1) == 2 and not is_image_mode) else 1

    ckpt_orig = str(meta.get("checkpoint") or "")
    comfy_unet = _resolve_comfy_unet_name(ckpt_orig, tab)
    comfy_clip = _resolve_comfy_clip_name(meta)
    loras = list(meta.get("loras") or [])
    dwd_adapter = str(meta.get("dwd_adapter") or "").strip()
    refmods = list(meta.get("refmods") or [])

    actual_seed = int(meta.get("actual_seed") if meta.get("actual_seed") is not None else meta.get("seed", 0))
    if actual_seed < 0:
        actual_seed = 42
    prompt_txt = (meta.get("prompt") or "").strip()
    thai_draft = (meta.get("thai_draft") or "").strip()

    final_w, final_h = _parse_wh(str(meta.get("size") or "1312x736"), 2048 if is_image_mode else 1312, 2048 if is_image_mode else 736)
    if render_stages == 2 and meta.get("stage1_size"):
        s1_w, s1_h = _parse_wh(str(meta.get("stage1_size")), max(32, (final_w // 2 // 32) * 32), max(32, (final_h // 2 // 32) * 32))
    else:
        s1_w, s1_h = final_w, final_h

    frames = 1 if is_image_mode else max(5, int(meta.get("frames") or 362))
    steps = max(1, int(meta.get("steps") or 6))
    raw_sampler = str(meta.get("sampler") or "lcm").strip()
    comfy_sampler = raw_sampler if raw_sampler in VALID_COMFY_SAMPLERS else "euler"
    scheduler_name = str(meta.get("stage1_scheduler") or "beta").strip() or "beta"
    stage2_sigmas = str(meta.get("stage2_sigmas") or "0.9035, 0.6316, 0.3158, 0.0000").strip()
    shift_vid, shift_aud = _parse_shift_pair(meta.get("shift", "12/3"))
    upscaler_name = str(meta.get("upscaler_model") or "minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors")

    pics = [str(p) for p in (meta.get("ref_images") or []) if str(p).strip()]
    auds = [str(a) for a in (meta.get("ref_audios") or []) if str(a).strip()]
    vids = [str(v) for v in (meta.get("ref_videos") or []) if str(v).strip()]
    first_frame = str(meta.get("first_frame") or "").strip()
    last_frame = str(meta.get("last_frame") or "").strip()

    g = _LiteGraphBuilder()

    # 1. Left Column: Prompt + Model/CLIP/VAE Loaders
    n_prompt = g.add_node(
        "PrimitiveStringMultiline",
        [80, 100],
        [430, 250],
        outputs=[{"name": "STRING", "type": "STRING"}],
        widgets_values=[prompt_txt],
        title="📝 MiniMax-H3 Prompt",
    )

    n_unet = g.add_node(
        "UNETLoader",
        [80, 410],
        [430, 82],
        outputs=[{"name": "MODEL", "type": "MODEL"}],
        widgets_values=[comfy_unet, "default"],
    )

    n_clip = g.add_node(
        "CLIPLoader",
        [80, 545],
        [430, 106],
        outputs=[{"name": "CLIP", "type": "CLIP"}],
        widgets_values=[comfy_clip, "minimax", "default"],
    )

    vae_main_name = _resolve_comfy_image_vae_name() if is_image_mode else "minimax_h3_video_vae_int8_convrot.safetensors"
    n_vae_vid = g.add_node(
        "VAELoader",
        [80, 700],
        [430, 58],
        outputs=[{"name": "VAE", "type": "VAE"}],
        widgets_values=[vae_main_name],
    )

    n_vae_aud = None
    if not is_image_mode:
        n_vae_aud = g.add_node(
            "VAELoader",
            [80, 805],
            [430, 58],
            outputs=[{"name": "VAE", "type": "VAE"}],
            widgets_values=["minimax_h3_audio_vae_fp32.safetensors"],
        )

    # 2. Model Patch Chain: UNET -> LoRAs -> MiniMaxH3SigmaShift -> ModelAttentionBackend
    cur_model_node = n_unet
    cur_model_slot = 0
    lora_entries_for_chain = list(loras)
    if dwd_adapter and not any(Path(dwd_adapter).name.lower() == Path(x.get("file", "")).name.lower() for x in lora_entries_for_chain):
        lora_entries_for_chain.append({"file": Path(dwd_adapter).name, "strength": "1.0"})

    lora_y = 100
    for idx, lr in enumerate(lora_entries_for_chain):
        l_file = Path(str(lr.get("file") or "")).name or str(lr.get("file") or "")
        if not l_file:
            continue
        try:
            l_str = float(lr.get("strength", 1.0))
        except Exception:
            l_str = 1.0
        n_lora = g.add_node(
            "LoraLoaderModelOnly",
            [570, lora_y + idx * 120],
            [400, 82],
            inputs=[{"name": "model", "type": "MODEL"}],
            outputs=[{"name": "MODEL", "type": "MODEL"}],
            widgets_values=[l_file, l_str],
        )
        g.connect(cur_model_node, cur_model_slot, n_lora, 0, "MODEL")
        cur_model_node = n_lora
        cur_model_slot = 0

    shift_x = 1030 if lora_entries_for_chain else 570
    n_shift = g.add_node(
        "MiniMaxH3SigmaShift",
        [shift_x, 100],
        [290, 82],
        inputs=[{"name": "model", "type": "MODEL"}],
        outputs=[{"name": "MODEL", "type": "MODEL"}],
        widgets_values=[shift_vid, shift_aud],
    )
    g.connect(cur_model_node, cur_model_slot, n_shift, 0, "MODEL")

    n_attn = g.add_node(
        "ModelAttentionBackend",
        [shift_x + 340, 100],
        [280, 58],
        inputs=[{"name": "model", "type": "MODEL"}],
        outputs=[{"name": "model", "type": "MODEL"}],
        widgets_values=["comfy kitchen attention"],
    )
    g.connect(n_shift, 0, n_attn, 0, "MODEL")

    # 3. Conditioning & Optional Reference Image / Audio Nodes
    cond_x = 1030
    cond_y = 330
    if is_image_mode:
        cond_inputs = [
            {"name": "clip", "type": "CLIP"},
            {"name": "vae", "type": "VAE", "shape": 7},
        ]
        pic_nodes: list[int] = []
        for i, p_str in enumerate(pics[:6]):
            cond_inputs.append({"name": f"images.image_{i + 1}", "type": "IMAGE", "shape": 7})
            n_img = g.add_node(
                "LoadImage",
                [-260, 100 + i * 350],
                [285, 314],
                outputs=[{"name": "IMAGE", "type": "IMAGE"}, {"name": "MASK", "type": "MASK"}],
                widgets_values=[Path(p_str).name, "image"],
                title=f"🖼️ Reference <Picture {i + 1}>",
            )
            pic_nodes.append(n_img)
        cond_inputs.append({"name": "images.image_" + str(len(pic_nodes) + 1), "type": "IMAGE", "shape": 7})
        cond_inputs.append({"name": "prompt", "type": "STRING", "widget": {"name": "prompt"}})
        n_cond = g.add_node(
            "MiniMaxH3ImageConditioning",
            [cond_x, cond_y],
            [400, 240],
            inputs=cond_inputs,
            outputs=[{"name": "positive", "type": "CONDITIONING"}, {"name": "LATENT", "type": "LATENT"}],
            widgets_values=[prompt_txt, final_w, final_h],
        )
        g.connect(n_clip, 0, n_cond, 0, "CLIP")
        g.connect(n_vae_vid, 0, n_cond, 1, "VAE")
        for i, n_img in enumerate(pic_nodes):
            g.connect(n_img, 0, n_cond, 2 + i, "IMAGE")
        g.connect(n_prompt, 0, n_cond, len(cond_inputs) - 1, "STRING")
    elif tab == "t2v" and not pics and not auds and not vids:
        cond_inputs = [
            {"name": "clip", "type": "CLIP"},
            {"name": "vae", "type": "VAE"},
            {"name": "first_frame", "type": "IMAGE", "shape": 7},
            {"name": "last_frame", "type": "IMAGE", "shape": 7},
            {"name": "prompt", "type": "STRING", "widget": {"name": "prompt"}},
        ]
        n_cond = g.add_node(
            "MiniMaxH3ImageToVideo",
            [cond_x, cond_y],
            [400, 260],
            inputs=cond_inputs,
            outputs=[{"name": "positive", "type": "CONDITIONING"}, {"name": "LATENT", "type": "LATENT"}],
            widgets_values=[prompt_txt, s1_w, s1_h, frames],
        )
        g.connect(n_clip, 0, n_cond, 0, "CLIP")
        g.connect(n_vae_vid, 0, n_cond, 1, "VAE")
        if first_frame:
            n_ff = g.add_node(
                "LoadImage",
                [-260, 100],
                [285, 314],
                outputs=[{"name": "IMAGE", "type": "IMAGE"}, {"name": "MASK", "type": "MASK"}],
                widgets_values=[Path(first_frame).name, "image"],
                title="🟢 First Frame",
            )
            g.connect(n_ff, 0, n_cond, 2, "IMAGE")
        if last_frame:
            n_lf = g.add_node(
                "LoadImage",
                [-260, 450],
                [285, 314],
                outputs=[{"name": "IMAGE", "type": "IMAGE"}, {"name": "MASK", "type": "MASK"}],
                widgets_values=[Path(last_frame).name, "image"],
                title="🏁 Last Frame",
            )
            g.connect(n_lf, 0, n_cond, 3, "IMAGE")
        g.connect(n_prompt, 0, n_cond, 4, "STRING")
    else:
        cond_inputs = [
            {"name": "clip", "type": "CLIP"},
            {"name": "vae", "type": "VAE", "shape": 7},
            {"name": "audio_vae", "type": "VAE", "shape": 7},
        ]
        pic_slots: list[tuple[int, int]] = []
        for i, p_str in enumerate(pics[:9]):
            slot_idx = len(cond_inputs)
            cond_inputs.append({"name": f"ref_images.ref_image_{i}", "type": "IMAGE", "shape": 7})
            n_img = g.add_node(
                "LoadImage",
                [-260, 100 + i * 350],
                [285, 314],
                outputs=[{"name": "IMAGE", "type": "IMAGE"}, {"name": "MASK", "type": "MASK"}],
                widgets_values=[Path(p_str).name, "image"],
                title=f"🖼️ Reference <Picture {i + 1}>",
            )
            pic_slots.append((n_img, slot_idx))
        cond_inputs.append({"name": f"ref_images.ref_image_{len(pics[:9])}", "type": "IMAGE", "shape": 7})
        cond_inputs.append({"name": "ref_videos.ref_video_0", "type": "IMAGE", "shape": 7})
        cond_inputs.append({"name": "ref_video_audios.ref_video_audio_0", "type": "AUDIO", "shape": 7})

        aud_slots: list[tuple[int, int]] = []
        for j, a_str in enumerate(auds[:3]):
            slot_idx = len(cond_inputs)
            cond_inputs.append({"name": f"ref_audios.ref_audio_{j}", "type": "AUDIO", "shape": 7})
            n_aud = g.add_node(
                "LoadAudio",
                [-260, 100 + (len(pics[:9]) + j) * 220],
                [285, 136],
                outputs=[{"name": "AUDIO", "type": "AUDIO"}],
                widgets_values=[Path(a_str).name, None, ""],
                title=f"🎵 Reference <Audio {j + 1}>",
            )
            aud_slots.append((n_aud, slot_idx))
        cond_inputs.append({"name": f"ref_audios.ref_audio_{len(auds[:3])}", "type": "AUDIO", "shape": 7})
        prompt_slot_idx = len(cond_inputs)
        cond_inputs.append({"name": "prompt", "type": "STRING", "widget": {"name": "prompt"}})

        n_cond = g.add_node(
            "MiniMaxH3ReferenceToVideo",
            [cond_x, cond_y],
            [410, 390],
            inputs=cond_inputs,
            outputs=[{"name": "positive", "type": "CONDITIONING"}, {"name": "LATENT", "type": "LATENT"}],
            widgets_values=[prompt_txt, s1_w, s1_h, frames, "match"],
        )
        g.connect(n_clip, 0, n_cond, 0, "CLIP")
        g.connect(n_vae_vid, 0, n_cond, 1, "VAE")
        if n_vae_aud is not None:
            g.connect(n_vae_aud, 0, n_cond, 2, "VAE")
        for n_img, s_idx in pic_slots:
            g.connect(n_img, 0, n_cond, s_idx, "IMAGE")
        for n_aud, s_idx in aud_slots:
            g.connect(n_aud, 0, n_cond, s_idx, "AUDIO")
        g.connect(n_prompt, 0, n_cond, prompt_slot_idx, "STRING")

    # 4. Sampling Controls (Noise, Sampler, Scheduler, Guider, SamplerCustomAdvanced)
    samp_x = 1530
    n_noise = g.add_node(
        "RandomNoise",
        [samp_x, 510],
        [270, 82],
        outputs=[{"name": "NOISE", "type": "NOISE"}],
        widgets_values=[actual_seed, "fixed"],
        title="🎲 Exact Seed",
    )

    n_ksel = g.add_node(
        "KSamplerSelect",
        [samp_x, 645],
        [270, 58],
        outputs=[{"name": "SAMPLER", "type": "SAMPLER"}],
        widgets_values=[comfy_sampler],
    )

    n_sched = g.add_node(
        "BasicScheduler",
        [samp_x, 340],
        [270, 106],
        inputs=[{"name": "model", "type": "MODEL"}],
        outputs=[{"name": "SIGMAS", "type": "SIGMAS"}],
        widgets_values=[scheduler_name, steps, 1],
    )
    g.connect(n_shift, 0, n_sched, 0, "MODEL")

    n_guider1 = g.add_node(
        "BasicGuider",
        [samp_x + 330, 180],
        [180, 46],
        inputs=[
            {"name": "model", "type": "MODEL"},
            {"name": "conditioning", "type": "CONDITIONING"},
        ],
        outputs=[{"name": "GUIDER", "type": "GUIDER"}],
    )
    g.connect(n_attn, 0, n_guider1, 0, "MODEL")
    g.connect(n_cond, 0, n_guider1, 1, "CONDITIONING")

    n_sampler1 = g.add_node(
        "SamplerCustomAdvanced",
        [samp_x + 560, 180],
        [225, 106],
        inputs=[
            {"name": "noise", "type": "NOISE"},
            {"name": "guider", "type": "GUIDER"},
            {"name": "sampler", "type": "SAMPLER"},
            {"name": "sigmas", "type": "SIGMAS"},
            {"name": "latent_image", "type": "LATENT"},
        ],
        outputs=[
            {"name": "output", "type": "LATENT"},
            {"name": "denoised_output", "type": "LATENT"},
        ],
        title="Stage 1 Sampler" if render_stages == 2 else "MiniMax-H3 Sampler",
    )
    g.connect(n_noise, 0, n_sampler1, 0, "NOISE")
    g.connect(n_guider1, 0, n_sampler1, 1, "GUIDER")
    g.connect(n_ksel, 0, n_sampler1, 2, "SAMPLER")
    g.connect(n_sched, 0, n_sampler1, 3, "SIGMAS")
    g.connect(n_cond, 1, n_sampler1, 4, "LATENT")

    final_latent_node = n_sampler1
    final_latent_slot = 0

    # 5. Optional Stage 2 Latent 3D Upscale + DiT Refinement (matching workflow-ultrawide.json)
    if render_stages == 2:
        up_x = samp_x + 840
        n_sep = g.add_node(
            "LTXVSeparateAVLatent",
            [up_x, 180],
            [180, 46],
            inputs=[{"name": "av_latent", "type": "LATENT"}],
            outputs=[
                {"name": "video_latent", "type": "LATENT"},
                {"name": "audio_latent", "type": "LATENT"},
            ],
        )
        g.connect(n_sampler1, 1, n_sep, 0, "LATENT")

        n_up3d = g.add_node(
            "MinimaxH3LatentUpscaler3D",
            [up_x + 230, 130],
            [330, 250],
            inputs=[{"name": "latent", "type": "*"}],
            outputs=[{"name": "latent", "type": "*"}],
            widgets_values=[
                upscaler_name,
                "target dimensions",
                final_w,
                final_h,
                32,
                True,
                True,
                "cuda",
                "bf16",
            ],
            properties={
                "aux_id": "LBH-123-AI/Comfyui_Minimax_h3_latent_Upscaler",
                "Node name for S&R": "MinimaxH3LatentUpscaler3D",
            },
        )
        g.connect(n_sep, 0, n_up3d, 0, "LATENT")

        n_concat = g.add_node(
            "LTXVConcatAVLatent",
            [up_x + 610, 180],
            [170, 46],
            inputs=[
                {"name": "video_latent", "type": "LATENT"},
                {"name": "audio_latent", "type": "LATENT"},
            ],
            outputs=[{"name": "latent", "type": "LATENT"}],
        )
        g.connect(n_up3d, 0, n_concat, 0, "LATENT")
        g.connect(n_sep, 1, n_concat, 1, "LATENT")

        n_msig = g.add_node(
            "ManualSigmas",
            [up_x + 540, 410],
            [270, 58],
            outputs=[{"name": "SIGMAS", "type": "SIGMAS"}],
            widgets_values=[stage2_sigmas],
        )

        n_guider2 = g.add_node(
            "BasicGuider",
            [up_x + 610, 310],
            [180, 46],
            inputs=[
                {"name": "model", "type": "MODEL"},
                {"name": "conditioning", "type": "CONDITIONING"},
            ],
            outputs=[{"name": "GUIDER", "type": "GUIDER"}],
        )
        g.connect(n_attn, 0, n_guider2, 0, "MODEL")
        g.connect(n_cond, 0, n_guider2, 1, "CONDITIONING")

        n_sampler2 = g.add_node(
            "SamplerCustomAdvanced",
            [up_x + 840, 180],
            [225, 106],
            inputs=[
                {"name": "noise", "type": "NOISE"},
                {"name": "guider", "type": "GUIDER"},
                {"name": "sampler", "type": "SAMPLER"},
                {"name": "sigmas", "type": "SIGMAS"},
                {"name": "latent_image", "type": "LATENT"},
            ],
            outputs=[
                {"name": "output", "type": "LATENT"},
                {"name": "denoised_output", "type": "LATENT"},
            ],
            title="Stage 2 High-Res Refine",
        )
        g.connect(n_noise, 0, n_sampler2, 0, "NOISE")
        g.connect(n_guider2, 0, n_sampler2, 1, "GUIDER")
        g.connect(n_ksel, 0, n_sampler2, 2, "SAMPLER")
        g.connect(n_msig, 0, n_sampler2, 3, "SIGMAS")
        g.connect(n_concat, 0, n_sampler2, 4, "LATENT")

        final_latent_node = n_sampler2
        final_latent_slot = 0
        dec_x = up_x + 1130
    else:
        dec_x = samp_x + 860

    # 6. Decode & Save Nodes
    n_vdec = g.add_node(
        "VAEDecode",
        [dec_x, 280],
        [160, 46],
        inputs=[
            {"name": "samples", "type": "LATENT"},
            {"name": "vae", "type": "VAE"},
        ],
        outputs=[{"name": "IMAGE", "type": "IMAGE"}],
    )
    g.connect(final_latent_node, final_latent_slot, n_vdec, 0, "LATENT")
    g.connect(n_vae_vid, 0, n_vdec, 1, "VAE")

    if is_image_mode:
        n_save_img = g.add_node(
            "SaveImage",
            [dec_x + 230, 180],
            [420, 360],
            inputs=[{"name": "images", "type": "IMAGE"}],
            widgets_values=["Tela_H3_Image"],
        )
        g.connect(n_vdec, 0, n_save_img, 0, "IMAGE")
    else:
        n_adec = g.add_node(
            "VAEDecodeAudio",
            [dec_x, 160],
            [175, 46],
            inputs=[
                {"name": "samples", "type": "LATENT"},
                {"name": "vae", "type": "VAE"},
            ],
            outputs=[{"name": "AUDIO", "type": "AUDIO"}],
        )
        g.connect(final_latent_node, final_latent_slot, n_adec, 0, "LATENT")
        if n_vae_aud is not None:
            g.connect(n_vae_aud, 0, n_adec, 1, "VAE")

        n_cvid = g.add_node(
            "CreateVideo",
            [dec_x + 230, 170],
            [285, 174],
            inputs=[
                {"name": "images", "type": "IMAGE"},
                {"name": "audio", "type": "AUDIO", "shape": 7},
            ],
            outputs=[{"name": "VIDEO", "type": "VIDEO"}],
            widgets_values=[24, 8, "sRGB", "auto", "auto"],
        )
        g.connect(n_vdec, 0, n_cvid, 0, "IMAGE")
        g.connect(n_adec, 0, n_cvid, 1, "AUDIO")

        n_svid = g.add_node(
            "SaveVideo",
            [dec_x + 575, 170],
            [460, 310],
            inputs=[{"name": "video", "type": "VIDEO"}],
            outputs=[{"name": "video", "type": "VIDEO"}],
            widgets_values=["video/Tela_H3", "auto", "auto", "auto"],
        )
        g.connect(n_cvid, 0, n_svid, 0, "VIDEO")

    # 7. Summary & Thai Draft Note Nodes along the bottom row
    mode_map = {
        "ref2va": "Ref2VA (Reference-to-Video+Audio)",
        "t2v": "FL2VA / T2VA (Keyframe / Text-to-Video+Audio)",
        "image": "Image Still (H3-Image High-Res)",
    }
    summary_lines = [
        "=== Tela Studio Pro | Minimax H3 — Render Metadata ===",
        f"Rendered At   : {meta.get('rendered_at', '')}",
        f"Studio Mode   : {mode_map.get(tab, tab)}",
        f"Tela Model    : {ckpt_orig}",
        f"ComfyUI UNET  : {comfy_unet}",
        f"Pipeline      : {'2-Stage Latent Upscale' if render_stages == 2 else '1-Stage Direct Render'}",
        f"Resolution    : {final_w}x{final_h} (Aspect {meta.get('aspect', '16:9')})",
        f"Duration      : {meta.get('duration_s', 15)}s ({frames} frames @ 24 fps)",
        f"Exact Seed    : {actual_seed}",
        f"Sampler/Steps : {raw_sampler} (ComfyUI: {comfy_sampler}) · {steps} steps · Shift {meta.get('shift', '12/3')} · CFG {meta.get('cfg', 1.0)}",
        f"Spark / Cache : Spark={'ON' if meta.get('spark', True) else 'OFF'} · RefCache={meta.get('ref_cache', 'auto')} · Audio={meta.get('audio_mode', 'generate')}",
    ]
    if dwd_adapter:
        summary_lines.append(f"DWD Adapter   : {Path(dwd_adapter).name}")
    if refmods:
        summary_lines.append("RefMods       : " + ", ".join(f"{r.get('name')} ({r.get('strength', '1.0')})" for r in refmods))

    g.add_node(
        "Note",
        [570, 560],
        [430, 260],
        widgets_values=["\n".join(summary_lines)],
        title="⚡ Tela Studio Pro — Render Recipe",
        color="#1e293b",
        bgcolor="#0f172a",
    )

    if thai_draft and thai_draft != prompt_txt:
        g.add_node(
            "Note",
            [1030, 770],
            [520, 155],
            widgets_values=[thai_draft],
            title="🇹🇭 ต้นฉบับภาษาไทย (Thai Draft)",
            color="#3b0764",
            bgcolor="#1e1b4b",
        )

    return g.finalize()


def _escape_ffmetadata_value(val: str) -> str:
    val = val.replace("\\", "\\\\")
    val = val.replace("=", "\\=")
    val = val.replace(";", "\\;")
    val = val.replace("#", "\\#")
    val = val.replace("\n", "\\\n")
    return val


def _make_png_text_chunk(keyword: str, latin1_text: str) -> bytes:
    payload = keyword.encode("latin-1") + b"\x00" + latin1_text.encode("latin-1")
    crc = zlib.crc32(b"tEXt" + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + b"tEXt" + payload + struct.pack(">I", crc)


def _embed_png_chunks(png_path: Path, envelope: dict) -> tuple[bool, str]:
    raw = png_path.read_bytes()
    if not raw.startswith(PNG_SIG):
        return False, "Not a valid PNG file"

    # ensure_ascii=True makes JSON pure ASCII (\uXXXX escapes for Thai),
    # which is 100% valid in PNG tEXt (Latin-1) AND decodes back to full UTF-8 via JSON.parse() in ComfyUI!
    wf_ascii = json.dumps(envelope["workflow"], ensure_ascii=True, separators=(",", ":"))
    tela_ascii = json.dumps(envelope["tela_studio"], ensure_ascii=True, separators=(",", ":"))

    new_chunks = _make_png_text_chunk("workflow", wf_ascii) + _make_png_text_chunk("tela_studio", tela_ascii)

    # Insert right before IEND
    offset = 8
    out_parts = [PNG_SIG]
    inserted = False
    while offset + 8 <= len(raw):
        length = struct.unpack(">I", raw[offset : offset + 4])[0]
        ctype = raw[offset + 4 : offset + 8]
        chunk_end = offset + 12 + length
        if chunk_end > len(raw):
            break
        if ctype == b"tEXt":
            data = raw[offset + 8 : offset + 8 + length]
            key = data.split(b"\x00", 1)[0]
            if key in (b"workflow", b"tela_studio"):
                offset = chunk_end
                continue
        if ctype == b"IEND" and not inserted:
            out_parts.append(new_chunks)
            inserted = True
        out_parts.append(raw[offset:chunk_end])
        offset = chunk_end

    if not inserted:
        return False, "Malformed PNG (missing IEND)"

    tmp_png = png_path.with_suffix(".meta_tmp.png")
    try:
        tmp_png.write_bytes(b"".join(out_parts))
        ok_rep, err_rep = _safe_replace_with_retry(tmp_png, png_path)
        if not ok_rep:
            tmp_png.unlink(missing_ok=True)
            return False, f"PNG replace locked: {err_rep}"
        return True, "PNG metadata embedded"
    finally:
        if tmp_png.exists():
            tmp_png.unlink(missing_ok=True)


def _embed_mp4_comment(mp4_path: Path, envelope: dict) -> tuple[bool, str]:
    # Embed BOTH:
    # 1. `workflow` custom ISOBMFF mdta key (via `-movflags +use_metadata_tags+faststart`) -> read natively by ComfyUI Canvas drag-and-drop!
    # 2. `tela_studio` custom ISOBMFF mdta key + `comment` (`©cmt`) envelope -> read natively by Tela Studio Pro, ComfyUI-VideoHelperSuite, and ffprobe!
    wf_str = json.dumps(envelope["workflow"], ensure_ascii=False, separators=(",", ":"))
    ts_str = json.dumps(envelope["tela_studio"], ensure_ascii=False, separators=(",", ":"))
    env_str = json.dumps(envelope, ensure_ascii=False, separators=(",", ":"))
    ffmeta_content = (
        ";FFMETADATA1\n"
        + "workflow=" + _escape_ffmetadata_value(wf_str) + "\n"
        + "tela_studio=" + _escape_ffmetadata_value(ts_str) + "\n"
        + "comment=" + _escape_ffmetadata_value(env_str) + "\n"
    )

    tmp_dir = mp4_path.parent
    fd_meta, meta_file = tempfile.mkstemp(prefix="_ffmeta_", suffix=".txt", dir=str(tmp_dir))
    os.close(fd_meta)
    tmp_mp4 = mp4_path.with_suffix(".meta_tmp.mp4")

    try:
        Path(meta_file).write_text(ffmeta_content, encoding="utf-8")
        cmd = [
            _resolve_media_tool("ffmpeg"),
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(mp4_path),
            "-i",
            str(meta_file),
            "-map",
            "0",
            "-map_metadata",
            "1",
            "-c",
            "copy",
            "-movflags",
            "+use_metadata_tags+faststart",
            str(tmp_mp4),
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=45.0,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if proc.returncode != 0 or not tmp_mp4.is_file() or tmp_mp4.stat().st_size == 0:
            if tmp_mp4.exists():
                tmp_mp4.unlink(missing_ok=True)
            return False, (proc.stderr or "ffmpeg metadata copy failed").strip()
        ok_rep, err_rep = _safe_replace_with_retry(tmp_mp4, mp4_path)
        if not ok_rep:
            return False, f"MP4 replace locked (saved in sidecar index): {err_rep}"
        return True, "MP4 metadata embedded"
    except Exception as exc:
        return False, str(exc)
    finally:
        Path(meta_file).unlink(missing_ok=True)
        if tmp_mp4.exists():
            try:
                tmp_mp4.unlink(missing_ok=True)
            except OSError:
                pass


def embed_dual_metadata(media_path: Path, tela_meta: dict) -> tuple[bool, str]:
    meta_copy = dict(tela_meta)
    meta_copy.setdefault("version", 1)
    meta_copy.setdefault("rendered_at", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    save_sidecar_metadata(media_path, meta_copy)
    if not media_path.is_file():
        return False, "Output file does not exist"

    envelope = {
        "tela_studio": meta_copy,
        "workflow": build_comfy_summary_workflow(meta_copy),
    }

    ext = media_path.suffix.lower()
    try:
        if ext == ".png":
            return _embed_png_chunks(media_path, envelope)
        if ext in {".mp4", ".mov", ".mkv", ".webm"}:
            return _embed_mp4_comment(media_path, envelope)
    except Exception as exc:
        return False, str(exc)
    return False, f"Unsupported extension for metadata: {ext}"


# ---------------------------------------------------------------------------
# Metadata Extraction (Supports Tela Studio MP4/PNG + ComfyUI MP4/PNG!)
# ---------------------------------------------------------------------------
def _parse_png_text_chunks(raw: bytes) -> dict[str, str]:
    found: dict[str, str] = {}
    if not raw.startswith(PNG_SIG):
        return found
    offset = 8
    while offset + 8 <= len(raw):
        length = struct.unpack(">I", raw[offset : offset + 4])[0]
        ctype = raw[offset + 4 : offset + 8]
        chunk_data = raw[offset + 8 : offset + 8 + length]
        offset += 12 + length
        if ctype == b"tEXt" and b"\x00" in chunk_data:
            k, v = chunk_data.split(b"\x00", 1)
            found[k.decode("latin-1", errors="replace")] = v.decode("latin-1", errors="replace")
        elif ctype == b"iTXt" and b"\x00" in chunk_data:
            parts = chunk_data.split(b"\x00", 5)
            if len(parts) >= 6:
                k = parts[0].decode("latin-1", errors="replace")
                comp_flag = parts[1][:1] if parts[1] else b"\x00"
                txt_bytes = parts[5]
                if comp_flag == b"\x01":
                    try:
                        txt_bytes = zlib.decompress(txt_bytes)
                    except Exception:
                        pass
                found[k] = txt_bytes.decode("utf-8", errors="replace")
    return found


def _scan_mp4_cmt_bytes(raw: bytes) -> str | None:
    idx = raw.rfind(b"\xa9cmt")
    if idx >= 0 and idx + 20 <= len(raw) and raw[idx + 8 : idx + 12] == b"data":
        sz = struct.unpack(">I", raw[idx + 4 : idx + 8])[0] - 16
        if 0 < sz <= len(raw) - (idx + 20):
            return raw[idx + 20 : idx + 20 + sz].decode("utf-8", errors="replace")
    return None


def _convert_comfy_to_tela_settings(wf_or_prompt: dict) -> dict:
    """
    Best-effort importer when a user drops a ComfyUI-rendered MP4/PNG onto Tela Studio Pro!
    Extracts prompt text, seed, width x height, frames/duration, and LoRAs from ComfyUI nodes.
    """
    extracted: dict = {}
    nodes = wf_or_prompt.get("nodes")
    if isinstance(nodes, list):
        # LiteGraph workflow format
        best_prompt = ""
        for n in nodes:
            ntype = str(n.get("type") or "")
            wvals = n.get("widgets_values")
            if isinstance(wvals, dict):
                wlist = list(wvals.values())
            elif isinstance(wvals, list):
                wlist = wvals
            else:
                wlist = []

            if ntype in ("RandomNoise", "KSampler", "KSamplerAdvanced", "PrimitiveInt"):
                title_low = str(n.get("title") or "").lower()
                if ntype != "PrimitiveInt" or "seed" in title_low:
                    for v in wlist:
                        if isinstance(v, int) and v > 0:
                            extracted.setdefault("seed", v)
                            break

            if "Lora" in ntype and len(wlist) >= 2 and isinstance(wlist[0], str) and wlist[0].endswith(".safetensors"):
                extracted.setdefault("loras", []).append(
                    {"file": wlist[0], "strength": str(wlist[1]), "mode": "auto"}
                )

            if ntype == "UNETLoader" and len(wlist) >= 1 and isinstance(wlist[0], str) and wlist[0].endswith(".safetensors"):
                extracted.setdefault("checkpoint", wlist[0])

            if ntype == "KSamplerSelect" and len(wlist) >= 1 and isinstance(wlist[0], str):
                extracted.setdefault("sampler", wlist[0])

            if ntype == "BasicScheduler" and len(wlist) >= 2 and isinstance(wlist[0], str):
                extracted.setdefault("stage1_scheduler", wlist[0])
                if isinstance(wlist[1], int) and wlist[1] >= 1:
                    extracted.setdefault("steps", wlist[1])

            if ntype == "ManualSigmas" and len(wlist) >= 1 and isinstance(wlist[0], str):
                extracted.setdefault("stage2_sigmas", wlist[0].strip())

            if ntype in ("MinimaxH3LatentUpscaler3D", "MiniMaxH3LatentUpscaleWithModel"):
                extracted["render_stages"] = 2

            if ntype in ("MiniMaxH3ReferenceToVideo", "MiniMaxH3ImageToVideo", "CLIPTextEncode", "Note", "PrimitiveStringMultiline") or "Prompt" in ntype:
                for v in wlist:
                    if isinstance(v, str) and len(v.strip()) > len(best_prompt) and "===" not in v[:20]:
                        best_prompt = v.strip()
                if ntype == "MiniMaxH3ImageToVideo" and len(wlist) >= 4:
                    if isinstance(wlist[1], int) and isinstance(wlist[2], int):
                        extracted["size"] = f"{wlist[1]}x{wlist[2]}"
                    if isinstance(wlist[3], int) and wlist[3] >= 5:
                        extracted["duration_s"] = max(3, min(15, int(round(wlist[3] / 24.0))))

        if best_prompt:
            extracted["prompt"] = best_prompt
    elif isinstance(wf_or_prompt, dict):
        # API prompt graph format { "node_id": { "class_type": ..., "inputs": {...} } }
        best_prompt = ""
        for _, nd in wf_or_prompt.items():
            if not isinstance(nd, dict):
                continue
            ctype = str(nd.get("class_type") or "")
            inps = nd.get("inputs") or {}
            if not isinstance(inps, dict):
                continue
            for sk in ("noise_seed", "seed"):
                if isinstance(inps.get(sk), int) and inps[sk] >= 0:
                    extracted.setdefault("seed", inps[sk])
            if "prompt" in inps and isinstance(inps["prompt"], str) and len(inps["prompt"]) > len(best_prompt):
                best_prompt = inps["prompt"].strip()
            if "text" in inps and isinstance(inps["text"], str) and len(inps["text"]) > len(best_prompt):
                best_prompt = inps["text"].strip()
            if isinstance(inps.get("width"), int) and isinstance(inps.get("height"), int):
                extracted["size"] = f"{inps['width']}x{inps['height']}"
            if isinstance(inps.get("length"), int) and inps["length"] >= 5:
                extracted["duration_s"] = max(3, min(15, int(round(inps["length"] / 24.0))))
            if isinstance(inps.get("lora_name"), str) and inps["lora_name"].endswith(".safetensors"):
                extracted.setdefault("loras", []).append(
                    {
                        "file": inps["lora_name"],
                        "strength": str(inps.get("strength_model", 1.0)),
                        "mode": "auto",
                    }
                )
        if best_prompt:
            extracted["prompt"] = best_prompt

    return extracted


def _hydrate_ref_slots(settings: dict, output_dir: Path, upload_dir: Path) -> dict:
    """
    Converts saved reference file paths back into UI slot objects {name, path, url}
    whenever those files still exist on the local machine.
    """
    out = dict(settings)

    def _slot_obj(p_str: str) -> dict | None:
        if not p_str:
            return None
        p = Path(p_str)
        if not p.is_file():
            migrated = upload_dir / p.name
            if migrated.is_file():
                p = migrated
            else:
                return None
        try:
            rel_up = p.resolve().relative_to(upload_dir.resolve()).as_posix()
            url = "/media/_uploads/" + "/".join(urllib.parse.quote(seg) for seg in rel_up.split("/"))
            return {"name": p.name, "path": str(p), "url": url}
        except Exception:
            pass
        try:
            rel_out = p.resolve().relative_to(output_dir.resolve()).as_posix()
            url = "/media/" + "/".join(urllib.parse.quote(seg) for seg in rel_out.split("/"))
            return {"name": p.name, "path": str(p), "url": url}
        except Exception:
            # Copy external reference file into _uploads cache if needed so browser preview works
            dst = upload_dir / f"meta_{p.stat().st_mtime_ns}_{p.name}"
            if not dst.exists():
                shutil.copy2(p, dst)
            return {
                "name": p.name,
                "path": str(p),
                "url": "/media/_uploads/" + urllib.parse.quote(dst.name),
            }

    out["ref_image_slots"] = [s for s in (_slot_obj(x) for x in (settings.get("ref_images") or [])) if s]
    out["ref_video_slots"] = [s for s in (_slot_obj(x) for x in (settings.get("ref_videos") or [])) if s]
    out["ref_audio_slots"] = [s for s in (_slot_obj(x) for x in (settings.get("ref_audios") or [])) if s]
    out["first_frame_slot"] = _slot_obj(settings.get("first_frame") or "")
    out["last_frame_slot"] = _slot_obj(settings.get("last_frame") or "")
    out["canvas_slot"] = _slot_obj(settings.get("canvas_path") or "")
    out["mask_slot"] = _slot_obj(settings.get("mask_path") or "")
    return out


def extract_metadata_from_file(file_path: Path, output_dir: Path, upload_dir: Path, original_filename: str = "") -> dict:
    if not file_path.is_file():
        return {"ok": False, "error": f"ไม่พบไฟล์: {file_path}"}

    ext = file_path.suffix.lower()
    candidates: list[str] = []

    if ext == ".png":
        chunks = _parse_png_text_chunks(file_path.read_bytes())
        for k in ("tela_studio", "comment", "workflow", "prompt"):
            if k in chunks:
                if k == "tela_studio":
                    try:
                        ts_obj = json.loads(chunks[k])
                        if isinstance(ts_obj, dict):
                            return {
                                "ok": True,
                                "source": "tela_studio",
                                "filename": file_path.name,
                                "settings": _hydrate_ref_slots(ts_obj, output_dir, upload_dir),
                            }
                    except Exception:
                        pass
                candidates.append(chunks[k])
    else:
        # 1. Fast ffprobe format tag check (prefer bundled bin\ffprobe.exe)
        try:
            proc = subprocess.run(
                [_resolve_media_tool("ffprobe"), "-v", "quiet", "-print_format", "json", "-show_format", str(file_path)],
                capture_output=True,
                text=True,
                timeout=10.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if proc.returncode == 0 and proc.stdout.strip():
                fmt_tags = (json.loads(proc.stdout).get("format") or {}).get("tags") or {}
                # Prioritize `tela_studio` first, then `comment`, then `workflow`/`prompt`
                ordered_keys = sorted(
                    fmt_tags.keys(),
                    key=lambda k: {"tela_studio": 0, "comment": 1, "workflow": 2, "prompt": 3, "description": 4}.get(k.lower(), 9),
                )
                for k in ordered_keys:
                    v = fmt_tags[k]
                    if k.lower() in ("tela_studio", "comment", "workflow", "prompt", "description") and isinstance(v, str):
                        candidates.append(v)
        except Exception:
            pass

        # 2. Raw MP4 ©cmt fallback
        if not candidates:
            raw_cmt = _scan_mp4_cmt_bytes(file_path.read_bytes())
            if raw_cmt:
                candidates.append(raw_cmt)

    # Parse candidates for `tela_studio` first, then ComfyUI `workflow`/`prompt`
    comfy_fallback: dict = {}
    for raw_json in candidates:
        try:
            obj = json.loads(raw_json)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue

        if isinstance(obj.get("tela_studio"), dict):
            return {
                "ok": True,
                "source": "tela_studio",
                "filename": file_path.name,
                "settings": _hydrate_ref_slots(obj["tela_studio"], output_dir, upload_dir),
            }
        if "checkpoint" in obj and "prompt" in obj and "sampler" in obj:
            return {
                "ok": True,
                "source": "tela_studio",
                "filename": file_path.name,
                "settings": _hydrate_ref_slots(obj, output_dir, upload_dir),
            }

        # Check ComfyUI envelope or direct workflow/prompt
        wf = obj.get("workflow") if isinstance(obj.get("workflow"), dict) else (obj if "nodes" in obj else None)
        if wf:
            comfy_fallback.update(_convert_comfy_to_tela_settings(wf))
        pr = obj.get("prompt") if isinstance(obj.get("prompt"), dict) else None
        if pr:
            for k, v in _convert_comfy_to_tela_settings(pr).items():
                comfy_fallback.setdefault(k, v)

    if comfy_fallback:
        return {
            "ok": True,
            "source": "comfyui",
            "filename": file_path.name,
            "settings": comfy_fallback,
        }

    # 3. Fallback to outputs/_metadata_index.json sidecar store (and self-heal file tags if unlocked)
    sidecar_meta = _lookup_sidecar_metadata(file_path, output_dir, original_filename)
    if isinstance(sidecar_meta, dict):
        heal_target = output_dir / original_filename if (original_filename and (output_dir / original_filename).is_file()) else file_path
        try:
            embed_dual_metadata(heal_target, sidecar_meta)
        except Exception:
            pass
        return {
            "ok": True,
            "source": "tela_studio",
            "filename": original_filename or file_path.name,
            "settings": _hydrate_ref_slots(sidecar_meta, output_dir, upload_dir),
        }

    return {
        "ok": False,
        "error": f"ไม่พบ Metadata การตั้งค่าในไฟล์ '{file_path.name}' (คลิปที่เรนเดอร์ก่อนเปิดระบบฝัง Metadata จะยังไม่มีข้อมูลฝังในไฟล์ครับ)",
    }
