import datetime
import os
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HF_BASE = "https://huggingface.co"


def _hf_url(repo: str, rpath: str) -> str:
    return f"{HF_BASE}/{repo}/resolve/main/{rpath}"


def detect_recommended_profile(gpu_cc: int = 0, vram_mb: int = 0, ram_gb: float = 0.0) -> str:
    """
    Picks the friendliest default weight profile for the user's GPU:
    - Default starter recommendation: 'int4_plato' (11.8 GB INT4 DiT + 4.3 GB Qwen3-VL 2B + Plato Key — saves >10 GB disk & loads 4x faster).
    - Users can switch to 'int4' (full 32B INT4), 'nvfp4' (RTX 50 Blackwell), or 'int8' with 1 click.
    """
    return "int4_plato"


def _normalize_profile(profile: str, gpu_cc: int = 0) -> str:
    p = (profile or "").strip().lower()
    if p in {"int4_plato", "int4", "nvfp4", "int8"}:
        return p
    return detect_recommended_profile(gpu_cc=gpu_cc)


def _find_existing_file(rel_subpath: str, roots: list[Path], alt_names: tuple[str, ...] = ()) -> Path | None:
    rel = Path(rel_subpath)
    sub_dir = rel.parent
    candidates = [rel.name, *alt_names]
    def sub_dirs_to_scan(sd: Path) -> list[Path]:
        if sd.name == "vae_approx":
            return [sd, Path("vae")]
        if sd.name == "vae":
            return [sd, Path("vae_approx")]
        if sd.name == "upscale_models":
            return [sd, Path("diffusion_models")]
        if sd.name == "diffusion_models":
            return [sd, Path("upscale_models")]
        return [sd]

    for root in roots:
        if not root or not root.is_dir():
            continue
        for cname in candidates:
            for sd in sub_dirs_to_scan(sub_dir):
                p = root / sd / cname
                if p.is_file() and p.stat().st_size > 1024 * 64:
                    return p
            # Also check recursive inside loras/ if sub_dir is loras
            if sub_dir.name == "loras" and (root / "loras").is_dir():
                for hit in (root / "loras").rglob(cname):
                    if hit.is_file() and hit.stat().st_size > 1024 * 64:
                        return hit
    return None


def _checkpoint_matches_profile_tier(filename: str, prof: str) -> bool:
    low = (filename or "").lower()
    p = (prof or "").strip().lower()
    if p == "nvfp4":
        return "nvfp4" in low
    if p in {"int4", "int4_plato"}:
        return "int4" in low and "nvfp4" not in low
    if p == "int8":
        return not any(tok in low for tok in ("nvfp4", "int4", "fp4", "w4a4"))
    return True


def _find_any_matching_checkpoint(
    roots: list[Path],
    keywords: tuple[str, ...],
    exclude: tuple[str, ...] = (),
    prof_filter: str = "",
) -> Path | None:
    for root in roots:
        dm = root / "diffusion_models"
        if not dm.is_dir():
            continue
        for f in sorted(dm.glob("*.safetensors")):
            low = f.name.lower()
            if f.stat().st_size < 1024 * 1024 * 100:
                continue
            if any(ex in low for ex in exclude):
                continue
            if prof_filter and not _checkpoint_matches_profile_tier(low, prof_filter):
                continue
            if any(kw in low for kw in keywords):
                return f
    return None


def build_model_catalog(
    tela_models_dir: Path,
    comfy_models_dir: Path | None = None,
    use_comfy: bool = True,
    profile: str = "",
    gpu_cc: int = 0,
) -> dict:
    prof = _normalize_profile(profile, gpu_cc=gpu_cc)
    roots: list[Path] = [tela_models_dir]
    if use_comfy and comfy_models_dir and comfy_models_dir.is_dir():
        if comfy_models_dir.resolve() != tela_models_dir.resolve():
            roots.append(comfy_models_dir)

    # Profile-dependent files
    if prof == "nvfp4":
        te_file = (
            "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
            _hf_url("Comfy-Org/MiniMax-H3", "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"),
            15_690_000_000,
            "Qwen3-VL 32B Text/Vision Encoder (NVFP4-AWQ · RTX 50)",
        )
        ref2va_file = (
            "diffusion_models/minimax-h3-ref2va-nvfp4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-NVFP4", "dit/minimax-h3-ref2va-nvfp4.safetensors"),
            12_830_000_000,
            "MiniMax-H3 Ref2VA NVFP4 (12.8 GB · RTX 50 เร็วสุด)",
        )
        fl2va_file = (
            "diffusion_models/minimax-h3-fl2va-nvfp4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-NVFP4", "dit/minimax-h3-fl2va-nvfp4.safetensors"),
            12_830_000_000,
        )
        img_file = (
            "diffusion_models/minimax-h3-image-nvfp4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-NVFP4", "dit/minimax-h3-image-nvfp4.safetensors"),
            12_840_000_000,
        )
        viggle_file = (
            "diffusion_models/viggle-remake-swap-nvfp4.safetensors",
            _hf_url("sfumato-ai/Viggle-Remake-NVFP4", "dit/viggle-remake-swap-nvfp4.safetensors"),
            12_830_000_000,
        )
        viggle_edit_file = (
            "diffusion_models/viggle-remake-edit-nvfp4.safetensors",
            _hf_url("sfumato-ai/Viggle-Remake-NVFP4", "dit/viggle-remake-edit-nvfp4.safetensors"),
            12_830_000_000,
        )
    elif prof == "int8":
        te_file = (
            "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
            _hf_url("Comfy-Org/MiniMax-H3", "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors"),
            27_140_000_000,
            "Qwen3-VL 32B Text/Vision Encoder (INT8 เต็มพิกัด 27.1 GB)",
        )
        ref2va_file = (
            "diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors",
            _hf_url("Comfy-Org/MiniMax-H3", "diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors"),
            20_970_000_000,
            "MiniMax-H3 Ref2VA INT8 มาตรฐาน (21.0 GB)",
        )
        fl2va_file = (
            "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors",
            _hf_url("Comfy-Org/MiniMax-H3", "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"),
            20_970_000_000,
        )
        img_file = (
            "diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors",
            _hf_url("Comfy-Org/MiniMax-H3-Image", "diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors"),
            20_980_000_000,
        )
        viggle_file = (
            "diffusion_models/viggle_remake_swap_pruned_int8_convrot.safetensors",
            _hf_url("Viggle/Viggle-Remake", "int8/viggle_remake_swap_pruned_int8_convrot.safetensors"),
            20_970_000_000,
        )
        viggle_edit_file = (
            "diffusion_models/viggle_remake_edit_pruned_int8_convrot.safetensors",
            _hf_url("Viggle/Viggle-Remake", "int8/viggle_remake_edit_pruned_int8_convrot.safetensors"),
            20_970_000_000,
        )
    else:
        te_file = (
            "text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-INT4", "text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors"),
            14_730_000_000,
            "Qwen3-VL 32B Text/Vision Encoder (INT4 ประหยัดแรม · ใช้ได้ทุกการ์ด RTX)",
        )
        ref2va_file = (
            "diffusion_models/minimax-h3-ref2va-int4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-INT4", "dit/minimax-h3-ref2va-int4.safetensors"),
            11_770_000_000,
            "MiniMax-H3 Ref2VA INT4 (11.8 GB · ประหยัด VRAM ใช้ได้ทุกการ์ด RTX 30/40/50)",
        )
        fl2va_file = (
            "diffusion_models/minimax-h3-fl2va-int4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-INT4", "dit/minimax-h3-fl2va-int4.safetensors"),
            11_780_000_000,
        )
        img_file = (
            "diffusion_models/minimax-h3-image-int4.safetensors",
            _hf_url("sfumato-ai/MiniMax-H3-INT4", "dit/minimax-h3-image-int4.safetensors"),
            11_790_000_000,
        )
        viggle_file = (
            "diffusion_models/viggle-remake-swap-int4.safetensors",
            _hf_url("sfumato-ai/Viggle-Remake-INT4", "dit/viggle-remake-swap-int4.safetensors"),
            11_780_000_000,
        )
        viggle_edit_file = (
            "diffusion_models/viggle-remake-edit-int4.safetensors",
            _hf_url("sfumato-ai/Viggle-Remake-INT4", "dit/viggle-remake-edit-int4.safetensors"),
            11_780_000_000,
        )

    prof_label = "INT4" if prof == "int4_plato" else prof.upper()
    plato_2b_files = [
        {
            "rel_path": "text_encoders/qwen3vl_2b_bf16.safetensors",
            "url": _hf_url("Qwen/Qwen3-VL-2B-Instruct", "model.safetensors"),
            "approx_bytes": 4_255_140_312,
            "alt_names": ("qwen3vl_2b_instruct_bf16.safetensors", "qwen3vl_2b_int8_convrot.safetensors"),
        },
        {
            "rel_path": "plato_keys/qwen3vl_2b_to_h3_32b_ridge.safetensors",
            "url": f"{HF_BASE}/datasets/sfumato-ai/tela-showcase/resolve/main/plato-keys/keys/qwen3vl_2b_to_h3_32b_ridge.safetensors",
            "approx_bytes": 42_022_140,
            "alt_names": (),
        },
    ]
    plato_8b_files = [
        {
            "rel_path": "text_encoders/qwen3vl_8b_int8_convrot.safetensors",
            "url": _hf_url("Comfy-Org/Qwen3-VL", "text_encoders/qwen3vl_8b_int8_convrot.safetensors"),
            "approx_bytes": 9_350_798_360,
            "alt_names": ("qwen3vl_8b_w4a8.safetensors", "qwen3vl_8b_bf16.safetensors", "qwen3vl_8b_nvfp4.safetensors"),
        },
        {
            "rel_path": "plato_keys/qwen3vl_8b_to_h3_32b_ridge.safetensors",
            "url": f"{HF_BASE}/datasets/sfumato-ai/tela-showcase/resolve/main/plato-keys/keys/qwen3vl_8b_to_h3_32b_ridge.safetensors",
            "approx_bytes": 83_981_564,
            "alt_names": (),
        },
    ]
    te_alt_names_by_prof = {
        "nvfp4": (),
        "int8": ("qwen3vl_32b_minimax_h3_bf16.safetensors",),
        "int4": (),
        "int4_plato": (),
    }
    fl2va_alt_names_by_prof = {
        "nvfp4": ("minimax_h3_fl2va_nvfp4.safetensors",),
        "int8": ("minimax_h3_fl2va_pruned_bf16.safetensors",),
        "int4": ("minimax_h3_fl2va_int4.safetensors",),
        "int4_plato": ("minimax_h3_fl2va_int4.safetensors",),
    }
    img_alt_names_by_prof = {
        "nvfp4": ("minimax_h3_image_nvfp4.safetensors",),
        "int8": ("minimax_h3_image_pruned_bf16.safetensors",),
        "int4": ("minimax_h3_image_int4.safetensors",),
        "int4_plato": ("minimax_h3_image_int4.safetensors",),
    }
    viggle_swap_alt_by_prof = {
        "nvfp4": ("viggle_remake_swap_nvfp4.safetensors",),
        "int8": ("viggle_remake_swap_pruned_bf16.safetensors",),
        "int4": ("viggle_remake_swap_int4.safetensors",),
        "int4_plato": ("viggle_remake_swap_int4.safetensors",),
    }
    viggle_edit_alt_by_prof = {
        "nvfp4": ("viggle_remake_edit_nvfp4.safetensors",),
        "int8": ("viggle_remake_edit_pruned_bf16.safetensors",),
        "int4": ("viggle_remake_edit_int4.safetensors",),
        "int4_plato": ("viggle_remake_edit_int4.safetensors",),
    }

    req_te_entry = (
        {
            "id": "req_text_encoder",
            "category": "required",
            "group": "required",
            "short_th": "3. Plato Key + Qwen3-VL 2B ★",
            "short_en": "3. Plato Key + Qwen3-VL 2B ★",
            "title_th": "3. สมองแปลภาษา Plato Key + Qwen3-VL 2B (4.3 GB · แนะนำเริ่มต้น โหลดไว ประหยัดแรม 84% ★)",
            "title_en": "3. Plato Key + Qwen3-VL 2B Compact Encoder (4.3 GB · Recommended Starter ★)",
            "desc_th": "ตัวอ่าน Prompt และภาพอ้างอิงขนาดกะทัดรัด (ประหยัดพื้นที่ดิสก์กว่า 10 GB โหลดไวขึ้น 4 เท่า · หากมี Qwen3-VL 32B ในเครื่องอยู่แล้วถือว่าพร้อมใช้ทันที)",
            "desc_en": "Compact 4.3 GB Qwen3-VL 2B + 42 MB Plato Key projection (4× faster cold prompt encode; any installed Qwen3-VL 32B also satisfies this).",
            "gated": False,
            "files": plato_2b_files,
        }
        if prof == "int4_plato"
        else {
            "id": "req_text_encoder",
            "category": "required",
            "group": "required",
            "short_th": f"3. Qwen3-VL 32B ({prof_label})",
            "short_en": f"3. Qwen3-VL 32B ({prof_label})",
            "title_th": f"3. {te_file[3]}",
            "title_en": f"3. {te_file[3]}",
            "desc_th": "สมองหลัก 32B เต็มพิกัดตรงตามฟอร์แมตชุดโมเดลที่เลือก (หากมีชุด Plato Key อยู่แล้ว สามารถกดโหลดเฉพาะข้อ 4 ได้เลยครับ)",
            "desc_en": "Full 32B multimodal encoder matching your selected format profile (if Plato Key is installed, you can download item 4 alone).",
            "gated": False,
            "files": [
                {
                    "rel_path": te_file[0],
                    "url": te_file[1],
                    "approx_bytes": te_file[2],
                    "alt_names": te_alt_names_by_prof.get(prof, ()),
                }
            ],
        }
    )

    raw_items = [
        # ==================== CATEGORY 1: REQUIRED ====================
        {
            "id": "req_video_vae",
            "category": "required",
            "group": "required",
            "short_th": "1. Video VAE (ถอดรหัสภาพ)",
            "short_en": "1. Video VAE (3D Decoder)",
            "title_th": "1. Video VAE (ตัวถอดรหัสภาพวิดีโอ 3D)",
            "title_en": "1. Video VAE (3D Video Encoder/Decoder)",
            "desc_th": "จำเป็นต้องมี 100% สำหรับถอดรหัสภาพวิดีโอและอ่านภาพ/คลิปอ้างอิง",
            "desc_en": "Strictly required to encode references and decode H3 video frames.",
            "gated": False,
            "files": [
                {
                    "rel_path": "vae/minimax_h3_video_vae_int8_convrot.safetensors",
                    "url": _hf_url("Comfy-Org/MiniMax-H3", "vae/minimax_h3_video_vae_int8_convrot.safetensors"),
                    "approx_bytes": 2_550_000_000,
                    "alt_names": ("minimax_h3_video_vae_fp16.safetensors",),
                }
            ],
        },
        {
            "id": "req_audio_vae",
            "category": "required",
            "group": "required",
            "short_th": "2. Audio VAE (เสียงพูด & ซาวด์)",
            "short_en": "2. Audio VAE (Speech & SFX)",
            "title_th": "2. BigVGAN Audio VAE (ตัวสร้างเสียงพูด & ซาวด์เอฟเฟกต์)",
            "title_en": "2. BigVGAN Audio VAE (Speech & Sound Synthesis)",
            "desc_th": "จำเป็นต้องมี 100% สำหรับสร้างเสียงพูดลิปซิงค์และเสียงบรรยากาศพร้อมวิดีโอ",
            "desc_en": "Strictly required for synchronized dialogue, lip-sync, and sound effects.",
            "gated": False,
            "files": [
                {
                    "rel_path": "vae/minimax_h3_audio_vae_fp32.safetensors",
                    "url": _hf_url("Comfy-Org/MiniMax-H3", "vae/minimax_h3_audio_vae_fp32.safetensors"),
                    "approx_bytes": 495_000_000,
                    "alt_names": (),
                }
            ],
        },
        req_te_entry,
        {
            "id": "req_ref2va_dit",
            "category": "required",
            "group": "required",
            "short_th": f"4. MiniMax-H3 Ref2VA ({prof_label})",
            "short_en": f"4. MiniMax-H3 Ref2VA ({prof_label})",
            "title_th": f"4. โมเดลหลักสร้างวิดีโอ {ref2va_file[3]}",
            "title_en": f"4. Main Video Checkpoint — {ref2va_file[3]}",
            "desc_th": "โมเดลหลักสำหรับสร้างวิดีโอพร้อมเสียงพูด ทั้งโหมดอ้างอิงใบหน้า/เสียง (Ref2VA) และข้อความเป็นวิดีโอ",
            "desc_en": "Core video+audio diffusion model for character reference (Ref2VA), lip-sync speech, and scene generation.",
            "gated": False,
            "any_ckpt_keywords": ("ref2va", "singularity", "denomix", "omniref", "hybrid_fl2va_ref2va"),
            "files": [
                {
                    "rel_path": ref2va_file[0],
                    "url": ref2va_file[1],
                    "approx_bytes": ref2va_file[2],
                    "alt_names": (),
                }
            ],
        },
        {
            "id": "req_fast_loras",
            "category": "required",
            "group": "required",
            "short_th": "5. LoRA เร่งสปีด 4–6 สเต็ป",
            "short_en": "5. Fast 4–6 Step LoRAs",
            "title_th": "5. ชุด LoRA เร่งสปีด 4–6 สเต็ป (AnyFlow2 + Pika Flex)",
            "title_en": "5. Fast 4–6 Step Distiller LoRAs (AnyFlow2 + Pika Flex)",
            "desc_th": "ช่วยให้เรนเดอร์คลิปเสร็จไวใน 4–6 สเต็ป (แทน 32 สเต็ป) ตรงตาม Preset มาตรฐานของโปรแกรม",
            "desc_en": "Enables fast 4-step (AnyFlow2) and 6-step (Pika Flex) video generation used by built-in presets.",
            "gated": False,
            "files": [
                {
                    "rel_path": "loras/anyflow2_h3_ref2va_33b_4step_bf16.safetensors",
                    "url": _hf_url("sfumato-ai/AnyFlow2-H3-safetensors", "anyflow2_h3_ref2va_33b_4step_bf16.safetensors"),
                    "approx_bytes": 430_000_000,
                    "alt_names": (),
                },
                {
                    "rel_path": "loras/pika_h3_flex_ref2va_v1_bf16.safetensors",
                    "url": _hf_url("Comfy-Org/MiniMax-H3", "loras/pika_h3_flex_ref2va_v1_bf16.safetensors"),
                    "approx_bytes": 420_000_000,
                    "alt_names": ("pika_h3_flex_ref2va_comfy_bf16.safetensors",),
                },
            ],
        },
        {
            "id": "req_taeh3_preview",
            "category": "required",
            "group": "required",
            "short_th": "6. TAEH3 พรีวิวสด (9.9 MB)",
            "short_en": "6. TAEH3 Live Preview",
            "title_th": "6. TAEH3 Live Preview (ดูภาพพรีวิวสดขณะเรนเดอร์ · 9.9 MB)",
            "title_en": "6. TAEH3 Live Preview Decoder (9.9 MB)",
            "desc_th": "ไฟล์ขนาดจิ๋วสำหรับแสดงภาพพรีวิวสดบนหน้าจอระหว่างรอเรนเดอร์ (ฟีเจอร์ใหม่ Tela v0.5.22+)",
            "desc_en": "Compact 9.9 MB INT8 neural preview decoder for live step-by-step visual preview while rendering.",
            "gated": False,
            "files": [
                {
                    "rel_path": "vae_approx/taeh3_decoder_int8.safetensors",
                    "url": _hf_url("sfumato-ai/TAEH3", "taeh3_decoder_int8.safetensors"),
                    "approx_bytes": 9_950_000,
                }
            ],
        },
        # ==================== CATEGORY 2: OPTIONAL ====================
        {
            "id": "opt_plato_2b",
            "category": "optional",
            "group": "plato",
            "short_th": "🪶 Plato Key + Qwen 2B ★",
            "short_en": "🪶 Plato Key + Qwen 2B ★",
            "title_th": "🪶 ชุดสมองแปลภาษาเบาพิเศษ Plato Key + Qwen3-VL 2B (4.3 GB · แนะนำเริ่มต้น ★)",
            "title_en": "🪶 Ultra-Light Plato Key + Qwen3-VL 2B Encoder (4.3 GB · Recommended ★)",
            "desc_th": "ใช้แทน Qwen3-VL 32B ได้ทันที! ไฟล์เล็กลง 84% (เหลือ 4.3 GB) อ่าน Prompt ไวขึ้น ~4 เท่า และรันบนการ์ดจอ VRAM 3–8 GB ได้สบาย",
            "desc_en": "Replaces the 27 GB Qwen3-VL 32B encoder with a 4.26 GB 2B encoder + 42 MB calibrated Plato Key (4× faster cold encode, fits in 3 GB VRAM).",
            "gated": False,
            "files": plato_2b_files,
        },
        {
            "id": "opt_plato_8b",
            "category": "optional",
            "group": "plato",
            "short_th": "🪶 Plato Key + Qwen 8B",
            "short_en": "🪶 Plato Key + Qwen 8B",
            "title_th": "🪶 ชุดสมองแปลภาษาสมดุลคมชัด Plato Key + Qwen3-VL 8B (ใช้ไฟล์ 8B ร่วมกับ Ideogram 4.6 ได้!)",
            "title_en": "🪶 Balanced Plato Key + Qwen3-VL 8B Encoder (Shares 8B Encoder with Ideogram 4.6)",
            "desc_th": "สมดุลความแม่นยำสูงขึ้นในขนาดกะทัดรัด (หากโหลด Ideogram 4.6 ไว้แล้ว จะโหลดไฟล์ Plato Key เพิ่มเพียง 84 MB เท่านั้น!)",
            "desc_en": "Higher semantic precision than 2B; if Ideogram 4.6's 8B encoder is already installed, only downloads the 84 MB Plato Key.",
            "gated": False,
            "files": plato_8b_files,
        },
        {
            "id": "opt_controlnet_union2",
            "category": "optional",
            "group": "video",
            "short_th": "🕹️ ControlNet คุมท่าทาง v2",
            "short_en": "🕹️ ControlNet-Union v2",
            "title_th": "🕹️ โมเดลควบคุมท่าทาง โครงร่าง & ความลึก (MiniMax-H3 Fun ControlNet-Union v2 INT8)",
            "title_en": "🕹️ Pose, Depth & Canny Structure Control (MiniMax-H3 Fun ControlNet-Union v2 INT8)",
            "desc_th": "บังคับท่าทางตัวละครและมุมกล้องตามคลิป/ภาพไกด์ (Pose / Depth / Canny) ได้แม่นยำ 100% (ใช้คู่กับโมเดลหลัก H3 แบบ INT8)",
            "desc_en": "Unified Pose, Depth, and Canny ControlNet v2 for MiniMax-H3 (pairs with INT8/BF16 pruned H3 video checkpoints).",
            "gated": False,
            "files": [
                {
                    "rel_path": "model_patches/minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors",
                    "url": _hf_url("Comfy-Org/MiniMax-H3", "model_patches/minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors"),
                    "approx_bytes": 4_531_220_608,
                    "alt_names": (
                        "minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors",
                        "minimax_h3_fun_controlnet_union_pruned_int8_convrot.safetensors",
                        "minimax_h3_fun_controlnet_union_pruned_bf16.safetensors",
                    ),
                }
            ],
        },
        {
            "id": "opt_fl2va_bundle",
            "category": "optional",
            "group": "video",
            "short_th": f"🎞️ FL2VA / T2V ({prof_label})",
            "short_en": f"🎞️ FL2VA / T2V ({prof_label})",
            "title_th": f"🎞️ ชุดโหมดคีย์เฟรมต้น-จบ & ต่อความยาวคลิป (FL2VA / T2V · {prof_label})",
            "title_en": f"🎞️ First/Last Keyframe & Video Extend Pack (FL2VA / T2V · {prof_label})",
            "desc_th": "สำหรับแท็บ FL2VA,T2V (กำหนดภาพเฟรมแรก-เฟรมจบ, ทำคลิปลูปเนียน และฟีเจอร์ใหม่ --extend ต่อความยาวคลิป)",
            "desc_en": "For FL2VA/T2V tab: first/last frame transitions, seamless loops, and seamless --extend video continuation.",
            "gated": False,
            "files": [
                {
                    "rel_path": fl2va_file[0],
                    "url": fl2va_file[1],
                    "approx_bytes": fl2va_file[2],
                    "alt_names": fl2va_alt_names_by_prof.get(prof, ()),
                },
                {
                    "rel_path": "loras/anyflow2_h3_t2va_33b_4step_bf16.safetensors",
                    "url": _hf_url("sfumato-ai/AnyFlow2-H3-safetensors", "anyflow2_h3_t2va_33b_4step_bf16.safetensors"),
                    "approx_bytes": 430_000_000,
                    "alt_names": (),
                },
                {
                    "rel_path": "loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors",
                    "url": _hf_url("Comfy-Org/MiniMax-H3", "loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"),
                    "approx_bytes": 420_000_000,
                    "alt_names": ("minimax_h3_fl2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors",),
                },
            ],
        },
        {
            "id": "opt_relayvsr_x2",
            "category": "optional",
            "group": "upscale",
            "short_th": "⚡ RelayVSR ×2 ขยายชัดไว",
            "short_en": "⚡ RelayVSR ×2 Upscaler",
            "title_th": "⚡ ตัวอัพสเกลวิดีโอ/ภาพ C++ ความเร็วสูง (RelayVSR ×2 · ขยายชัด 2 เท่าใน ~4 วิ)",
            "title_en": "⚡ Ultra-Fast C++ Video/Image Upscaler (RelayVSR ×2 · ~4s)",
            "desc_th": "แนะนำอย่างยิ่ง! ขยายวิดีโอและภาพนิ่งชัดขึ้น 2 เท่าด้วย C++ ในตัว (กิน VRAM ต่ำสุดแค่ 3 GB และคงเสียงพูดเดิม 100%)",
            "desc_en": "Highly recommended! Upscales rendered videos & images ×2 in ~3–5s inside 3 GB VRAM while keeping original audio.",
            "gated": False,
            "files": [
                {
                    "rel_path": "diffusion_models/relayvsr_x2_lightx2v_int8_convrot.safetensors",
                    "url": _hf_url("Comfy-Org/RelayVSR", "diffusion_models/relayvsr_x2_lightx2v_int8_convrot.safetensors"),
                    "approx_bytes": 5_163_000_000,
                    "alt_names": (),
                },
                {
                    "rel_path": "vae/relayvsr_flash_vae_x2_fp32.safetensors",
                    "url": _hf_url("Comfy-Org/RelayVSR", "vae/relayvsr_flash_vae_x2_fp32.safetensors"),
                    "approx_bytes": 245_000_000,
                    "alt_names": (),
                },
            ],
        },
        {
            "id": "opt_taomate_2k",
            "category": "optional",
            "group": "upscale",
            "short_th": "🎬 TaoMate อัพสเกล 2K",
            "short_en": "🎬 TaoMate 2K Upscaler",
            "title_th": "🎬 ตัวอัพสเกลวิดีโอ 2K แท้ (TaoMate-RefVSR 2K · ใหม่ล่าสุด v0.5.24)",
            "title_en": "🎬 Native 2K Video Upscaler (TaoMate-RefVSR 2K · New in v0.5.24)",
            "desc_th": "ขยายวิดีโอ H3 ขึ้นระดับ 2K พร้อมเติมรายละเอียดผิวและใบหน้าด้วย Spatial-Residual Upsampler (กิน VRAM ≤12 GB)",
            "desc_en": "Reference-guided 2K H3 latent upsampler + Ref2VA adapter (fits in 12 GB VRAM, 1.83× faster than SeedVR2 7B).",
            "gated": False,
            "files": [
                {
                    "rel_path": "latent_upscale_models/taomate_refvsr_upsampler.safetensors",
                    "url": _hf_url("TaoLiveAIGC/TaoMate-RefVSR", "upsampler.safetensors"),
                    "approx_bytes": 1_850_000_000,
                    "alt_names": ("upsampler.safetensors",),
                },
                {
                    "rel_path": "loras/taomate_refvsr_adapter.safetensors",
                    "url": _hf_url("TaoLiveAIGC/TaoMate-RefVSR", "adapter.safetensors"),
                    "approx_bytes": 1_350_000_000,
                    "alt_names": (),
                },
            ],
        },
        {
            "id": "opt_h3_image_bundle",
            "category": "optional",
            "group": "image",
            "short_th": f"🖼️ H3-Image 16MP ({prof_label})",
            "short_en": f"🖼️ H3-Image 16MP ({prof_label})",
            "title_th": f"🖼️ ชุดเจนภาพนิ่งความละเอียดสูง 16.8 MP (MiniMax H3-Image · {prof_label})",
            "title_en": f"🖼️ 16.8 MP High-Res Still Image Pack (MiniMax H3-Image · {prof_label})",
            "desc_th": "สำหรับสร้างภาพนิ่งตัวละครคมชัดระดับโปสเตอร์ 16.8 ล้านพิกเซล พร้อม Ostris Image VAE ลดอาการภาพเป็นวุ้น",
            "desc_en": "Native 16.82 MP still image checkpoint paired with Ostris FP16 2D Image VAE.",
            "gated": False,
            "files": [
                {
                    "rel_path": img_file[0],
                    "url": img_file[1],
                    "approx_bytes": img_file[2],
                    "alt_names": img_alt_names_by_prof.get(prof, ()),
                },
                {
                    "rel_path": "vae/ostris_h3_image_vae_fp16.safetensors",
                    "url": _hf_url("ostris/ostris_h3_image_vae", "ostris_h3_image_vae_fp16.safetensors"),
                    "approx_bytes": 1_110_000_000,
                    "alt_names": ("minimax_h3_image_vae_fp16.safetensors",),
                },
            ],
        },
        {
            "id": "opt_ideogram_46",
            "category": "optional",
            "group": "image",
            "short_th": "🎨 Ideogram 4.6 ภาพ & ป้ายคำ",
            "short_en": "🎨 Ideogram 4.6 Suite",
            "title_th": "🎨 ชุดโมเดลภาพนิ่ง & ตัวอักษรคมกริบ Ideogram 4.6 dev (ใหม่! ครบชุด 3 ไฟล์)",
            "title_en": "🎨 Ideogram 4.6 dev Image & Typography Suite (New! Complete 3-File Stack)",
            "desc_th": "เจนภาพนิ่งและป้ายข้อความภาษาอังกฤษแม่นยำสูงใน ~4 วิ + แก้ชุด/วัตถุโดยล็อกฉากหลังเป๊ะ (--snapback) *ต้องกดยอมรับสิทธิ์บนเว็บ HF และใส่ HF Token",
            "desc_en": "Fast 1K/2K image generation, crisp typography, and pixel-locked --snapback editing (requires free HF license accept + HF Token).",
            "gated": True,
            "license_url": "https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy",
            "files": [
                {
                    "rel_path": "diffusion_models/ideogram_4.6_int8_convrot.safetensors",
                    "url": _hf_url("ideogram-ai/Ideogram-4.6-dev-Comfy", "diffusion_models/ideogram_4.6_int8_convrot.safetensors"),
                    "approx_bytes": 9_020_000_000,
                    "alt_names": ("ideogram4_int8_convrot.safetensors", "ideogram_4.6_bf16.safetensors"),
                },
                {
                    "rel_path": "text_encoders/qwen3vl_8b_int8_convrot.safetensors",
                    "url": _hf_url("ideogram-ai/Ideogram-4.6-dev-Comfy", "text_encoders/qwen3vl_8b_int8_convrot.safetensors"),
                    "approx_bytes": 8_810_000_000,
                    "alt_names": ("qwen3vl_8b_fp8_scaled.safetensors", "qwen3vl_8b_bf16.safetensors"),
                },
                {
                    "rel_path": "vae/flux2-vae.safetensors",
                    "url": _hf_url("ideogram-ai/Ideogram-4.6-dev-Comfy", "vae/flux2-vae.safetensors"),
                    "approx_bytes": 335_000_000,
                    "alt_names": (),
                },
            ],
        },
        {
            "id": "opt_seedvr2_3b",
            "category": "optional",
            "group": "upscale",
            "short_th": "✨ SeedVR2 3B อัพสเกลผิวเนียน",
            "short_en": "✨ SeedVR2 3B Upscaler",
            "title_th": "✨ ตัวอัพสเกลรายละเอียดผิวหนัง & วิดีโอ 3D (SeedVR2 3B INT8 + EMA VAE)",
            "title_en": "✨ High-Texture 2D/3D Upscaler (SeedVR2 3B INT8 + EMA VAE)",
            "desc_th": "เกลี่ยรูขุมขนและรายละเอียดผิวธรรมชาติคมชัดทั้งภาพนิ่งและวิดีโอ ×2 พร้อมคงเสียงพูดเดิม (กิน VRAM ต่ำ รันได้ตั้งแต่การ์ด 6–8 GB)",
            "desc_en": "1-step 3D NaDiT + causal EMA VAE upscaler for natural skin pores and crisp ×2 stills/videos.",
            "gated": False,
            "files": [
                {
                    "rel_path": "upscale_models/seedvr2_3b_int8_convrot.safetensors",
                    "url": _hf_url("Comfy-Org/SeedVR2", "diffusion_models/seedvr2_3b_int8_convrot.safetensors"),
                    "approx_bytes": 3_458_259_704,
                    "alt_names": ("seedvr2_3b_fp16.safetensors", "seedvr2_ema_3b_fp16.safetensors"),
                },
                {
                    "rel_path": "vae/seedvr2_ema_vae_fp16.safetensors",
                    "url": _hf_url("Comfy-Org/SeedVR2", "vae/seedvr2_ema_vae_fp16.safetensors"),
                    "approx_bytes": 501_324_814,
                    "alt_names": ("ema_vae_fp16.safetensors",),
                },
            ],
        },
        {
            "id": "opt_seedvr2_7b",
            "category": "optional",
            "group": "upscale",
            "short_th": "💎 SeedVR2 7B Sharp ชัดสุด",
            "short_en": "💎 SeedVR2 7B Sharp",
            "title_th": "💎 ตัวอัพสเกลผิวคมกริบระดับเรือธง (SeedVR2 7B Sharp INT8 + EMA VAE)",
            "title_en": "💎 Flagship High-Fidelity Upscaler (SeedVR2 7B Sharp INT8 + EMA VAE)",
            "desc_th": "รุ่นใหญ่ 7B Sharp สำหรับงาน Hero Shot ที่ต้องการผิวและเส้นผมคมกริบสูงสุดทั้งภาพนิ่งและวิดีโอ ×2",
            "desc_en": "Flagship 7B Sharp INT8-ConvRot 2D/3D upscaler for maximum skin/hair fidelity on hero stills and clips.",
            "gated": False,
            "files": [
                {
                    "rel_path": "upscale_models/seedvr2_7b_sharp_int8_convrot.safetensors",
                    "url": _hf_url("Comfy-Org/SeedVR2", "diffusion_models/seedvr2_7b_sharp_int8_convrot.safetensors"),
                    "approx_bytes": 8_334_897_976,
                    "alt_names": (
                        "seedvr2_7b_sharp_fp16.safetensors",
                        "seedvr2_ema_7b_sharp_fp16.safetensors",
                        "seedvr2_7b_int8_convrot.safetensors",
                    ),
                },
                {
                    "rel_path": "vae/seedvr2_ema_vae_fp16.safetensors",
                    "url": _hf_url("Comfy-Org/SeedVR2", "vae/seedvr2_ema_vae_fp16.safetensors"),
                    "approx_bytes": 501_324_814,
                    "alt_names": ("ema_vae_fp16.safetensors",),
                },
            ],
        },
        {
            "id": "opt_relayvsr_x4",
            "category": "optional",
            "group": "upscale",
            "short_th": "🚀 RelayVSR ×4 ขยาย 4K",
            "short_en": "🚀 RelayVSR ×4 (4K)",
            "title_th": "🚀 ตัวอัพสเกลขยาย 4 เท่า (RelayVSR ×4 · สำหรับงาน 4K)",
            "title_en": "🚀 4× Video/Image Upscaler (RelayVSR ×4 · 4K Output)",
            "desc_th": "ขยายวิดีโอหรือภาพนิ่งให้ใหญ่ขึ้น 4 เท่าด้วยเอ็นจิน C++ ความเร็วสูง",
            "desc_en": "4× native C++ video and image super-resolution checkpoint + Flash VAE.",
            "gated": False,
            "files": [
                {
                    "rel_path": "diffusion_models/relayvsr_x4_int8_convrot.safetensors",
                    "url": _hf_url("Comfy-Org/RelayVSR", "diffusion_models/relayvsr_x4_int8_convrot.safetensors"),
                    "approx_bytes": 5_163_000_000,
                    "alt_names": (),
                },
                {
                    "rel_path": "vae/relayvsr_flash_vae_x4_fp32.safetensors",
                    "url": _hf_url("Comfy-Org/RelayVSR", "vae/relayvsr_flash_vae_x4_fp32.safetensors"),
                    "approx_bytes": 245_000_000,
                    "alt_names": (),
                },
            ],
        },
        {
            "id": "opt_viggle_remake",
            "category": "optional",
            "group": "video",
            "short_th": f"🎭 Viggle สลับตัวละคร ({prof_label})",
            "short_en": f"🎭 Viggle Swap ({prof_label})",
            "title_th": f"🎭 โมเดลสลับตัวละครตามคลิปต้นแบบ (Viggle Remake Swap · {prof_label})",
            "title_en": f"🎭 Character Swap Model (Viggle Remake Swap · {prof_label})",
            "desc_th": "สำหรับฟีเจอร์ Viggle Remake สลับคนในคลิปไกด์เป็นตัวละครจากภาพเรฟใน 6 สเต็ป",
            "desc_en": "Dedicated 6-step Viggle Remake character-sheet video swap checkpoint.",
            "gated": False,
            "files": [
                {
                    "rel_path": viggle_file[0],
                    "url": viggle_file[1],
                    "approx_bytes": viggle_file[2],
                    "alt_names": viggle_swap_alt_by_prof.get(prof, ()),
                }
            ],
        },
        {
            "id": "opt_viggle_edit",
            "category": "optional",
            "group": "video",
            "short_th": f"✂️ Viggle Edit ({prof_label})",
            "short_en": f"✂️ Viggle Edit ({prof_label})",
            "title_th": f"✂️ โมเดลสั่งลบ/แก้ไขวัตถุในคลิปวิดีโอ (Viggle Remake Edit · {prof_label})",
            "title_en": f"✂️ Video Object Removal & Editing Model (Viggle Remake Edit · {prof_label})",
            "desc_th": "สำหรับสั่งลบวัตถุ เปลี่ยนฉาก หรือแก้ไขรายละเอียดในคลิปวิดีโอพร้อมปักหมุดเฟรม (--pins) ใน 6 สเต็ป",
            "desc_en": "Dedicated 6-step Viggle Remake Edit checkpoint for removing objects or editing video clips with pinned keyframes.",
            "gated": False,
            "files": [
                {
                    "rel_path": viggle_edit_file[0],
                    "url": viggle_edit_file[1],
                    "approx_bytes": viggle_edit_file[2],
                    "alt_names": viggle_edit_alt_by_prof.get(prof, ()),
                }
            ],
        },
        {
            "id": "opt_pih3_dwd",
            "category": "optional",
            "group": "video",
            "short_th": "⚡ พรีวิวด่วน 2–4 สเต็ป",
            "short_en": "⚡ Fast 2–4 Step DWD",
            "title_th": "⚡ พรีวิวด่วน 2–4 สเต็ป (Stanford pi-H3 1.5 DWD Adapters)",
            "title_en": "⚡ Ultra-Fast 2–4 Step Preview (Stanford pi-H3 1.5 DWD Adapters)",
            "desc_th": "ข้ามการถอดรหัส Video VAE เพื่อเช็กจังหวะท่าทางและเสียงพูดคร่าวๆ ใน ~15 วินาที (ใช้คู่กับโมเดล FL2VA INT8)",
            "desc_en": "Decoder-free 2-step & 4-step preview adapters for rapid blocking checks (pairs with FL2VA INT8).",
            "gated": False,
            "files": [
                {
                    "rel_path": "loras/pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors",
                    "url": _hf_url("Lakonik/pi-H3", "pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors"),
                    "approx_bytes": 960_000_000,
                    "alt_names": ("pi_h3_2step_dwd_adapter_int8_convrot.safetensors",),
                },
                {
                    "rel_path": "loras/pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors",
                    "url": _hf_url("Lakonik/pi-H3", "pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors"),
                    "approx_bytes": 960_000_000,
                    "alt_names": ("pi_h3_4step_dwd_adapter_int8_convrot.safetensors",),
                },
            ],
        },
        {
            "id": "opt_video_vae_fp16",
            "category": "optional",
            "group": "video",
            "short_th": "💎 Video VAE FP16 สีเนียน",
            "short_en": "💎 Video VAE FP16",
            "title_th": "💎 Video VAE FP16 สีเนียนพิเศษ (สำหรับ --quant vae-video-dec=fp16 · ใหม่ v0.5.22)",
            "title_en": "💎 Native FP16 Video VAE (for --quant vae-video-dec=fp16 · New in v0.5.22)",
            "desc_th": "ทางเลือกเสริมสำหรับผู้ที่ต้องการถอดรหัสสีวิดีโอแบบ FP16 เต็มความแม่นยำ",
            "desc_en": "Optional 5.2 GB native FP16 Video VAE decoder for maximum color gradient precision.",
            "gated": False,
            "files": [
                {
                    "rel_path": "vae/minimax_h3_video_vae_fp16.safetensors",
                    "url": _hf_url("Comfy-Org/MiniMax-H3", "vae/minimax_h3_video_vae_fp16.safetensors"),
                    "approx_bytes": 5_210_000_000,
                    "alt_names": (),
                }
            ],
        },
    ]

    def _find_any_valid_h3_te() -> list[str]:
        # Checks if any full Qwen3-VL 32B OR any calibrated (2B/4B/8B + Plato Key) pair is already installed
        for c32 in (
            "text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors",
            "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
            "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
            "text_encoders/qwen3vl_32b_minimax_h3_bf16.safetensors",
        ):
            p32 = _find_existing_file(c32, roots)
            if p32 is not None:
                src_t = "Tela" if str(p32.resolve()).lower().startswith(str(tela_models_dir.resolve()).lower()) else "ComfyUI"
                return [f"{p32.name} ({src_t})"]
        for te_rel, te_alts, pk_rel in (
            ("text_encoders/qwen3vl_2b_bf16.safetensors", ("qwen3vl_2b_instruct_bf16.safetensors", "qwen3vl_2b_int8_convrot.safetensors"), "plato_keys/qwen3vl_2b_to_h3_32b_ridge.safetensors"),
            ("text_encoders/qwen3vl_8b_int8_convrot.safetensors", ("qwen3vl_8b_w4a8.safetensors", "qwen3vl_8b_bf16.safetensors", "qwen3vl_8b_nvfp4.safetensors"), "plato_keys/qwen3vl_8b_to_h3_32b_ridge.safetensors"),
            ("text_encoders/qwen3vl_4b_bf16.safetensors", ("qwen3vl_4b_int8_convrot.safetensors", "qwen3vl_4b_w4a8.safetensors"), "plato_keys/qwen3vl_4b_to_h3_32b_ridge.safetensors"),
        ):
            pte = _find_existing_file(te_rel, roots, te_alts)
            ppk = _find_existing_file(pk_rel, roots)
            if pte is not None and ppk is not None:
                src_t = "Tela" if str(pte.resolve()).lower().startswith(str(tela_models_dir.resolve()).lower()) else "ComfyUI"
                return [f"{pte.name} + {ppk.name} ({src_t})"]
        return []

    any_valid_h3_te_locs = _find_any_valid_h3_te()
    any_valid_ref2va_ckpt = _find_any_matching_checkpoint(
        roots,
        ("ref2va", "singularity", "denomix", "omniref", "hybrid_fl2va_ref2va"),
        exclude=("relayvsr", "seedvr", "ideogram"),
    )

    catalog_out = []
    req_ready_count = 0
    req_total_count = 0
    req_missing_bytes = 0
    shared_req_ready_map: dict[str, bool] = {}

    for item in raw_items:
        files_out = []
        all_installed = True
        item_total_bytes = 0
        item_missing_bytes = 0
        found_locations: list[str] = []

        any_kw = item.get("any_ckpt_keywords")
        fallback_ckpt = (
            _find_any_matching_checkpoint(
                roots,
                any_kw,
                exclude=("relayvsr", "seedvr", "ideogram"),
                prof_filter=prof,
            )
            if any_kw
            else None
        )

        for f_entry in item["files"]:
            approx_b = int(f_entry["approx_bytes"])
            item_total_bytes += approx_b
            found_p = _find_existing_file(f_entry["rel_path"], roots, f_entry.get("alt_names", ()))
            if not found_p and fallback_ckpt is not None:
                found_p = fallback_ckpt
            is_inst = found_p is not None
            if is_inst:
                src_tag = "Tela" if str(found_p.resolve()).lower().startswith(str(tela_models_dir.resolve()).lower()) else "ComfyUI"
                found_locations.append(f"{found_p.name} ({src_tag})")
            else:
                all_installed = False
                item_missing_bytes += approx_b
            files_out.append(
                {
                    "rel_path": f_entry["rel_path"],
                    "filename": Path(f_entry["rel_path"]).name,
                    "url": f_entry["url"],
                    "approx_bytes": approx_b,
                    "size_gb": round(approx_b / 1e9, 2),
                    "installed": is_inst,
                    "found_path": str(found_p) if found_p else "",
                }
            )

        if item["category"] == "required":
            shared_req_ready_map[item["id"]] = all_installed
            req_total_count += 1
            if all_installed:
                req_ready_count += 1
            else:
                req_missing_bytes += item_missing_bytes

        catalog_out.append(
            {
                "id": item["id"],
                "category": item["category"],
                "group": item.get("group", item["category"]),
                "short_th": item.get("short_th", item["title_th"]),
                "short_en": item.get("short_en", item["title_en"]),
                "title_th": item["title_th"],
                "title_en": item["title_en"],
                "desc_th": item["desc_th"],
                "desc_en": item["desc_en"],
                "gated": bool(item.get("gated", False)),
                "license_url": item.get("license_url", ""),
                "installed": all_installed,
                "found_summary": ", ".join(found_locations),
                "total_bytes": item_total_bytes,
                "total_gb": round(item_total_bytes / 1e9, 2),
                "missing_bytes": item_missing_bytes,
                "missing_gb": round(item_missing_bytes / 1e9, 2),
                "files": files_out,
            }
        )

    any_workable_ready = (
        bool(shared_req_ready_map.get("req_video_vae"))
        and bool(shared_req_ready_map.get("req_audio_vae"))
        and bool(shared_req_ready_map.get("req_fast_loras"))
        and bool(shared_req_ready_map.get("req_taeh3_preview"))
        and bool(any_valid_h3_te_locs)
        and (any_valid_ref2va_ckpt is not None)
    )

    return {
        "profile": prof,
        "recommended_profile": detect_recommended_profile(gpu_cc=gpu_cc),
        "target_dir": str(tela_models_dir),
        "comfy_dir": str(comfy_models_dir) if (use_comfy and comfy_models_dir) else "",
        "use_comfy": use_comfy,
        "required_ready": req_ready_count == req_total_count,
        "any_workable_ready": any_workable_ready,
        "required_ready_count": req_ready_count,
        "required_total_count": req_total_count,
        "required_missing_gb": round(req_missing_bytes / 1e9, 2),
        "items": catalog_out,
    }


class ModelDownloadManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.cancel_requested = False
        self.phase = "idle"  # idle | downloading | done | error | stopped
        self.current_item_id = ""
        self.current_title_th = ""
        self.current_title_en = ""
        self.current_file = ""
        self.file_index = 0
        self.total_files = 0
        self.item_file_index = 0
        self.item_total_files = 0
        self.file_downloaded_bytes = 0
        self.file_total_bytes = 0
        self.item_downloaded_bytes = 0
        self.item_total_bytes = 0
        self.overall_downloaded_bytes = 0
        self.overall_total_bytes = 0
        self.speed_bps = 0.0
        self.eta_seconds: float | None = None
        self.eta_clock_time = ""
        self.item_eta_seconds: float | None = None
        self.item_eta_clock_time = ""
        self.completed_files: list[str] = []
        self.completed_item_ids: list[str] = []
        self._queue: list[dict] = []
        self._queued_rel_paths: set[str] = set()
        self._item_prior_done: dict[str, int] = {}
        self.message = ""
        self.error = ""
        self._active_resp = None

    def snapshot(self) -> dict:
        with self.lock:
            f_pct = (
                min(100.0, round(self.file_downloaded_bytes * 100.0 / self.file_total_bytes, 1))
                if self.file_total_bytes > 0
                else 0.0
            )
            i_pct = (
                min(100.0, round(self.item_downloaded_bytes * 100.0 / self.item_total_bytes, 1))
                if self.item_total_bytes > 0
                else f_pct
            )
            o_pct = (
                min(100.0, round(self.overall_downloaded_bytes * 100.0 / self.overall_total_bytes, 1))
                if self.overall_total_bytes > 0
                else (100.0 if self.phase == "done" else 0.0)
            )
            waiting_ids: list[str] = []
            for q in self._queue:
                qid = q["item_id"]
                if qid != self.current_item_id and qid not in waiting_ids:
                    waiting_ids.append(qid)
            return {
                "running": self.running,
                "phase": self.phase,
                "current_item_id": self.current_item_id,
                "queued_item_ids": waiting_ids,
                "completed_item_ids": list(self.completed_item_ids),
                "current_title_th": self.current_title_th,
                "current_title_en": self.current_title_en,
                "current_file": self.current_file,
                "file_index": self.file_index,
                "total_files": self.total_files,
                "item_file_index": self.item_file_index,
                "item_total_files": self.item_total_files,
                "file_downloaded_bytes": self.file_downloaded_bytes,
                "file_total_bytes": self.file_total_bytes,
                "file_downloaded_gb": round(self.file_downloaded_bytes / 1e9, 2),
                "file_total_gb": round(self.file_total_bytes / 1e9, 2),
                "file_percent": f_pct,
                "item_downloaded_bytes": self.item_downloaded_bytes,
                "item_total_bytes": self.item_total_bytes,
                "item_downloaded_gb": round(self.item_downloaded_bytes / 1e9, 2),
                "item_total_gb": round(self.item_total_bytes / 1e9, 2),
                "item_percent": i_pct,
                "item_eta_seconds": round(self.item_eta_seconds) if self.item_eta_seconds is not None else None,
                "item_eta_clock_time": self.item_eta_clock_time,
                "overall_downloaded_bytes": self.overall_downloaded_bytes,
                "overall_total_bytes": self.overall_total_bytes,
                "overall_downloaded_gb": round(self.overall_downloaded_bytes / 1e9, 2),
                "overall_total_gb": round(self.overall_total_bytes / 1e9, 2),
                "overall_percent": o_pct,
                "speed_mb_s": round(self.speed_bps / (1024 * 1024), 1) if self.speed_bps > 0 else 0.0,
                "eta_seconds": round(self.eta_seconds) if self.eta_seconds is not None else None,
                "eta_clock_time": self.eta_clock_time,
                "completed_files": list(self.completed_files),
                "message": self.message,
                "error": self.error,
            }

    def stop(self) -> dict:
        with self.lock:
            if not self.running:
                return {"ok": True, "stopped": False}
            self.cancel_requested = True
            self._queue.clear()
            self._queued_rel_paths.clear()
            self.message = "กำลังหยุดดาวน์โหลด (เก็บไฟล์ .part ไว้โหลดต่อครั้งหน้าได้ทันที)..."
            resp = self._active_resp
        if resp is not None:
            try:
                resp.close()
            except Exception:
                pass
        return {"ok": True, "stopped": True}

    def start_download(
        self,
        item_ids: list[str],
        tela_models_dir: Path,
        comfy_models_dir: Path | None,
        use_comfy: bool,
        profile: str,
        gpu_cc: int = 0,
        hf_token: str = "",
        force_redownload: bool = False,
        on_complete_cb=None,
    ) -> dict:
        cat = build_model_catalog(
            tela_models_dir=tela_models_dir,
            comfy_models_dir=comfy_models_dir,
            use_comfy=use_comfy,
            profile=profile,
            gpu_cc=gpu_cc,
        )
        wanted = set(item_ids or [])
        new_jobs: list[dict] = []
        seen_local: set[str] = set()

        for it in cat["items"]:
            if it["id"] not in wanted:
                continue
            uninstalled_files = [f_obj for f_obj in it["files"] if (not f_obj["installed"] or force_redownload)]
            tot_it_files = len(uninstalled_files)
            for f_idx, f_obj in enumerate(uninstalled_files, 1):
                rel = f_obj["rel_path"]
                if rel in seen_local:
                    continue
                seen_local.add(rel)
                new_jobs.append(
                    {
                        "item_id": it["id"],
                        "title_th": it["title_th"],
                        "title_en": it["title_en"],
                        "gated": it["gated"],
                        "license_url": it.get("license_url", ""),
                        "rel_path": rel,
                        "filename": f_obj["filename"],
                        "url": f_obj["url"],
                        "approx_bytes": int(f_obj["approx_bytes"]),
                        "item_file_index": f_idx,
                        "item_total_files": tot_it_files,
                    }
                )

        with self.lock:
            if self.running:
                added = 0
                added_bytes = 0
                for job in new_jobs:
                    if job["rel_path"] not in self._queued_rel_paths:
                        self._queued_rel_paths.add(job["rel_path"])
                        self._queue.append(job)
                        added += 1
                        added_bytes += job["approx_bytes"]
                        if job["item_id"] == self.current_item_id:
                            self.item_total_bytes += job["approx_bytes"]
                if added > 0:
                    self.total_files += added
                    self.overall_total_bytes += added_bytes
                return {
                    "ok": True,
                    "already_complete": False,
                    "enqueued": True,
                    "queued_files": added,
                }

            if not new_jobs:
                self.phase = "done"
                self.running = False
                self.overall_downloaded_bytes = 1
                self.overall_total_bytes = 1
                self.eta_seconds = 0
                self.eta_clock_time = ""
                self.item_eta_seconds = 0
                self.item_eta_clock_time = ""
                self.error = ""
                self.message = "✓ โมเดลที่เลือกมีอยู่ในเครื่องครบทุกไฟล์แล้ว พร้อมใช้งานทันที!"
                return {"ok": True, "already_complete": True, "queued_files": 0}

            eff_token = (
                (hf_token or "").strip()
                or os.environ.get("HF_TOKEN", "").strip()
                or os.environ.get("HUGGING_FACE_HUB_TOKEN", "").strip()
            )
            total_approx = sum(q["approx_bytes"] for q in new_jobs)
            first_item_id = new_jobs[0]["item_id"]
            first_item_tot = sum(q["approx_bytes"] for q in new_jobs if q["item_id"] == first_item_id)

            self._queue = list(new_jobs)
            self._queued_rel_paths = {q["rel_path"] for q in new_jobs}
            self._item_prior_done = {}
            self.running = True
            self.cancel_requested = False
            self.phase = "downloading"
            self.current_item_id = first_item_id
            self.current_title_th = new_jobs[0]["title_th"]
            self.current_title_en = new_jobs[0]["title_en"]
            self.current_file = new_jobs[0]["filename"]
            self.file_index = 1
            self.total_files = len(new_jobs)
            self.item_file_index = new_jobs[0]["item_file_index"]
            self.item_total_files = new_jobs[0]["item_total_files"]
            self.file_downloaded_bytes = 0
            self.file_total_bytes = new_jobs[0]["approx_bytes"]
            self.item_downloaded_bytes = 0
            self.item_total_bytes = first_item_tot
            self.overall_downloaded_bytes = 0
            self.overall_total_bytes = total_approx
            self.speed_bps = 0.0
            self.eta_seconds = None
            self.eta_clock_time = ""
            self.item_eta_seconds = None
            self.item_eta_clock_time = ""
            self.completed_files = []
            self.completed_item_ids = []
            self.error = ""
            self.message = f"กำลังเชื่อมต่อ HuggingFace เพื่อดาวน์โหลด {new_jobs[0]['filename']}..."

        t = threading.Thread(
            target=self._worker,
            args=(tela_models_dir, eff_token, on_complete_cb),
            daemon=True,
        )
        t.start()
        return {"ok": True, "already_complete": False, "queued_files": len(new_jobs)}

    def _worker(self, target_root: Path, hf_token: str, on_complete_cb) -> None:
        prior_completed_bytes = 0
        ema_speed = 0.0
        idx = 0

        try:
            while True:
                with self.lock:
                    if self.cancel_requested:
                        self.running = False
                        self.phase = "stopped"
                        self._queue.clear()
                        self._queued_rel_paths.clear()
                        self.eta_seconds = None
                        self.eta_clock_time = ""
                        self.item_eta_seconds = None
                        self.item_eta_clock_time = ""
                        self.message = "⏸ หยุดดาวน์โหลดชั่วคราวแล้ว (กดดาวน์โหลดต่อจากจุดเดิมได้ทุกเมื่อ)"
                        return
                    if not self._queue:
                        break
                    job = self._queue.pop(0)
                    idx += 1
                    cur_id = job["item_id"]
                    item_prior = self._item_prior_done.get(cur_id, 0)
                    rem_same_item = sum(q["approx_bytes"] for q in self._queue if q["item_id"] == cur_id)
                    item_tot_est = item_prior + job["approx_bytes"] + rem_same_item

                dest_path = (target_root / job["rel_path"]).resolve()
                if not str(dest_path).lower().startswith(str(target_root.resolve()).lower()):
                    raise RuntimeError(f"Blocked unsafe destination path: {job['rel_path']}")
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                part_path = dest_path.with_name(dest_path.name + ".part")

                resume_from = part_path.stat().st_size if part_path.is_file() else 0
                headers = {"User-Agent": "TelaStudioPro-ModelDownloader/1.3"}
                if hf_token:
                    headers["Authorization"] = f"Bearer {hf_token}"
                if resume_from > 0:
                    headers["Range"] = f"bytes={resume_from}-"

                with self.lock:
                    self.current_item_id = cur_id
                    self.current_title_th = job["title_th"]
                    self.current_title_en = job["title_en"]
                    self.current_file = job["filename"]
                    self.file_index = idx
                    self.item_file_index = job.get("item_file_index", 1)
                    self.item_total_files = job.get("item_total_files", 1)
                    self.file_downloaded_bytes = resume_from
                    self.file_total_bytes = max(job["approx_bytes"], resume_from)
                    self.item_downloaded_bytes = item_prior + resume_from
                    self.item_total_bytes = max(item_tot_est, item_prior + resume_from)
                    self.message = f"กำลังเชื่อมต่อดาวน์โหลด ({idx}/{self.total_files}): {job['filename']}..."

                req = urllib.request.Request(job["url"], headers=headers)
                try:
                    resp = urllib.request.urlopen(req, timeout=45.0)
                except urllib.error.HTTPError as he:
                    if he.code == 416 and resume_from > 0:
                        if part_path.is_file():
                            part_path.replace(dest_path)
                        prior_completed_bytes += resume_from
                        with self.lock:
                            self.completed_files.append(job["filename"])
                            self._item_prior_done[cur_id] = self._item_prior_done.get(cur_id, 0) + resume_from
                            self.overall_downloaded_bytes = prior_completed_bytes
                            if not any(q["item_id"] == cur_id for q in self._queue) and cur_id not in self.completed_item_ids:
                                self.completed_item_ids.append(cur_id)
                        continue
                    if he.code in (401, 403):
                        lic = job.get("license_url") or "https://huggingface.co/settings/tokens"
                        raise RuntimeError(
                            f"โมเดล '{job['filename']}' ต้องกดยอมรับสิทธิ์บนเว็บ HuggingFace ({lic}) "
                            "และนำรหัส HuggingFace Access Token (hf_...) มาใส่ในช่อง HF Token ก่อนดาวน์โหลดครับ"
                        )
                    raise RuntimeError(f"ดาวน์โหลด {job['filename']} ไม่สำเร็จ (HTTP {he.code}: {he.reason})")

                with self.lock:
                    self._active_resp = resp

                try:
                    status_code = getattr(resp, "status", 200)
                    cl_hdr = resp.headers.get("Content-Length")
                    content_len = int(cl_hdr) if (cl_hdr and cl_hdr.isdigit()) else 0

                    if status_code == 206 and resume_from > 0:
                        write_mode = "ab"
                        file_total = (resume_from + content_len) if content_len > 0 else max(job["approx_bytes"], resume_from)
                        cur_file_dl = resume_from
                    else:
                        write_mode = "wb"
                        cur_file_dl = 0
                        file_total = content_len if content_len > 0 else job["approx_bytes"]

                    delta_est = file_total - job["approx_bytes"]
                    job["approx_bytes"] = file_total
                    with self.lock:
                        self.overall_total_bytes = max(1, self.overall_total_bytes + delta_est)
                        self.file_total_bytes = max(1, file_total)
                        self.file_downloaded_bytes = cur_file_dl
                        rem_same = sum(q["approx_bytes"] for q in self._queue if q["item_id"] == cur_id)
                        self.item_total_bytes = max(1, item_prior + file_total + rem_same)
                        self.item_downloaded_bytes = item_prior + cur_file_dl
                        self.overall_downloaded_bytes = prior_completed_bytes + cur_file_dl

                    last_tick = time.monotonic()
                    bytes_since_tick = 0

                    with part_path.open(write_mode) as out_f:
                        while True:
                            if self.cancel_requested:
                                break
                            chunk = resp.read(1024 * 1024)
                            if not chunk:
                                break
                            out_f.write(chunk)
                            c_len = len(chunk)
                            cur_file_dl += c_len
                            bytes_since_tick += c_len

                            now = time.monotonic()
                            dt = now - last_tick
                            if dt >= 0.35:
                                inst_speed = bytes_since_tick / dt
                                ema_speed = inst_speed if ema_speed <= 0 else (0.28 * inst_speed + 0.72 * ema_speed)
                                last_tick = now
                                bytes_since_tick = 0

                                with self.lock:
                                    self.file_downloaded_bytes = cur_file_dl
                                    if cur_file_dl > self.file_total_bytes:
                                        diff = cur_file_dl - self.file_total_bytes
                                        self.file_total_bytes = cur_file_dl
                                        self.overall_total_bytes += diff
                                        self.item_total_bytes += diff
                                    self.item_downloaded_bytes = item_prior + cur_file_dl
                                    self.overall_downloaded_bytes = prior_completed_bytes + cur_file_dl
                                    self.speed_bps = ema_speed
                                    rem_bytes = max(0, self.overall_total_bytes - self.overall_downloaded_bytes)
                                    item_rem_bytes = max(0, self.item_total_bytes - self.item_downloaded_bytes)
                                    if ema_speed > 1024:
                                        eta_s = rem_bytes / ema_speed
                                        self.eta_seconds = eta_s
                                        finish_dt = datetime.datetime.now() + datetime.timedelta(seconds=eta_s)
                                        self.eta_clock_time = finish_dt.strftime("%H:%M น.")

                                        i_eta_s = item_rem_bytes / ema_speed
                                        self.item_eta_seconds = i_eta_s
                                        i_finish_dt = datetime.datetime.now() + datetime.timedelta(seconds=i_eta_s)
                                        self.item_eta_clock_time = i_finish_dt.strftime("%H:%M น.")
                                    f_pct = min(100.0, cur_file_dl * 100.0 / max(1, self.file_total_bytes))
                                    self.message = (
                                        f"⬇ ({idx}/{self.total_files}) {job['filename']} — "
                                        f"{cur_file_dl / 1e9:.2f} / {self.file_total_bytes / 1e9:.2f} GB ({f_pct:.1f}%)"
                                    )
                finally:
                    with self.lock:
                        self._active_resp = None
                    try:
                        resp.close()
                    except Exception:
                        pass

                if self.cancel_requested:
                    with self.lock:
                        self.running = False
                        self.phase = "stopped"
                        self._queue.clear()
                        self._queued_rel_paths.clear()
                        self.eta_seconds = None
                        self.eta_clock_time = ""
                        self.item_eta_seconds = None
                        self.item_eta_clock_time = ""
                        self.message = "⏸ หยุดดาวน์โหลดชั่วคราวแล้ว (กดดาวน์โหลดต่อจากจุดเดิมได้ทุกเมื่อ)"
                    return

                if not part_path.is_file() or part_path.stat().st_size < 1024:
                    raise RuntimeError(f"ไฟล์ {job['filename']} ดาวน์โหลดไม่สมบูรณ์")

                part_path.replace(dest_path)
                final_sz = dest_path.stat().st_size
                prior_completed_bytes += final_sz
                with self.lock:
                    self.completed_files.append(job["filename"])
                    self._item_prior_done[cur_id] = self._item_prior_done.get(cur_id, 0) + final_sz
                    self.file_downloaded_bytes = final_sz
                    self.file_total_bytes = final_sz
                    self.item_downloaded_bytes = self._item_prior_done[cur_id]
                    self.overall_downloaded_bytes = prior_completed_bytes
                    if not any(q["item_id"] == cur_id for q in self._queue) and cur_id not in self.completed_item_ids:
                        self.completed_item_ids.append(cur_id)

            if callable(on_complete_cb):
                try:
                    on_complete_cb()
                except Exception:
                    pass

            with self.lock:
                self.running = False
                self.phase = "done"
                self._queued_rel_paths.clear()
                self.overall_downloaded_bytes = max(1, self.overall_total_bytes)
                self.eta_seconds = 0
                self.eta_clock_time = ""
                self.item_eta_seconds = 0
                self.item_eta_clock_time = ""
                self.message = f"✓ ดาวน์โหลดโมเดลครบทั้งหมด {len(self.completed_files)} ไฟล์ เรียบร้อยพร้อมใช้งานแล้ว!"
        except Exception as exc:
            with self.lock:
                self._queue.clear()
                self._queued_rel_paths.clear()
                if self.cancel_requested:
                    self.running = False
                    self.phase = "stopped"
                    self.eta_seconds = None
                    self.eta_clock_time = ""
                    self.item_eta_seconds = None
                    self.item_eta_clock_time = ""
                    self.message = "⏸ หยุดดาวน์โหลดชั่วคราวแล้ว (กดดาวน์โหลดต่อจากจุดเดิมได้ทุกเมื่อ)"
                    return
                self.running = False
                self.phase = "error"
                self.eta_seconds = None
                self.eta_clock_time = ""
                self.item_eta_seconds = None
                self.item_eta_clock_time = ""
                self.error = str(exc)
                self.message = f"✖ ดาวน์โหลดไม่สำเร็จ: {exc}"
