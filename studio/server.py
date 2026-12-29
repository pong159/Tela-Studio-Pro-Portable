import atexit
import base64
import ctypes
import datetime
import hashlib
import hmac
import json
import math
import mimetypes
import os
import re
import secrets
import shutil
import stat
import struct
import subprocess
import tarfile
import tempfile
import threading
import time
import traceback
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys

IS_FROZEN_BUILD = bool(getattr(sys, "frozen", False) or ("__compiled__" in globals()))
STUDIO_DIR_BOOT = (
    Path(sys.executable).resolve().parent
    if IS_FROZEN_BUILD
    else Path(__file__).resolve().parent
)
_BOOT_RUNTIME_DIR = STUDIO_DIR_BOOT / "_runtime"
_BOOT_RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
if sys.stdout is None or sys.stderr is None:
    _log_path = _BOOT_RUNTIME_DIR / "server.log"
    _log_mode = "w" if (_log_path.is_file() and _log_path.stat().st_size > 2 * 1024 * 1024) else "a"
    _headless_stream = _log_path.open(_log_mode, encoding="utf-8", buffering=1, errors="replace")
    if sys.stdout is None:
        sys.stdout = _headless_stream
    if sys.stderr is None:
        sys.stderr = _headless_stream

if str(STUDIO_DIR_BOOT) not in sys.path:
    sys.path.insert(0, str(STUDIO_DIR_BOOT))
import h3_compiler
import metadata_bridge
import model_downloader

try:
    import _embedded_ui_bundle as _EMBEDDED_UI
except ImportError:
    _EMBEDDED_UI = None

if _EMBEDDED_UI is not None and not _EMBEDDED_UI.verify_integrity():
    raise RuntimeError("Tela Studio Pro integrity check failed — UI bundle was altered or corrupted.")

IS_WINDOWS = os.name == "nt"
TELA_ROOT = STUDIO_DIR_BOOT.parent
TELA_BIN_DIR = TELA_ROOT / "bin"
TELA_LIB_DIR = TELA_ROOT / "lib"
if TELA_BIN_DIR.is_dir():
    os.environ["PATH"] = str(TELA_BIN_DIR) + os.pathsep + os.environ.get("PATH", "")
if not IS_WINDOWS:
    _ld_parts = [str(d) for d in (TELA_BIN_DIR, TELA_LIB_DIR) if d.is_dir()]
    if _ld_parts:
        _prev_ld = os.environ.get("LD_LIBRARY_PATH", "")
        os.environ["LD_LIBRARY_PATH"] = os.pathsep.join(_ld_parts + ([_prev_ld] if _prev_ld else []))


def _resolve_user_profile_dir() -> Path:
    if IS_WINDOWS:
        return Path(os.environ.get("APPDATA") or str(Path.home())) / "TelaStudioPro"
    xdg = (os.environ.get("XDG_CONFIG_HOME") or "").strip()
    base = Path(xdg) if xdg else (Path.home() / ".config")
    return base / "TelaStudioPro"


def _resolve_local_media_tool(tool_name: str) -> str:
    if IS_WINDOWS:
        win_bin = TELA_BIN_DIR / f"{tool_name}.exe"
        if win_bin.is_file():
            return str(win_bin)
    else:
        nix_bin = TELA_BIN_DIR / tool_name
        if nix_bin.is_file():
            return str(nix_bin)
    return shutil.which(tool_name) or tool_name


def _terminate_process_tree(p: subprocess.Popen | None) -> None:
    if not p or p.poll() is not None:
        return
    if IS_WINDOWS:
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(p.pid)],
                capture_output=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return
        except Exception:
            pass
    try:
        p.terminate()
        p.wait(timeout=1.5)
    except Exception:
        try:
            p.kill()
        except Exception:
            pass


def _discover_default_comfy_models() -> Path:
    env_cm = (os.environ.get("COMFYUI_MODELS") or "").strip().strip('"')
    if env_cm and Path(env_cm).is_dir():
        return Path(env_cm)

    py_root = Path(sys.executable).resolve().parent.parent
    candidates = [
        py_root / "ComfyUI" / "models",
        TELA_ROOT.parent / "ComfyUI_windows_portable" / "ComfyUI" / "models",
        TELA_ROOT.parent / "ComfyUI" / "models",
    ]
    if IS_WINDOWS:
        anchor = Path(TELA_ROOT.anchor) if TELA_ROOT.anchor else None
        if anchor:
            candidates += [
                anchor / "ComfyUI_windows_portable" / "ComfyUI" / "models",
                anchor / "ComfyUI" / "models",
            ]
        for drv in ("D:\\", "C:\\", "E:\\", "F:\\"):
            dp = Path(drv)
            candidates += [
                dp / "ComfyUI_windows_portable" / "ComfyUI" / "models",
                dp / "ComfyUI" / "models",
            ]
    else:
        candidates += [
            Path("/workspace/ComfyUI/models"),
            Path("/workspace/models"),
            Path("/root/ComfyUI/models"),
            Path("/opt/ComfyUI/models"),
        ]
    candidates.append(Path.home() / "ComfyUI" / "models")
    for c in candidates:
        try:
            if c.is_dir():
                return c
        except Exception:
            pass
    if env_cm:
        return Path(env_cm)
    return TELA_ROOT / "models"


def resolve_comfy_python_exe() -> str:
    """
    Finds ComfyUI's Python interpreter (with torch + comfy) for the optional 2-Stage Latent Upscaler workflow,
    even when server.py itself is running on the bundled lightweight python_embeded runtime.
    """
    candidates: list[Path] = []
    try:
        cm_root = COMFY_MODELS.resolve()
        if IS_WINDOWS:
            candidates.append(cm_root.parent.parent / "python_embeded" / "python.exe")
            candidates.append(cm_root.parent / ".venv" / "Scripts" / "python.exe")
            candidates.append(cm_root.parent.parent / ".venv" / "Scripts" / "python.exe")
        else:
            candidates.append(cm_root.parent / ".venv" / "bin" / "python")
            candidates.append(cm_root.parent / "venv" / "bin" / "python")
            candidates.append(cm_root.parent.parent / "venv" / "bin" / "python")
            candidates.append(Path("/workspace/venv/bin/python"))
    except Exception:
        pass
    if IS_WINDOWS:
        for drv in ("D:\\", "C:\\", "E:\\", "F:\\"):
            dp = Path(drv)
            candidates.append(dp / "ComfyUI_windows_portable" / "python_embeded" / "python.exe")
        candidates.append(TELA_ROOT.parent / "ComfyUI_windows_portable" / "python_embeded" / "python.exe")
    for c in candidates:
        try:
            if c.is_file():
                return str(c)
        except Exception:
            pass
    return ""


UI_VERSION = "1.4.1"
TELA_EXE = TELA_BIN_DIR / ("tela.exe" if IS_WINDOWS else "tela")
DEFAULT_SKILLS_DIR = TELA_ROOT / "skills"
DEFAULT_TELA_MODELS = Path(os.environ.get("TELA_MODELS", str(TELA_ROOT / "models")))
DEFAULT_COMFY_MODELS = _discover_default_comfy_models()
DEFAULT_OUTPUT_DIR = TELA_ROOT / "outputs"
DEFAULT_COMFY_API_URL = "http://127.0.0.1:8188"
TELA_SERVE_PORT = int(os.environ.get("TELA_SERVE_PORT", "8765"))

TELA_SKILLS_DIR = DEFAULT_SKILLS_DIR
TELA_MODELS = DEFAULT_TELA_MODELS
COMFY_MODELS = DEFAULT_COMFY_MODELS
OUTPUT_DIR = DEFAULT_OUTPUT_DIR
STUDIO_DIR = TELA_ROOT / "studio"
RUNTIME_DIR = STUDIO_DIR / "_runtime"
UPLOAD_DIR = RUNTIME_DIR / "uploads"
STATIC_DIR = STUDIO_DIR / "static"
DONATION_ASSETS_DIR = STATIC_DIR / "donation"
PRESETS_FILE = STUDIO_DIR / "presets.json"
SETTINGS_FILE = STUDIO_DIR / "settings.json"
UI_VERSION_FILE = STUDIO_DIR / "ui_version.json"
THAI_DRAFT_FILE = STUDIO_DIR / "thai_draft.txt"
AGENT_PROMPT_FILE = STUDIO_DIR / "agent_prompt.txt"

HTTP_SERVER: ThreadingHTTPServer | None = None
SERVER_RESTART_REQUESTED = False


def _semver_tuple_basic(ver_str: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", (ver_str or "").strip())
    return tuple(int(n) for n in nums[:4]) if nums else (0, 0, 0)


def get_current_ui_version() -> str:
    best = UI_VERSION
    if UI_VERSION_FILE.is_file():
        try:
            data = json.loads(UI_VERSION_FILE.read_text(encoding="utf-8"))
            cand = str(data.get("version") or "").strip().lstrip("vV")
            if cand and _semver_tuple_basic(cand) > _semver_tuple_basic(best):
                best = cand
        except Exception:
            pass
    return best

DEFAULT_LORA_DIRS = list(
    dict.fromkeys(
        [
            str(COMFY_MODELS / "loras"),
            str(TELA_MODELS / "loras"),
        ]
    )
)

_INIT_DIRS = [
    OUTPUT_DIR,
    STUDIO_DIR,
    RUNTIME_DIR,
    UPLOAD_DIR,
    TELA_MODELS / "diffusion_models",
    TELA_MODELS / "vae",
    TELA_MODELS / "text_encoders",
    TELA_MODELS / "loras",
    TELA_MODELS / "latent_upscale_models",
]
if _EMBEDDED_UI is None:
    _INIT_DIRS.extend([STATIC_DIR, DONATION_ASSETS_DIR])
for _d in _INIT_DIRS:
    _d.mkdir(parents=True, exist_ok=True)


def _read_ui_asset_bytes(rel_path: str) -> bytes | None:
    key = rel_path.replace("\\", "/").lstrip("/")
    if not key or ".." in key.split("/"):
        return None
    if _EMBEDDED_UI is not None:
        data = _EMBEDDED_UI.get_asset(key)
        if data is not None:
            return data
    try:
        target = (STATIC_DIR / key).resolve()
        if str(target).startswith(str(STATIC_DIR.resolve())) and target.is_file():
            return target.read_bytes()
    except Exception:
        pass
    return None


def _has_ui_asset(rel_path: str) -> bool:
    key = rel_path.replace("\\", "/").lstrip("/")
    if not key or ".." in key.split("/"):
        return False
    if _EMBEDDED_UI is not None and _EMBEDDED_UI.has_asset(key):
        return True
    try:
        target = (STATIC_DIR / key).resolve()
        return str(target).startswith(str(STATIC_DIR.resolve())) and target.is_file()
    except Exception:
        return False

ANSI_RE = re.compile(r"\x1b(?:\[[0-9;?]*[A-Za-z]|\][^\x07]*\x07|_G[^\x1b]*\x1b\\)")
KITTY_GFX_RE = re.compile(r"\x1b_G([^;]*);([^\x1b]*)\x1b\\")
KITTY_GFX_BYTES_RE = re.compile(rb"\x1b_G([^;]*);([^\x1b]*)\x1b\\")


def _encode_raw_rgb_to_png(raw_bytes: bytes, width: int, height: int, channels: int) -> bytes:
    if width <= 0 or height <= 0 or channels not in (3, 4):
        return b""
    row_bytes = width * channels
    if len(raw_bytes) < row_bytes * height:
        return b""
    scanlines = bytearray()
    for y in range(height):
        scanlines.append(0)
        start = y * row_bytes
        scanlines.extend(raw_bytes[start : start + row_bytes])

    def _chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    color_type = 6 if channels == 4 else 2
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    idat = zlib.compress(bytes(scanlines), level=1)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
STEP_RE = re.compile(r"\bstep\s+(\d+)\s*/\s*(\d+)", re.IGNORECASE)
DONE_STEP_RE = re.compile(r"\bdone\s+(\d+)\s*/\s*(\d+)", re.IGNORECASE)
SEC_STEP_RE = re.compile(r"(\d+(?:\.\d+)?)\s*s/step", re.IGNORECASE)
CAL_RE = re.compile(r"(?:loading|calibrate|quantiz[a-z]*)[^0-9]*(\d+)\s*/\s*(\d+)\s*(?:blocks|layers|tensors)?", re.IGNORECASE)
SAVED_RE = re.compile(r"(?:^|\s)saved\s+(.+\.(?:mp4|png|jpg|jpeg|webp))\s*$", re.IGNORECASE)
CLIP_OUT_RE = re.compile(r"\bout=([^\s]+\.(?:mp4|png|jpg|jpeg|webp))", re.IGNORECASE)
WIN_SCOPE_RE = re.compile(r"^w\d+(?:[-,]\d+)*$", re.IGNORECASE)
OUTPUT_SEQ_RE = re.compile(r"^\d{6}_(\d{4,})(?:_|\.)")


def next_output_prefix(output_dir: Path) -> str:
    ymd = datetime.datetime.now().strftime("%y%m%d")
    max_seq = 0
    try:
        if output_dir.is_dir():
            for f in output_dir.iterdir():
                if not f.is_file():
                    continue
                m = OUTPUT_SEQ_RE.match(f.name)
                if m:
                    val = int(m.group(1))
                    if val > max_seq:
                        max_seq = val
    except Exception:
        pass
    return f"{ymd}_{max_seq + 1:04d}"

MULTISTEP_SAMPLERS = {"res_multistep", "dpmpp_2m", "dpmpp_2m_sde", "er_sde", "dpmpp_3m_sde"}


# ---------------------------------------------------------------------------
# Windows Hardware Telemetry (Zero external dependencies)
# ---------------------------------------------------------------------------
class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", ctypes.c_uint32), ("dwHighDateTime", ctypes.c_uint32)]


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_uint32),
        ("dwMemoryLoad", ctypes.c_uint32),
        ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64),
        ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64),
        ("ullAvailVirtual", ctypes.c_uint64),
        ("ullAvailExtendedVirtual", ctypes.c_uint64),
    ]


class HardwareMonitor:
    def __init__(self):
        self._lock = threading.Lock()
        self._prev_idle = 0
        self._prev_total = 0
        self._last_cpu = 0.0
        self._gpu_cache = {
            "gpu_name": "ไม่พบ NVIDIA GPU",
            "vram_used_gb": 0.0,
            "vram_total_gb": 0.0,
            "vram_total_mb": 0,
            "vram_pct": 0,
            "gpu_util": 0,
            "gpu_temp": 0,
            "gpu_power_w": 0.0,
        }
        self._gpu_ts = 0.0
        self._sample_cpu()

    def _sample_cpu(self) -> float:
        if IS_WINDOWS:
            idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
            if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
                return self._last_cpu
            to_u64 = lambda ft: (ft.dwHighDateTime << 32) | ft.dwLowDateTime
            i_val = to_u64(idle)
            t_val = to_u64(kernel) + to_u64(user)
        else:
            try:
                first = Path("/proc/stat").read_text(encoding="utf-8").splitlines()[0].split()
                nums = [int(x) for x in first[1:9]]
                i_val = nums[3] + (nums[4] if len(nums) > 4 else 0)
                t_val = sum(nums)
            except Exception:
                return self._last_cpu
        di = i_val - self._prev_idle
        dt = t_val - self._prev_total
        self._prev_idle, self._prev_total = i_val, t_val
        if dt > 0 and self._prev_total > 0:
            self._last_cpu = max(0.0, min(100.0, (1.0 - (di / dt)) * 100.0))
        return self._last_cpu

    def _sample_ram(self) -> tuple[float, float, int]:
        if IS_WINDOWS:
            mem = MEMORYSTATUSEX()
            mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
            ram_total_gb = mem.ullTotalPhys / (1024**3)
            ram_used_gb = (mem.ullTotalPhys - mem.ullAvailPhys) / (1024**3)
            ram_pct = int(mem.dwMemoryLoad)
            return ram_used_gb, ram_total_gb, ram_pct
        try:
            kv: dict[str, int] = {}
            for ln in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
                if ":" in ln:
                    k, rest = ln.split(":", 1)
                    parts = rest.strip().split()
                    if parts and parts[0].isdigit():
                        kv[k.strip()] = int(parts[0])
            tot_kb = kv.get("MemTotal", 0)
            avail_kb = kv.get("MemAvailable", kv.get("MemFree", 0))
            if tot_kb > 0:
                ram_total_gb = tot_kb / (1024.0 * 1024.0)
                ram_used_gb = max(0.0, (tot_kb - avail_kb) / (1024.0 * 1024.0))
                ram_pct = int(round((ram_used_gb / ram_total_gb) * 100.0))
                return ram_used_gb, ram_total_gb, ram_pct
        except Exception:
            pass
        return 0.0, 0.0, 0

    def snapshot(self) -> dict:
        with self._lock:
            cpu_pct = round(self._sample_cpu())
            ram_used_gb, ram_total_gb, ram_pct = self._sample_ram()

            now = time.monotonic()
            if now - self._gpu_ts >= 1.5:
                self._gpu_ts = now
                try:
                    proc = subprocess.run(
                        [
                            "nvidia-smi",
                            "--query-gpu=name,memory.used,memory.total,utilization.gpu,temperature.gpu,power.draw",
                            "--format=csv,noheader,nounits",
                        ],
                        capture_output=True,
                        text=True,
                        timeout=2.0,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    if proc.returncode == 0 and proc.stdout.strip():
                        parts = [p.strip() for p in proc.stdout.strip().splitlines()[0].split(",")]
                        if len(parts) >= 6:
                            g_name = parts[0].replace("NVIDIA GeForce ", "").replace("NVIDIA ", "")
                            v_used = float(parts[1]) / 1024.0
                            v_tot_mb = max(100, int(round(float(parts[2]))))
                            v_tot = max(0.1, float(parts[2]) / 1024.0)
                            self._gpu_cache = {
                                "gpu_name": g_name,
                                "vram_used_gb": round(v_used, 1),
                                "vram_total_gb": round(v_tot, 1),
                                "vram_total_mb": v_tot_mb,
                                "vram_pct": round((v_used / v_tot) * 100),
                                "gpu_util": int(float(parts[3])) if parts[3].replace(".", "").isdigit() else 0,
                                "gpu_temp": int(float(parts[4])) if parts[4].replace(".", "").isdigit() else 0,
                                "gpu_power_w": round(float(parts[5]), 1) if parts[5].replace(".", "").isdigit() else 0.0,
                            }
                except Exception:
                    pass

            return {
                "cpu_pct": cpu_pct,
                "ram_used_gb": round(ram_used_gb, 1),
                "ram_total_gb": round(ram_total_gb, 1),
                "ram_pct": ram_pct,
                **self._gpu_cache,
            }


HW_MON = HardwareMonitor()
_CACHED_GPU_VRAM_TOTAL_MB = 0


def detect_gpu_total_vram_mb() -> int:
    global _CACHED_GPU_VRAM_TOTAL_MB
    if _CACHED_GPU_VRAM_TOTAL_MB > 0:
        return _CACHED_GPU_VRAM_TOTAL_MB
    try:
        snap = HW_MON.snapshot()
        mb = int(snap.get("vram_total_mb") or 0)
        if mb > 0:
            _CACHED_GPU_VRAM_TOTAL_MB = mb
            return mb
    except Exception:
        pass
    if TELA_EXE.is_file():
        try:
            dp = subprocess.run(
                [str(TELA_EXE), "doctor", "--json"],
                capture_output=True,
                text=True,
                timeout=4.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            doc = json.loads(dp.stdout or "{}")
            mb = int((doc.get("gpu") or {}).get("vram_total_mb") or 0)
            if mb > 0:
                _CACHED_GPU_VRAM_TOTAL_MB = mb
                return mb
        except Exception:
            pass
    return 0


def normalize_vram_budget_spec(val: object) -> str:
    s = str(val or "").strip().lower()
    if not s or s == "auto":
        return "auto"
    m_pct = re.match(r"^(\d{1,3})\s*%$", s)
    if m_pct:
        pct = max(10, min(100, int(m_pct.group(1))))
        return "auto" if pct >= 100 else f"{pct}%"
    m_sz = re.match(r"^(\d+)\s*(gb|g|mb|m)$", s)
    if m_sz:
        num = int(m_sz.group(1))
        unit = "gb" if m_sz.group(2).startswith("g") else "mb"
        if num > 0:
            return f"{num}{unit}"
    return "auto"


def _vram_spec_to_mb_and_cli(spec: str, total_mb: int) -> tuple[int, str]:
    norm = normalize_vram_budget_spec(spec)
    if norm == "auto":
        return 0, "auto"
    if norm.endswith("%"):
        pct = int(norm[:-1])
        base_mb = total_mb if total_mb > 0 else 8192
        min_floor = 2048 if (0 < total_mb < 3200) else 3072
        calc_mb = max(min_floor, int(round(base_mb * pct / 100.0)))
        if total_mb > 0:
            calc_mb = min(total_mb, calc_mb)
        return calc_mb, f"{calc_mb}mb"
    if norm.endswith("gb"):
        gb = int(norm[:-2])
        return gb * 1024, f"{gb}gb"
    if norm.endswith("mb"):
        mb = max(2048, int(norm[:-2]))
        return mb, f"{mb}mb"
    return 0, "auto"


def resolve_effective_vram_budget(requested_spec: object = None, cfg: dict | None = None) -> str:
    s = cfg if isinstance(cfg, dict) else load_settings()
    sys_spec = normalize_vram_budget_spec(s.get("vram_limit"))
    req_spec = normalize_vram_budget_spec(requested_spec)
    if sys_spec == "auto" and req_spec == "auto":
        return "auto"
    total_mb = detect_gpu_total_vram_mb()
    sys_mb, sys_cli = _vram_spec_to_mb_and_cli(sys_spec, total_mb)
    req_mb, req_cli = _vram_spec_to_mb_and_cli(req_spec, total_mb)
    if sys_mb > 0 and req_mb > 0:
        return sys_cli if sys_mb <= req_mb else req_cli
    return sys_cli if sys_mb > 0 else req_cli


def resolve_auto_2k_upscale_vram_cap(current_vram_budget: str, upscaler_spec: str) -> str:
    """
    When VRAM budget is left on 'auto' on <= 16 GB GPUs (e.g. RTX 5060 Ti 16GB / RTX 4060 Ti 16GB / RTX 5080 16GB)
    and a heavy 2K DiT/latent upscaler (TaoMate-RefVSR 2K or SeedVR2) is active, Tela's default auto plan
    peaks around ~15.2-15.6 GiB, colliding with Windows 11 WDDM + browser VRAM and triggering cuBLASLt status 13.
    Automatically reserves safe headroom so surplus blocks stream cleanly through host RAM.
    """
    if current_vram_budget and current_vram_budget != "auto":
        return ""
    low_u = (upscaler_spec or "").strip().lower()
    if not (low_u.startswith("taomate") or "seedvr" in low_u):
        return ""
    total_mb = detect_gpu_total_vram_mb()
    if 14_000 <= total_mb <= 17_500:
        return "12gb"
    if 10_500 <= total_mb < 14_000:
        return "9gb"
    if 0 < total_mb < 10_500:
        return "6gb"
    return ""


# ---------------------------------------------------------------------------
# Presets Management
# ---------------------------------------------------------------------------
DEFAULT_PRESETS = {
    # --- 1. วิดีโอตัวละครพูดได้ (ใส่รูปอ้างอิง · Ref2VA) ---
    "วิดีโอตัวละครพูดได้ · เร็วมาตรฐาน (16:9)": {
        "_builtin": True,
        "category": "ref2va",
        "tab": "ref2va",
        "checkpoint": "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [{"file": "anyflow2_h3_ref2va_33b_4step_bf16.safetensors", "strength": "1.0", "mode": "auto"}],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1312x736",
        "duration_s": 15,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 4,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "plato_mode": "full_32b",
        "storyboard_enabled": False,
    },
    "วิดีโอตัวละครพูดได้ · สมจริง Reels/TikTok (9:16)": {
        "_builtin": True,
        "category": "ref2va",
        "tab": "ref2va",
        "checkpoint": "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "9:16",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "832x1504",
        "duration_s": 15,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 20,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "plato_mode": "full_32b",
        "storyboard_enabled": False,
    },
    "วิดีโอตัวละครพูดได้ · คมชัดสูงระดับ 2K (16:9)": {
        "_builtin": True,
        "category": "ref2va",
        "tab": "ref2va",
        "checkpoint": "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "taomate:x2",
        "size": "1312x736",
        "duration_s": 10,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 20,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "plato_mode": "full_32b",
        "storyboard_enabled": False,
    },
    "วิดีโอตัวละครพูดได้ · คมชัด 2K ประหยัดแรม (9:16)": {
        "_builtin": True,
        "category": "ref2va",
        "tab": "ref2va",
        "checkpoint": "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "9:16",
        "render_stages": 1,
        "native_upscaler": "relayvsr:x2",
        "size": "832x1504",
        "duration_s": 10,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 20,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "plato_mode": "full_32b",
        "storyboard_enabled": False,
    },
    "วิดีโอตัวละครพูดได้ · รายละเอียดสูงสุด 20-Step (16:9)": {
        "_builtin": True,
        "category": "ref2va",
        "tab": "ref2va",
        "checkpoint": "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1312x736",
        "duration_s": 10,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 20,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "plato_mode": "full_32b",
        "storyboard_enabled": False,
    },
    # --- 2. วิดีโอจากข้อความ / ภาพเปิด-ปิด (T2V & FL2VA) ---
    "วิดีโอจากข้อความ/คีย์เฟรม · เร็วมาตรฐาน (16:9)": {
        "_builtin": True,
        "category": "t2v",
        "tab": "t2v",
        "checkpoint": "minimax_h3_fl2va_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [{"file": "anyflow2_h3_t2va_33b_4step_bf16.safetensors", "strength": "1.0", "mode": "auto"}],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1312x736",
        "duration_s": 15,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 4,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    "วิดีโอจากข้อความ/คีย์เฟรม · Reels/TikTok (9:16)": {
        "_builtin": True,
        "category": "t2v",
        "tab": "t2v",
        "checkpoint": "minimax_h3_fl2va_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [{"file": "anyflow2_h3_t2va_33b_4step_bf16.safetensors", "strength": "1.0", "mode": "auto"}],
        "refmods": [],
        "aspect": "9:16",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "736x1312",
        "duration_s": 15,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 4,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    "วิดีโอต่อเนื่อง Long-Take 20 วิ · Pro (16:9)": {
        "_builtin": True,
        "category": "t2v",
        "tab": "t2v",
        "checkpoint": "minimax_h3_fl2va_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [{"file": "anyflow2_h3_t2va_33b_4step_bf16.safetensors", "strength": "1.0", "mode": "auto"}],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1312x736",
        "duration_s": 20,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 4,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    "เช็คมุมกล้องด่วน ~15 วิ · พรีวิว 2-Step (16:9)": {
        "_builtin": True,
        "category": "t2v",
        "tab": "t2v",
        "checkpoint": "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
        "quant_preset": "int8",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1280x704",
        "duration_s": 4,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "pi_h3_2step_dwd_adapter_int8_convrot.safetensors",
        "sampler": "piflow",
        "steps": 2,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "single",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    "พรีวิววิดีโอพร้อมเสียง ~25 วิ · 4-Step (16:9)": {
        "_builtin": True,
        "category": "t2v",
        "tab": "t2v",
        "checkpoint": "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
        "quant_preset": "int8",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1280x704",
        "duration_s": 4,
        "audio_mode": "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "pi_h3_4step_dwd_adapter_int8_convrot.safetensors",
        "sampler": "piflow",
        "steps": 4,
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "single",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    # --- 3. สลับตัวละครตามคลิปต้นแบบ (Viggle Remake) ---
    "สลับคนในคลิปตามต้นแบบ · Viggle Remake (16:9)": {
        "_builtin": True,
        "category": "remake",
        "tab": "ref2va",
        "checkpoint": "viggle-remake-swap-int4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "832x480",
        "duration_s": 15,
        "audio_mode": "forced",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 6,
        "knots": "1.0,0.990476,0.965243,0.923077,0.8,0.631579,0.0",
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": True,
        "keyframe_until": 0.9,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "plato_mode": "auto_plato",
        "storyboard_enabled": False,
    },
    "สลับคนในคลิป Reels/TikTok · Viggle Remake (9:16)": {
        "_builtin": True,
        "category": "remake",
        "tab": "ref2va",
        "checkpoint": "viggle-remake-swap-int4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "9:16",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "480x832",
        "duration_s": 15,
        "audio_mode": "forced",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 6,
        "knots": "1.0,0.990476,0.965243,0.923077,0.8,0.631579,0.0",
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": True,
        "keyframe_until": 0.9,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "plato_mode": "auto_plato",
        "storyboard_enabled": False,
    },
    "แก้ชุด/ฉากในคลิปตามคำสั่ง · Viggle Edit (16:9)": {
        "_builtin": True,
        "category": "remake",
        "tab": "ref2va",
        "checkpoint": "viggle-remake-edit-int4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "832x480",
        "duration_s": 15,
        "audio_mode": "forced",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "auto",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 6,
        "knots": "1.0,0.97561,0.945946,0.909091,0.862069,0.727273,0.0",
        "shift": "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": True,
        "keyframe_until": 0.9,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "plato_mode": "auto_plato",
        "storyboard_enabled": False,
    },
    # --- 4. ภาพนิ่งคมชัด & ตัวหนังสือ (H3-Image & Ideogram 4.6) ---
    "ภาพถ่ายคนจริงผิวเนียน 2.5K · H3-Image (9:16)": {
        "_builtin": True,
        "category": "image",
        "tab": "image",
        "image_engine": "h3",
        "checkpoint": "minimax_h3_image_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "9:16",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1440x2560",
        "duration_s": 3,
        "audio_mode": "none",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 6,
        "shift": "3/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    "ภาพถ่ายสตูดิโอคมชัด 2.5K · H3-Image (16:9)": {
        "_builtin": True,
        "category": "image",
        "tab": "image",
        "image_engine": "h3",
        "checkpoint": "minimax_h3_image_nvfp4.safetensors",
        "quant_preset": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "2560x1440",
        "duration_s": 3,
        "audio_mode": "none",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 6,
        "shift": "3/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "storyboard_enabled": False,
    },
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · Ideogram + เกลี่ยผิว (9:16)": {
        "_builtin": True,
        "category": "image",
        "tab": "image",
        "image_engine": "ideogram",
        "checkpoint": "ideogram_4.6_int8_convrot.safetensors",
        "quant_preset": "int8",
        "text_quant": "int8",
        "snapback": True,
        "loras": [],
        "refmods": [],
        "aspect": "9:16",
        "render_stages": 1,
        "native_upscaler": "seedvr2:x2",
        "size": "736x1312",
        "duration_s": 3,
        "audio_mode": "none",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 12,
        "shift": "3/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "storyboard_enabled": False,
    },
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · Ideogram + เกลี่ยผิว (16:9)": {
        "_builtin": True,
        "category": "image",
        "tab": "image",
        "image_engine": "ideogram",
        "checkpoint": "ideogram_4.6_int8_convrot.safetensors",
        "quant_preset": "int8",
        "text_quant": "int8",
        "snapback": True,
        "loras": [],
        "refmods": [],
        "aspect": "16:9",
        "render_stages": 1,
        "native_upscaler": "seedvr2:x2",
        "size": "1312x736",
        "duration_s": 3,
        "audio_mode": "none",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off",
        "dwd_adapter": "",
        "sampler": "euler",
        "steps": 12,
        "shift": "3/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "step_cache": "off",
        "spectral": "off",
        "storyboard_enabled": False,
    },
}

TELA_PRESETS_DIR = TELA_ROOT / "presets"
PRESETS_LOCK = threading.RLock()

# Upstream presets/*.txt stems already represented by curated DEFAULT_PRESETS above
COVERED_TELA_TXT_STEMS = {
    "default",
    "anyflow2-ref2va",
    "anyflow2-t2va",
    "ideogram4.6",
    "viggle-remake",
    "viggle-remake-edit",
}

_PRESET_ACRONYMS = {
    "ref2va": "Ref2VA",
    "t2va": "T2VA",
    "t2v": "T2V",
    "fl2va": "FL2VA",
    "i2v": "I2V",
    "h3": "H3",
    "dwd": "DWD",
    "2k": "2K",
    "4k": "4K",
    "hd": "HD",
    "vl": "VL",
    "fp8": "FP8",
    "fp16": "FP16",
    "bf16": "BF16",
    "int8": "INT8",
    "int4": "INT4",
    "nvfp4": "NVFP4",
}


def _normalize_deleted_presets_list(raw_list: object) -> list[str]:
    if not isinstance(raw_list, list):
        return []
    cleaned: list[str] = []
    seen: set[str] = set()
    for item in raw_list:
        s = str(item or "").strip()
        if not s:
            continue
        low = s.lower()
        if low not in seen:
            seen.add(low)
            cleaned.append(s)
    return cleaned


def _format_upstream_preset_title(stem: str) -> str:
    tokens = [t for t in re.split(r"[\s_-]+", stem.strip()) if t]
    pretty_parts: list[str] = []
    for tok in tokens:
        low = tok.lower()
        if low in _PRESET_ACRONYMS:
            pretty_parts.append(_PRESET_ACRONYMS[low])
        elif re.match(r"^\d+step$", low):
            pretty_parts.append(low.replace("step", "-Step"))
        elif re.match(r"^v\d", low):
            pretty_parts.append(low)
        else:
            pretty_parts.append(tok[:1].upper() + tok[1:])
    pretty = " ".join(pretty_parts) or stem
    return f"Tela Official · {pretty}"


def _tokenize_tela_preset_lines(text: str) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    bool_flags = {"remake", "snapback", "facefix", "spark"}
    for raw_line in (text or "").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("--"):
            parts = line.split()
            idx = 0
            while idx < len(parts):
                tok = parts[idx]
                if tok.startswith("--"):
                    key_part = tok[2:].strip()
                    if "=" in key_part:
                        k, v = key_part.split("=", 1)
                        pairs.append((k.strip().lower(), v.strip()))
                        idx += 1
                    elif idx + 1 < len(parts) and not parts[idx + 1].startswith("--"):
                        pairs.append((key_part.lower(), parts[idx + 1].strip()))
                        idx += 2
                    else:
                        pairs.append((key_part.lower(), "on" if key_part.lower() in bool_flags else "true"))
                        idx += 1
                else:
                    idx += 1
        elif "=" in line:
            k, v = line.split("=", 1)
            k_clean = k.strip().lstrip("-").lower()
            v_clean = v.strip()
            if k_clean:
                pairs.append((k_clean, v_clean))
    return pairs


def parse_tela_preset_txt_file(txt_path: Path) -> tuple[str, dict] | None:
    """
    Parses an upstream sfumato-ai/tela `presets/<name>.txt` file (supporting both `key=value`
    and `--flag value` syntax) into a Tela Studio Pro UI preset entry.
    """
    try:
        raw_txt = txt_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    kv_pairs = _tokenize_tela_preset_lines(raw_txt)
    if not kv_pairs:
        return None

    stem = txt_path.stem.strip()
    stem_low = stem.lower()
    preset_title = _format_upstream_preset_title(stem)

    is_ideo = "ideogram" in stem_low
    is_img = is_ideo or ("image" in stem_low and "ref2va" not in stem_low and "t2v" not in stem_low)
    is_t2v = any(tag in stem_low for tag in ("t2va", "t2v", "fl2va"))

    data: dict = {
        "tab": "image" if is_img else ("t2v" if is_t2v else "ref2va"),
        "image_engine": "ideogram" if is_ideo else "h3",
        "checkpoint": (
            "ideogram_4.6_int8_convrot.safetensors"
            if is_ideo
            else (
                "minimax_h3_image_nvfp4.safetensors"
                if is_img
                else (
                    "minimax_h3_fl2va_nvfp4.safetensors"
                    if is_t2v
                    else "Minimax-h3_Singularity_ref2va_v2_nvfp4.safetensors"
                )
            )
        ),
        "quant_preset": "auto",
        "text_quant": "auto",
        "loras": [],
        "refmods": [],
        "aspect": "1:1" if is_ideo else "16:9",
        "render_stages": 1,
        "native_upscaler": "off",
        "size": "1024x1024" if is_ideo else ("5472x3072" if is_img else "1312x736"),
        "duration_s": 3 if is_img else 15,
        "audio_mode": "none" if is_img else "generate",
        "audio_lock_range": "",
        "spark": True,
        "ref_cache": "off" if (is_img or is_t2v) else "auto",
        "dwd_adapter": "",
        "sampler": "euler" if (is_img or is_t2v) else "lcm",
        "steps": 12 if is_ideo else 6,
        "shift": "3/3" if is_img else "12/3",
        "cfg": 1.0,
        "crf": 16,
        "pix_fmt": "yuv420p",
        "cuda_graph": "off",
        "swiglu_quant": "auto",
        "seed": -1,
        "vram_budget": "auto",
        "ram_budget": "auto",
        "window_blend": "auto",
        "seamless_loop": False,
        "remake_mode": False,
        "pins": "",
        "inpaint_enabled": False,
        "facefix": False,
        "snapback": is_ideo,
        "step_cache": "off",
        "spectral": "off",
        "storyboard_enabled": False,
        "_upstream_file": txt_path.name,
    }

    explicit_steps = False
    width_px: int | None = None
    height_px: int | None = None
    megapixels_val: float | None = None

    def _is_truthy(v: str) -> bool:
        return v.strip().lower() not in {"off", "false", "0", "no", "none"}

    for k, v in kv_pairs:
        if not v:
            continue
        if k == "checkpoint":
            ck_base = Path(v).name
            data["checkpoint"] = ck_base
            ck_low = ck_base.lower()
            if "ideogram" in ck_low:
                data["tab"] = "image"
                data["image_engine"] = "ideogram"
                data["audio_mode"] = "none"
                data["shift"] = "3/3"
            elif "h3_image" in ck_low or "h3-image" in ck_low:
                data["tab"] = "image"
                data["image_engine"] = "h3"
                data["audio_mode"] = "none"
                data["shift"] = "3/3"
            elif "fl2va" in ck_low and "ref2va" not in ck_low:
                data["tab"] = "t2v"
        elif k == "lora":
            if v.lower() == "none":
                data["loras"] = []
            else:
                l_parts = v.split(":")
                l_file = Path(l_parts[0].strip()).name
                l_str = l_parts[1].strip() if len(l_parts) >= 2 and l_parts[1].strip() else "1.0"
                l_mode_raw = l_parts[2].strip().lower() if len(l_parts) >= 3 else "auto"
                l_mode = l_mode_raw if l_mode_raw in {"auto", "fold", "branch"} else "auto"
                if l_file:
                    data["loras"].append({"file": l_file, "strength": l_str, "mode": l_mode})
                    if "t2va" in l_file.lower() and "checkpoint" not in {x[0] for x in kv_pairs}:
                        data["tab"] = "t2v"
                        data["checkpoint"] = "minimax_h3_fl2va_nvfp4.safetensors"
        elif k == "sampler":
            data["sampler"] = v.lower()
        elif k == "steps":
            try:
                data["steps"] = max(1, int(float(v)))
                explicit_steps = True
            except Exception:
                pass
        elif k == "knots":
            knot_vals = [x.strip() for x in v.split(",") if x.strip()]
            if len(knot_vals) >= 2:
                data["knots"] = ",".join(knot_vals)
                if not explicit_steps:
                    data["steps"] = max(1, len(knot_vals) - 1)
        elif k == "cfg":
            try:
                data["cfg"] = max(0.0, float(v))
            except Exception:
                pass
        elif k == "shift":
            data["shift"] = v
        elif k == "spark":
            data["spark"] = _is_truthy(v)
        elif k == "remake":
            data["remake_mode"] = _is_truthy(v)
            if data["remake_mode"] and data["tab"] == "image":
                data["tab"] = "ref2va"
        elif k == "audio":
            aud_low = v.lower()
            if aud_low in {"generate", "forced", "none"}:
                data["audio_mode"] = aud_low
        elif k in {"keyframe-until", "keyframe_until"}:
            try:
                data["keyframe_until"] = round(float(v), 3)
            except Exception:
                pass
        elif k == "width":
            try:
                width_px = max(64, (int(float(v)) // 32) * 32)
            except Exception:
                pass
        elif k == "height":
            try:
                height_px = max(64, (int(float(v)) // 32) * 32)
            except Exception:
                pass
        elif k == "size":
            m_sz = re.match(r"^(\d+)[x×](\d+)$", v.lower().replace(" ", ""))
            if m_sz:
                width_px = max(64, (int(m_sz.group(1)) // 32) * 32)
                height_px = max(64, (int(m_sz.group(2)) // 32) * 32)
        elif k == "megapixels":
            try:
                megapixels_val = max(0.05, float(v))
            except Exception:
                pass
        elif k == "frames":
            try:
                fr = max(1, int(float(v)))
                if fr == 1:
                    data["tab"] = "image"
                else:
                    data["duration_s"] = max(1, min(120, int(round(fr / 24.0))))
            except Exception:
                pass
        elif k == "quant":
            for q_tok in v.split(","):
                qt = q_tok.strip().lower()
                if not qt:
                    continue
                if qt.startswith("dit="):
                    dv = qt.split("=", 1)[1].strip()
                    if dv in {"int8", "nvfp4", "nvfp4a8", "w4a8"}:
                        data["quant_preset"] = dv
                    elif dv == "int4":
                        data["quant_preset"] = "w4a8"
                elif qt.startswith("text="):
                    tv = qt.split("=", 1)[1].strip()
                    if tv in {"auto", "int8", "int4", "nvfp4"}:
                        data["text_quant"] = tv
                elif qt.startswith("swiglu="):
                    sv = qt.split("=", 1)[1].strip()
                    if sv in {"auto", "fp8", "bf16", "off"}:
                        data["swiglu_quant"] = "off" if sv == "bf16" else sv
                elif qt in {"int8", "nvfp4", "nvfp4a8", "w4a8"}:
                    data["quant_preset"] = qt
        elif k in {"step-cache", "step_cache"}:
            sc_low = v.lower()
            if sc_low in {"off", "liteca", "teacache", "magcache"}:
                data["step_cache"] = sc_low
        elif k == "spectral":
            sp_low = v.lower()
            if sp_low in {"off", "on", "full"}:
                data["spectral"] = sp_low
        elif k == "snapback":
            data["snapback"] = _is_truthy(v)
        elif k == "facefix":
            data["facefix"] = _is_truthy(v)
        elif k == "guidance":
            data["guidance"] = v
        elif k == "slg":
            data["slg"] = v
        elif k in {"dwd-adapter", "dwd_adapter"}:
            data["dwd_adapter"] = Path(v).name
        elif k == "upscaler":
            data["native_upscaler"] = v
        elif k in {"latent-upscaler", "latent_upscaler"}:
            if "taomate" in v.lower():
                data["native_upscaler"] = "taomate:x2"
        elif k in {"ref-cache", "ref_cache"}:
            data["ref_cache"] = v.lower()

    if width_px and height_px:
        data["size"] = f"{width_px}x{height_px}"
        ratio_f = width_px / max(1, height_px)
        if abs(ratio_f - 1.0) < 0.06:
            data["aspect"] = "1:1"
        elif ratio_f < 0.85:
            data["aspect"] = "9:16"
        elif ratio_f > 2.05:
            data["aspect"] = "21:9"
        else:
            data["aspect"] = "16:9"
    elif megapixels_val is not None:
        w_mp, h_mp = mp_to_aligned_wh(megapixels_val, data["aspect"], 32)
        data["size"] = f"{w_mp}x{h_mp}"

    return preset_title, data


def discover_upstream_tela_presets() -> dict[str, dict]:
    """
    Scans `presets/*.txt` shipped by `sfumato-ai/tela` and returns any newly introduced
    upstream presets not already covered by `COVERED_TELA_TXT_STEMS`.
    """
    found: dict[str, dict] = {}
    if not TELA_PRESETS_DIR.is_dir():
        return found
    for txt_file in sorted(TELA_PRESETS_DIR.glob("*.txt")):
        stem_low = txt_file.stem.strip().lower()
        if not stem_low or stem_low in COVERED_TELA_TXT_STEMS:
            continue
        parsed = parse_tela_preset_txt_file(txt_file)
        if parsed:
            p_title, p_data = parsed
            found[p_title] = p_data
    return found


def record_deleted_preset(name: str, deleted_entry: dict | None = None) -> None:
    clean_name = (name or "").strip()
    if not clean_name:
        return
    with SETTINGS_LOCK:
        cfg = load_settings()
        del_list = _normalize_deleted_presets_list(cfg.get("deleted_presets"))
        seen_low = {x.lower() for x in del_list}
        changed = False
        if clean_name.lower() not in seen_low:
            del_list.append(clean_name)
            seen_low.add(clean_name.lower())
            changed = True
        up_file = str((deleted_entry or {}).get("_upstream_file") or "").strip()
        if up_file:
            up_tag = f"upstream:{up_file.lower()}"
            if up_tag not in seen_low:
                del_list.append(up_tag)
                seen_low.add(up_tag)
                changed = True
        if changed:
            cfg["deleted_presets"] = del_list
            save_settings(cfg)


def unmark_deleted_preset(name: str) -> None:
    clean_name = (name or "").strip()
    if not clean_name:
        return
    with SETTINGS_LOCK:
        cfg = load_settings()
        del_list = _normalize_deleted_presets_list(cfg.get("deleted_presets"))
        filtered = [x for x in del_list if x.lower() != clean_name.lower()]
        if len(filtered) != len(del_list):
            cfg["deleted_presets"] = filtered
            save_settings(cfg)


def sync_presets_catalog() -> tuple[dict, list[str]]:
    """
    Loads `studio/presets.json`, merges any new built-in `DEFAULT_PRESETS` and any new
    upstream `presets/*.txt` from `tela.exe`, while permanently respecting presets the
    user previously deleted (`deleted_presets` in settings / user_profile).
    Returns `(presets_dict, newly_added_preset_names)`.
    """
    with PRESETS_LOCK:
        cfg = load_settings()
        deleted_list = _normalize_deleted_presets_list(cfg.get("deleted_presets"))
        deleted_lower = {x.lower() for x in deleted_list}

        system_catalog: dict[str, dict] = {}
        for k, v in DEFAULT_PRESETS.items():
            system_catalog[k] = json.loads(json.dumps(v))
        for k, v in discover_upstream_tela_presets().items():
            up_file = str(v.get("_upstream_file") or "").strip().lower()
            if up_file and f"upstream:{up_file}" in deleted_lower:
                continue
            if k not in system_catalog:
                system_catalog[k] = v

        system_keys_lower = {k.lower() for k in system_catalog}
        file_existed = PRESETS_FILE.is_file()
        current: dict = {}
        if file_existed:
            try:
                loaded_raw = json.loads(PRESETS_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded_raw, dict):
                    current = loaded_raw
                else:
                    file_existed = False
            except Exception:
                file_existed = False

        changed = not file_existed
        retired_builtin_lower = {
            "anyflow2 4-step · ref2va เร็วพิเศษ (16:9)",
            "anyflow2 4-step · fl2va,t2v เร็วพิเศษ (16:9)",
            "ref2va nvfp4 + realism portrait 9:16",
            "pi-h3 dwd 2-step · พรีวิวด่วนพิเศษ ~15 วิ (16:9)",
            "pi-h3 dwd 4-step · พรีวิวเร็วพร้อมเสียง ~25 วิ (16:9)",
            "viggle remake · สลับตัวละครตามคลิปต้นแบบ (6-step)",
            "high-detail 12-step + liteca · คมชัดสูงเร่งสปีด 1.8× (16:9)",
            "cinema 2k · anyflow2 + อัพสเกล taomate-refvsr (16:9)",
            "h3-image 16.82mp ภาพนิ่งคมชัดสูง (nvfp4)",
            "ideogram 4.6 · ภาพนิ่ง & ตัวอักษรคมชัด (12-step)",
            "h3-image · ภาพถ่ายผิวเนียนสมจริง 2.5k (9:16)",
            "h3-image · ภาพนิ่งคมชัดสูงสตูดิโอ 2.5k (16:9)",
            "ideogram 4.6 · ภาพนิ่ง & ตัวอักษรผิวเนียน + seedvr2 (9:16)",
            "ideogram 4.6 · ภาพนิ่ง & ตัวอักษรผิวเนียน + seedvr2 (16:9)",
            "วิดีโอตัวละครพูดได้ · เร็วมาตรฐาน (แนวนอน 16:9)",
            "วิดีโอตัวละครพูดได้ · สมจริงแนวตั้ง reels/tiktok (9:16)",
            "วิดีโอตัวละครพูดได้ · คมชัดสูงระดับ 2k (แนวนอน 16:9)",
            "วิดีโอตัวละครพูดได้ · รายละเอียดสูง 12-step (แนวนอน 16:9)",
            "วิดีโอตัวละครพูดได้ · รายละเอียดสูง 12-step (16:9)",
            "วิดีโอจากข้อความ/คีย์เฟรม · เร็วมาตรฐาน (แนวนอน 16:9)",
            "เช็คมุมกล้องด่วน ~15 วิ · พรีวิว 2-step (แนวนอน 16:9)",
            "พรีวิววิดีโอพร้อมเสียง ~25 วิ · 4-step (แนวนอน 16:9)",
            "สลับคนในคลิปตามต้นแบบ · viggle remake (แนวนอน 16:9)",
            "ภาพถ่ายคนจริงผิวเนียน 2.5k · h3-image (แนวตั้ง 9:16)",
            "ภาพถ่ายสตูดิโอคมชัด 2.5k · h3-image (แนวนอน 16:9)",
            "ภาพนิ่งพร้อมตัวหนังสือคมชัด · ideogram + เกลี่ยผิว (แนวตั้ง 9:16)",
            "ภาพนิ่งพร้อมตัวหนังสือคมชัด · ideogram + เกลี่ยผิว (แนวนอน 16:9)",
            "คุมท่าทาง/มุมกล้องตามไกด์ · controlnet (16:9)",
        }
        # Prune retired legacy built-ins or system/upstream presets that the user previously deleted
        for existing_key in list(current.keys()):
            ek_low = existing_key.lower()
            if ek_low in retired_builtin_lower:
                del current[existing_key]
                changed = True
                continue
            up_f = str((current.get(existing_key) or {}).get("_upstream_file") or "").strip().lower()
            is_sys = (ek_low in system_keys_lower) or bool(up_f)
            if is_sys and (ek_low in deleted_lower or (up_f and f"upstream:{up_f}" in deleted_lower)):
                del current[existing_key]
                changed = True
            elif ek_low in system_keys_lower and isinstance(current.get(existing_key), dict):
                if not current[existing_key].get("_builtin"):
                    current[existing_key]["_builtin"] = True
                    changed = True
                sys_match = next((v for k, v in system_catalog.items() if k.lower() == ek_low), None)
                if isinstance(sys_match, dict):
                    if "plato_mode" not in current[existing_key] and "ideogram" not in str(current[existing_key].get("checkpoint", "")).lower():
                        current[existing_key]["plato_mode"] = sys_match.get("plato_mode", "auto_plato")
                        changed = True
                    elif (
                        sys_match.get("category") == "ref2va"
                        and not sys_match.get("remake_mode")
                        and sys_match.get("plato_mode") == "full_32b"
                        and current[existing_key].get("plato_mode") != "full_32b"
                    ):
                        current[existing_key]["plato_mode"] = "full_32b"
                        changed = True
                    # Upgrade built-in quality Ref2VA talking presets to proven 90% Thai-clarity recipe
                    # (Base 20 Steps · euler · Shift 12/3 · CFG 1.0 · Spark ON · Full 32B · no Speed LoRA · no LiteCA)
                    if existing_key in {
                        "วิดีโอตัวละครพูดได้ · สมจริง Reels/TikTok (9:16)",
                        "วิดีโอตัวละครพูดได้ · คมชัดสูงระดับ 2K (16:9)",
                        "วิดีโอตัวละครพูดได้ · คมชัด 2K ประหยัดแรม (9:16)",
                        "วิดีโอตัวละครพูดได้ · รายละเอียดสูงสุด 20-Step (16:9)",
                    }:
                        cur_loras = current[existing_key].get("loras") or []
                        has_legacy_speed = any(
                            any(tok in str(r.get("file", "")).lower() for tok in ("pika_h3_flex", "anyflow2"))
                            for r in cur_loras
                            if isinstance(r, dict)
                        )
                        needs_recipe_upgrade = (
                            (has_legacy_speed and int(current[existing_key].get("steps") or 0) <= 6)
                            or float(current[existing_key].get("cfg") or 1.0) > 1.5
                            or str(current[existing_key].get("step_cache") or "").lower() == "liteca"
                        )
                        if needs_recipe_upgrade:
                            current[existing_key]["loras"] = []
                            current[existing_key]["sampler"] = "euler"
                            current[existing_key]["steps"] = 20
                            current[existing_key]["shift"] = "12/3"
                            current[existing_key]["cfg"] = 1.0
                            current[existing_key]["spark"] = True
                            current[existing_key]["step_cache"] = "off"
                            current[existing_key]["plato_mode"] = "full_32b"
                            changed = True

        # Restore any user-created custom presets from %APPDATA%\TelaStudioPro\user_presets.json across fresh zip upgrades
        user_backup = _load_user_custom_presets_backup()
        for u_name, u_data in user_backup.items():
            un_low = u_name.lower()
            if un_low in deleted_lower or un_low in retired_builtin_lower:
                continue
            if not any(k.lower() == un_low for k in current) and isinstance(u_data, dict):
                current[u_name] = u_data
                changed = True

        existing_lower = {k.lower() for k in current}
        added_names: list[str] = []
        for sys_name, sys_data in system_catalog.items():
            sn_low = sys_name.lower()
            if sn_low in deleted_lower or sn_low in existing_lower:
                continue
            current[sys_name] = sys_data
            existing_lower.add(sn_low)
            added_names.append(sys_name)
            changed = True

        if changed:
            save_presets(current)
        else:
            _sync_user_custom_presets_backup(current, deleted_lower=deleted_lower)
        return current, added_names


def load_presets() -> dict:
    presets, _ = sync_presets_catalog()
    return presets


def _load_user_custom_presets_backup() -> dict:
    p = _resolve_user_profile_dir() / "user_presets.json"
    if p.is_file():
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return raw
        except Exception:
            pass
    return {}


def _sync_user_custom_presets_backup(all_presets: dict, *, deleted_lower: set[str] | None = None) -> None:
    try:
        prof_dir = _resolve_user_profile_dir()
        prof_dir.mkdir(parents=True, exist_ok=True)
        target = prof_dir / "user_presets.json"
        del_set = deleted_lower if deleted_lower is not None else {
            x.lower() for x in _normalize_deleted_presets_list(_load_user_profile().get("deleted_presets"))
        }
        builtin_low = {k.lower() for k in DEFAULT_PRESETS}
        prev_backup = _load_user_custom_presets_backup()
        merged_custom: dict = {
            k: v for k, v in prev_backup.items() if isinstance(v, dict) and k.lower() not in del_set
        }
        for k, v in (all_presets or {}).items():
            if not isinstance(v, dict):
                continue
            if k.lower() in del_set:
                merged_custom.pop(k, None)
                continue
            if k.lower() in builtin_low or v.get("_upstream_file"):
                continue
            merged_custom[k] = v
        tmp_p = target.with_suffix(".json.tmp")
        tmp_p.write_text(json.dumps(merged_custom, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_p.replace(target)
    except Exception:
        pass


def save_presets(data: dict) -> None:
    with PRESETS_LOCK:
        tmp_p = PRESETS_FILE.with_suffix(".json.tmp")
        tmp_p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_p.replace(PRESETS_FILE)
        _sync_user_custom_presets_backup(data)


def _normalize_comfy_models_dir(raw_str: str) -> Path:
    s = (raw_str or "").strip().strip('"')
    p = Path(s) if s else DEFAULT_COMFY_MODELS
    if (
        p.is_dir()
        and (p / "models").is_dir()
        and not any((p / sub).is_dir() for sub in ("diffusion_models", "loras", "vae", "text_encoders"))
    ):
        return p / "models"
    return p


DEFAULT_ASPECT_BUTTONS = [
    {"ratio": "9:16", "name": "Portrait"},
    {"ratio": "16:9", "name": "Landscape"},
    {"ratio": "21:9", "name": "Ultrawide"},
]


def _format_ratio_num(v: float) -> str:
    if abs(v - round(v)) < 1e-4:
        return str(int(round(v)))
    return f"{v:.2f}".rstrip("0").rstrip(".")


def normalize_aspect_buttons_list(raw_list) -> list[dict]:
    if not isinstance(raw_list, list):
        return [dict(x) for x in DEFAULT_ASPECT_BUTTONS]
    cleaned: list[dict] = []
    seen: set[str] = set()
    for item in raw_list:
        if isinstance(item, dict):
            raw_ratio = str(item.get("ratio") or "").strip()
            raw_name = str(item.get("name") or "").strip()
        elif isinstance(item, str):
            raw_ratio = item.strip()
            raw_name = ""
        else:
            continue
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[:/xX]\s*(\d+(?:\.\d+)?)\s*$", raw_ratio)
        if not m:
            continue
        w_f = float(m.group(1))
        h_f = float(m.group(2))
        if w_f <= 0 or h_f <= 0:
            continue
        val = w_f / h_f
        if val < 0.15 or val > 7.0:
            continue
        norm_ratio = f"{_format_ratio_num(w_f)}:{_format_ratio_num(h_f)}"
        if norm_ratio in seen:
            continue
        seen.add(norm_ratio)
        if not raw_name:
            if abs(val - 1.0) < 0.04:
                raw_name = "Square"
            elif val >= 2.1:
                raw_name = "Ultrawide"
            elif val > 1.0:
                raw_name = "Landscape"
            else:
                raw_name = "Portrait"
        cleaned.append({"ratio": norm_ratio, "name": raw_name[:20]})
        if len(cleaned) >= 12:
            break
    return cleaned if cleaned else [dict(x) for x in DEFAULT_ASPECT_BUTTONS]


def normalize_font_scale(val: object) -> float:
    try:
        f = float(val)
        if 0.70 <= f <= 1.65:
            return round(f, 3)
        if 70.0 <= f <= 165.0:
            return round(f / 100.0, 3)
    except Exception:
        pass
    return 1.0


_PRO_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
_PRO_HMAC_SECRET = b"KhumsubReel::TelaStudioPro::PerMachineUnlock::2026::7f9c4e1a8b3d6052"


def _expected_local_pro_token() -> str:
    tag = _local_machine_tag()
    return hashlib.sha256(f"TELA_STUDIO_PRO_MACHINE_V1::{tag}".encode("utf-8")).hexdigest()[:32]


def get_pro_machine_id() -> str:
    """Short 6-char unambiguous Machine ID (XXX-XXX) unique to this PC/user."""
    raw = hashlib.sha256(f"TELA_MACHINE_ID_V2::{_local_machine_tag()}".encode("utf-8")).digest()
    chars = "".join(_PRO_CODE_ALPHABET[raw[i] & 31] for i in range(6))
    return f"{chars[:3]}-{chars[3:]}"


def _derive_pro_unlock_code_for_machine(machine_id: str) -> str:
    """Deterministic 8-char per-machine unlock code (XXXX-XXXX) via HMAC-SHA256."""
    norm_id = re.sub(r"[^A-Z0-9]", "", str(machine_id or "").upper())
    mac = hmac.new(_PRO_HMAC_SECRET, norm_id.encode("utf-8"), hashlib.sha256).digest()
    chars = "".join(_PRO_CODE_ALPHABET[mac[i] & 31] for i in range(8))
    return f"{chars[:4]}-{chars[4:]}"


def verify_pro_unlock_code(raw_code: object) -> bool:
    s = str(raw_code or "").strip().upper()
    s = re.sub(r"[^A-Z0-9]", "", s)
    if not s or len(s) > 32:
        return False
    expected = _derive_pro_unlock_code_for_machine(get_pro_machine_id()).replace("-", "")
    return hmac.compare_digest(s, expected)


def is_pro_unlocked(cfg: dict | None = None) -> bool:
    exp = _expected_local_pro_token()
    if isinstance(cfg, dict) and str(cfg.get("pro_unlock_token") or "") == exp:
        return True
    try:
        prof = _load_user_profile()
        if str(prof.get("pro_unlock_token") or "") == exp:
            return True
    except Exception:
        pass
    if cfg is None and SETTINGS_FILE.is_file():
        try:
            raw = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if str(raw.get("pro_unlock_token") or "") == exp:
                return True
        except Exception:
            pass
    return False


VALID_WARM_MODES = {"auto", "off", "on"}


def normalize_warm_engine_mode(val: object, legacy_default: object = False) -> str:
    s = str(val or "").strip().lower()
    if s in VALID_WARM_MODES:
        return s
    return "on" if bool(legacy_default) else "auto"


def get_default_system_settings() -> dict:
    return {
        "comfy_models_dir": str(DEFAULT_COMFY_MODELS),
        "tela_models_dir": str(DEFAULT_TELA_MODELS),
        "output_dir": str(DEFAULT_OUTPUT_DIR),
        "skills_dir": str(DEFAULT_SKILLS_DIR),
        "comfy_api_url": DEFAULT_COMFY_API_URL,
        "auto_free_comfy_vram": True,
        "warm_engine_mode": "auto",
        "warm_engine_default": False,
        "vram_limit": "auto",
        "lora_dirs": [str(DEFAULT_COMFY_MODELS / "loras"), str(DEFAULT_TELA_MODELS / "loras")],
        "aspect_buttons": [dict(x) for x in DEFAULT_ASPECT_BUTTONS],
        "gemini_api_key": "",
        "gemini_model": h3_compiler.DEFAULT_GEMINI_MODEL,
        "hf_token": "",
        "ui_language": "en",
        "ui_theme": "",
        "ui_font_scale": 1.0,
        "show_hover_tips": True,
        "comfy_setup_mode": "",
        "hide_welcome_splash": False,
        "download_profile": "",
        "selected_optional_downloads": [],
        "workspace_prefs": {},
        "deleted_presets": [],
        "pro_unlock_token": "",
    }


def resolve_effective_gemini_key(cfg: dict | None = None) -> str:
    s = cfg if isinstance(cfg, dict) else load_settings()
    k = str(s.get("gemini_api_key") or "").strip()
    if k:
        return k
    return str(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()


def resolve_effective_hf_token(cfg: dict | None = None) -> str:
    s = cfg if isinstance(cfg, dict) else load_settings()
    k = str(s.get("hf_token") or "").strip()
    if k:
        return k
    return str(os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN") or "").strip()


def resolve_active_ai_config(cfg: dict | None = None) -> dict:
    s = cfg if isinstance(cfg, dict) else load_settings()
    prov = str(s.get("ai_provider") or "gemini").strip().lower()
    if prov not in h3_compiler.AI_PROVIDER_PRESETS:
        prov = "gemini"
    preset = h3_compiler.AI_PROVIDER_PRESETS[prov]
    if prov == "gemini":
        key = resolve_effective_gemini_key(s)
        model = str(s.get("gemini_model") or h3_compiler.DEFAULT_GEMINI_MODEL).strip() or h3_compiler.DEFAULT_GEMINI_MODEL
        return {"provider": "gemini", "api_key": key, "model": model, "base_url": "", "ready": bool(key)}
    key = str(s.get("openai_api_key") or "").strip()
    base_url = str(s.get("openai_base_url") or preset["base_url"]).strip().rstrip("/") or preset["base_url"]
    model = str(s.get("openai_model") or preset["default_model"]).strip() or preset["default_model"]
    return {
        "provider": prov,
        "api_key": key,
        "model": model,
        "base_url": base_url,
        "ready": bool(key) or not preset.get("requires_key", True),
    }


def public_system_settings(cfg: dict | None = None) -> dict:
    s = dict(cfg if isinstance(cfg, dict) else load_settings())
    pro_ok = is_pro_unlocked(s)
    s.pop("_machine_tag", None)
    s.pop("deleted_presets", None)
    s.pop("pro_unlock_token", None)
    s["pro_unlocked"] = pro_ok
    s["pro_machine_id"] = get_pro_machine_id()
    eff_key = resolve_effective_gemini_key(s)
    eff_hf = resolve_effective_hf_token(s)
    raw_oa_key = str(s.get("openai_api_key") or "").strip()
    active_ai = resolve_active_ai_config(s)
    s["gemini_api_key"] = ""
    s["has_gemini_api_key"] = bool(eff_key)
    s["gemini_key_masked"] = h3_compiler.mask_api_key(eff_key)
    s["ai_provider"] = active_ai["provider"]
    s["openai_api_key"] = ""
    s["has_openai_api_key"] = bool(raw_oa_key)
    s["openai_key_masked"] = h3_compiler.mask_api_key(raw_oa_key)
    s["openai_base_url"] = str(s.get("openai_base_url") or "").strip()
    s["openai_model"] = str(s.get("openai_model") or "").strip()
    s["has_active_ai_key"] = bool(active_ai["ready"])
    s["ai_provider_presets"] = h3_compiler.AI_PROVIDER_PRESETS
    s["hf_token"] = ""
    s["has_hf_token"] = bool(eff_hf)
    s["hf_token_masked"] = h3_compiler.mask_api_key(eff_hf)
    s["gemini_model"] = str(s.get("gemini_model") or h3_compiler.DEFAULT_GEMINI_MODEL).strip() or h3_compiler.DEFAULT_GEMINI_MODEL
    s["vram_limit"] = normalize_vram_budget_spec(s.get("vram_limit"))
    s["resolved_vram_budget"] = resolve_effective_vram_budget("auto", s)
    s["gpu_vram_total_mb"] = detect_gpu_total_vram_mb()
    s["ui_language"] = normalize_ui_language(s.get("ui_language"), "en")
    raw_layout = str(s.get("ui_layout_mode") or "").strip().lower()
    s["ui_layout_mode"] = "pro" if raw_layout == "pro" else "simple"
    raw_th = str(s.get("ui_theme") or "").strip().lower()
    if raw_th == "comfort":
        raw_th = "dark"
    s["ui_theme"] = raw_th if raw_th in {"dark", "light"} else ""
    s["ui_font_scale"] = normalize_font_scale(s.get("ui_font_scale", 1.0))
    s["show_hover_tips"] = bool(s.get("show_hover_tips", True))
    raw_cm_mode = str(s.get("comfy_setup_mode") or "").strip().lower()
    s["comfy_setup_mode"] = raw_cm_mode if raw_cm_mode in {"comfy", "standalone"} else ""
    s["hide_welcome_splash"] = bool(s.get("hide_welcome_splash", False))
    raw_dlp = str(s.get("download_profile") or "").strip().lower()
    s["download_profile"] = raw_dlp if raw_dlp in {"int4", "nvfp4", "int8"} else ""
    s["selected_optional_downloads"] = _normalize_optional_dl_ids(s.get("selected_optional_downloads"))
    s["workspace_prefs"] = _sanitize_workspace_prefs(s.get("workspace_prefs"))
    s["admin_dev_locked"] = is_admin_dev_workspace()
    return s


def _normalize_optional_dl_ids(raw_val) -> list[str]:
    if not isinstance(raw_val, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for item in raw_val:
        s = str(item or "").strip()
        if s and len(s) <= 80 and s not in seen:
            seen.add(s)
            out.append(s)
    return out[:30]


WORKSPACE_PREF_ALLOWED_KEYS = {
    "tab",
    "image_engine",
    "snapback",
    "checkpoint",
    "quant_preset",
    "loras",
    "refmods",
    "preset_name",
    "aspect",
    "render_stages",
    "native_upscaler",
    "size",
    "stage1_mp",
    "stage2_mp",
    "stage1_scheduler",
    "stage2_sigmas",
    "duration_s",
    "audio_mode",
    "audio_lock_range",
    "spark",
    "sampler",
    "cfg",
    "steps",
    "shift",
    "seed_locked",
    "seed",
    "live_preview",
    "ref_cache",
    "step_cache",
    "spectral",
    "vram_budget",
    "ram_budget",
    "window_blend",
    "swiglu_quant",
    "crf",
    "pix_fmt",
    "cuda_graph",
    "video_codec",
    "vae_video_dec",
    "text_quant",
    "guidance",
    "slg",
    "plato_mode",
    "last_sys_tab",
    "quant_fmt",
}


def _sanitize_workspace_prefs(raw_val) -> dict:
    if not isinstance(raw_val, dict):
        return {}
    clean: dict = {}
    for k, v in raw_val.items():
        if k not in WORKSPACE_PREF_ALLOWED_KEYS:
            continue
        if isinstance(v, (bool, int, float)) or v is None:
            clean[k] = v
        elif isinstance(v, str):
            clean[k] = v[:400]
        elif k in {"loras", "refmods"} and isinstance(v, list):
            rows = []
            for row in v[:16]:
                if isinstance(row, dict):
                    rows.append({str(rk)[:40]: rv for rk, rv in row.items() if isinstance(rv, (str, int, float, bool))})
            clean[k] = rows
    return clean


SETTINGS_LOCK = threading.RLock()
USER_PROFILE_DIR = _resolve_user_profile_dir()
USER_PROFILE_FILE = USER_PROFILE_DIR / "user_profile.json"
VALID_UI_THEMES = {"dark", "light"}
VALID_UI_LANGUAGES = {"en", "th"}


def normalize_ui_language(raw: object, default: str = "en") -> str:
    code = str(raw or "").strip().lower()
    if code in VALID_UI_LANGUAGES:
        return code
    if "-" in code or "_" in code:
        base = re.split(r"[-_]", code, maxsplit=1)[0]
        if base in VALID_UI_LANGUAGES:
            return base
    return default


def _local_machine_tag() -> str:
    ident = f"{os.environ.get('COMPUTERNAME', '')}|{os.environ.get('USERNAME', '')}|{USER_PROFILE_DIR}"
    return hashlib.sha1(ident.encode("utf-8", errors="replace")).hexdigest()[:12]


def _load_user_profile() -> dict:
    if USER_PROFILE_FILE.is_file():
        try:
            data = json.loads(USER_PROFILE_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def _sync_user_profile(data: dict, *, explicit_clear_key: bool = False, explicit_clear_hf: bool = False) -> None:
    try:
        USER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        prev = _load_user_profile()
        gem_key = str(data.get("gemini_api_key") or "").strip()
        if explicit_clear_key:
            eff_key = ""
            cleared_flag = True
        elif gem_key:
            eff_key = gem_key
            cleared_flag = False
        else:
            eff_key = str(prev.get("gemini_api_key") or "").strip()
            cleared_flag = bool(prev.get("key_explicitly_cleared", False))

        hf_tok = str(data.get("hf_token") or "").strip()
        if explicit_clear_hf:
            eff_hf = ""
            hf_cleared = True
        elif hf_tok:
            eff_hf = hf_tok
            hf_cleared = False
        else:
            eff_hf = str(prev.get("hf_token") or "").strip()
            hf_cleared = bool(prev.get("hf_explicitly_cleared", False))

        cand_theme = str(data.get("ui_theme") or "").strip().lower()
        prev_theme = str(prev.get("ui_theme") or "").strip().lower()
        eff_theme = cand_theme if cand_theme in VALID_UI_THEMES else (prev_theme if prev_theme in VALID_UI_THEMES else "")

        cand_cm_mode = str(data.get("comfy_setup_mode") or prev.get("comfy_setup_mode") or "").strip().lower()
        eff_cm_mode = cand_cm_mode if cand_cm_mode in {"comfy", "standalone"} else ""

        cand_dlp = str(data.get("download_profile") or prev.get("download_profile") or "").strip().lower()
        eff_dlp = cand_dlp if cand_dlp in {"int4", "nvfp4", "int8"} else ""

        raw_del_presets = data.get("deleted_presets") if "deleted_presets" in data else prev.get("deleted_presets")
        eff_del_presets = _normalize_deleted_presets_list(raw_del_presets)

        raw_opt_dl = (
            data.get("selected_optional_downloads")
            if "selected_optional_downloads" in data
            else prev.get("selected_optional_downloads")
        )
        eff_opt_dl = _normalize_optional_dl_ids(raw_opt_dl)

        prev_ws = _sanitize_workspace_prefs(prev.get("workspace_prefs"))
        new_ws = _sanitize_workspace_prefs(data.get("workspace_prefs")) if "workspace_prefs" in data else {}
        eff_ws = {**prev_ws, **new_ws} if new_ws else prev_ws

        eff_aspects = (
            normalize_aspect_buttons_list(data.get("aspect_buttons"))
            if "aspect_buttons" in data and data.get("aspect_buttons")
            else normalize_aspect_buttons_list(prev.get("aspect_buttons"))
        )

        # Remember custom external folders (when pointing outside default portable directory) across future zip updates
        def _custom_dir_or_prev(key: str, default_path: Path) -> str:
            val_s = str(data.get(key) or "").strip()
            if val_s:
                try:
                    if Path(val_s).resolve() != default_path.resolve():
                        return val_s
                    return ""
                except Exception:
                    return val_s
            return str(prev.get(f"{key}_custom") or "")

        default_lora_set = {
            str((DEFAULT_COMFY_MODELS / "loras")).lower(),
            str((DEFAULT_TELA_MODELS / "loras")).lower(),
        }
        cur_cm_s = str(data.get("comfy_models_dir") or prev.get("comfy_models_dir") or "").strip()
        if cur_cm_s:
            default_lora_set.add(str(Path(cur_cm_s) / "loras").lower())
        if "lora_dirs" in data and isinstance(data.get("lora_dirs"), list):
            extra_loras = [
                str(Path(str(x).strip()))
                for x in data["lora_dirs"]
                if str(x).strip() and str(Path(str(x).strip())).lower() not in default_lora_set
            ]
        else:
            extra_loras = [str(x) for x in (prev.get("extra_lora_dirs") or []) if str(x).strip()]

        prof = {
            "gemini_api_key": eff_key,
            "key_explicitly_cleared": cleared_flag,
            "hf_token": eff_hf,
            "hf_explicitly_cleared": hf_cleared,
            "gemini_model": str(data.get("gemini_model") or prev.get("gemini_model") or h3_compiler.DEFAULT_GEMINI_MODEL).strip(),
            "vram_limit": normalize_vram_budget_spec(data.get("vram_limit") or prev.get("vram_limit")),
            "ui_language": normalize_ui_language(data.get("ui_language") or prev.get("ui_language"), "en"),
            "ui_theme": eff_theme,
            "ui_font_scale": normalize_font_scale(data.get("ui_font_scale", prev.get("ui_font_scale", 1.0))),
            "show_hover_tips": bool(data.get("show_hover_tips", prev.get("show_hover_tips", True))),
            "comfy_setup_mode": eff_cm_mode,
            "hide_welcome_splash": bool(data.get("hide_welcome_splash", prev.get("hide_welcome_splash", False))),
            "download_profile": eff_dlp,
            "selected_optional_downloads": eff_opt_dl,
            "workspace_prefs": eff_ws,
            "aspect_buttons": eff_aspects,
            "deleted_presets": eff_del_presets,
            "auto_free_comfy_vram": bool(data.get("auto_free_comfy_vram", prev.get("auto_free_comfy_vram", True))),
            "warm_engine_mode": normalize_warm_engine_mode(
                data.get("warm_engine_mode", prev.get("warm_engine_mode")),
                data.get("warm_engine_default", prev.get("warm_engine_default", False)),
            ),
            "warm_engine_default": bool(data.get("warm_engine_default", prev.get("warm_engine_default", False))),
            "comfy_api_url": str(data.get("comfy_api_url") or prev.get("comfy_api_url") or DEFAULT_COMFY_API_URL).strip(),
            "comfy_models_dir": str(data.get("comfy_models_dir") or prev.get("comfy_models_dir") or ""),
            "tela_models_dir_custom": _custom_dir_or_prev("tela_models_dir", DEFAULT_TELA_MODELS),
            "output_dir_custom": _custom_dir_or_prev("output_dir", DEFAULT_OUTPUT_DIR),
            "skills_dir_custom": _custom_dir_or_prev("skills_dir", DEFAULT_SKILLS_DIR),
            "extra_lora_dirs": extra_loras,
            "pro_unlock_token": str(data.get("pro_unlock_token") or prev.get("pro_unlock_token") or ""),
            "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        }
        tmp_p = USER_PROFILE_FILE.with_suffix(".json.tmp")
        tmp_p.write_text(json.dumps(prof, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_p.replace(USER_PROFILE_FILE)
    except Exception:
        pass


def load_settings() -> dict:
    with SETTINGS_LOCK:
        defaults = get_default_system_settings()
        prof = _load_user_profile()
        prof_key = "" if prof.get("key_explicitly_cleared") else str(prof.get("gemini_api_key") or "").strip()
        prof_hf = "" if prof.get("hf_explicitly_cleared") else str(prof.get("hf_token") or "").strip()
        prof_theme_raw = str(prof.get("ui_theme") or "").strip().lower()
        prof_theme = prof_theme_raw if prof_theme_raw in VALID_UI_THEMES else ""
        prof_lang = normalize_ui_language(prof.get("ui_language"), "")
        local_tag = _local_machine_tag()

        if SETTINGS_FILE.is_file():
            try:
                raw = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                is_foreign = str(raw.get("_machine_tag") or "") != local_tag
                restored_from_profile = False

                comfy_p = _normalize_comfy_models_dir(raw.get("comfy_models_dir") or defaults["comfy_models_dir"])
                if is_foreign and prof.get("comfy_models_dir") and Path(str(prof["comfy_models_dir"])).is_dir():
                    comfy_p = _normalize_comfy_models_dir(str(prof["comfy_models_dir"]))
                    restored_from_profile = True
                tela_s = str(raw.get("tela_models_dir") or "").strip().strip('"')
                tela_p = Path(tela_s) if tela_s else DEFAULT_TELA_MODELS
                if is_foreign and prof.get("tela_models_dir_custom") and Path(str(prof["tela_models_dir_custom"])).is_dir():
                    tela_p = Path(str(prof["tela_models_dir_custom"]))
                out_s = str(raw.get("output_dir") or "").strip().strip('"')
                out_p = Path(out_s) if out_s else DEFAULT_OUTPUT_DIR
                if is_foreign and prof.get("output_dir_custom") and Path(str(prof["output_dir_custom"])).is_dir():
                    out_p = Path(str(prof["output_dir_custom"]))
                sk_s = str(raw.get("skills_dir") or "").strip().strip('"')
                sk_p = Path(sk_s) if sk_s else DEFAULT_SKILLS_DIR
                if is_foreign and prof.get("skills_dir_custom") and Path(str(prof["skills_dir_custom"])).is_dir():
                    sk_p = Path(str(prof["skills_dir_custom"]))
                api_url = str(
                    (prof.get("comfy_api_url") if is_foreign and prof.get("comfy_api_url") else raw.get("comfy_api_url"))
                    or DEFAULT_COMFY_API_URL
                ).strip() or DEFAULT_COMFY_API_URL
                auto_free = bool(
                    prof.get("auto_free_comfy_vram", True)
                    if is_foreign and "auto_free_comfy_vram" in prof
                    else raw.get("auto_free_comfy_vram", True)
                )
                warm_def = bool(
                    prof.get("warm_engine_default", False)
                    if is_foreign and "warm_engine_default" in prof
                    else raw.get("warm_engine_default", False)
                )
                raw_warm_mode = (
                    prof.get("warm_engine_mode")
                    if is_foreign and prof.get("warm_engine_mode")
                    else raw.get("warm_engine_mode")
                )
                warm_mode = normalize_warm_engine_mode(raw_warm_mode, warm_def)
                warm_def = warm_mode == "on"

                raw_vram = raw.get("vram_limit")
                prof_vram = normalize_vram_budget_spec(prof.get("vram_limit"))
                if is_foreign and prof_vram != "auto":
                    vram_lim = prof_vram
                    restored_from_profile = True
                else:
                    vram_lim = normalize_vram_budget_spec(raw_vram if raw_vram is not None else prof_vram)

                dirs = [str(Path(str(p).strip().strip('"'))) for p in (raw.get("lora_dirs") or []) if p and str(p).strip()]
                tela_loras_str = str(tela_p / "loras")
                if not dirs:
                    dirs = [str(comfy_p / "loras"), tela_loras_str]
                elif all(d.lower() != tela_loras_str.lower() for d in dirs):
                    dirs.append(tela_loras_str)
                if is_foreign and isinstance(prof.get("extra_lora_dirs"), list):
                    for ex_d in prof["extra_lora_dirs"]:
                        ex_s = str(ex_d or "").strip()
                        if ex_s and Path(ex_s).is_dir() and all(d.lower() != ex_s.lower() for d in dirs):
                            dirs.append(ex_s)
                aspect_btns = normalize_aspect_buttons_list(
                    prof.get("aspect_buttons")
                    if is_foreign and prof.get("aspect_buttons")
                    else (raw.get("aspect_buttons") or prof.get("aspect_buttons"))
                )

                gem_key = str(raw.get("gemini_api_key") or "").strip()
                if (not gem_key or is_foreign) and prof_key:
                    if gem_key != prof_key:
                        gem_key = prof_key
                        restored_from_profile = True

                hf_tok = str(raw.get("hf_token") or "").strip()
                if (not hf_tok or is_foreign) and prof_hf:
                    if hf_tok != prof_hf:
                        hf_tok = prof_hf
                        restored_from_profile = True

                gem_model = (
                    str(
                        (prof.get("gemini_model") if is_foreign and prof.get("gemini_model") else raw.get("gemini_model"))
                        or prof.get("gemini_model")
                        or h3_compiler.DEFAULT_GEMINI_MODEL
                    ).strip()
                    or h3_compiler.DEFAULT_GEMINI_MODEL
                )

                raw_lang = normalize_ui_language(raw.get("ui_language"), "en")
                if is_foreign and prof_lang:
                    ui_lang = prof_lang
                    if ui_lang != raw_lang:
                        restored_from_profile = True
                else:
                    ui_lang = raw_lang

                raw_theme_s = str(raw.get("ui_theme") or "").strip().lower()
                raw_theme = raw_theme_s if raw_theme_s in VALID_UI_THEMES else ""
                if (is_foreign or not raw_theme) and prof_theme:
                    ui_theme = prof_theme
                    if ui_theme != raw_theme:
                        restored_from_profile = True
                else:
                    ui_theme = raw_theme

                if is_foreign and "ui_font_scale" in prof:
                    ui_font_scale = normalize_font_scale(prof.get("ui_font_scale"))
                else:
                    ui_font_scale = normalize_font_scale(raw.get("ui_font_scale", prof.get("ui_font_scale", 1.0)))

                show_hover_tips = bool(
                    prof.get("show_hover_tips", True)
                    if is_foreign and "show_hover_tips" in prof
                    else raw.get("show_hover_tips", prof.get("show_hover_tips", True))
                )

                raw_cm_mode = str(
                    (prof.get("comfy_setup_mode") if is_foreign and prof.get("comfy_setup_mode") else raw.get("comfy_setup_mode"))
                    or prof.get("comfy_setup_mode")
                    or ""
                ).strip().lower()
                comfy_setup_mode = raw_cm_mode if raw_cm_mode in {"comfy", "standalone"} else ""

                hide_splash = bool(
                    prof.get("hide_welcome_splash", False)
                    if is_foreign and "hide_welcome_splash" in prof
                    else raw.get("hide_welcome_splash", prof.get("hide_welcome_splash", False))
                )

                raw_dlp = str(
                    (prof.get("download_profile") if is_foreign and prof.get("download_profile") else raw.get("download_profile"))
                    or prof.get("download_profile")
                    or ""
                ).strip().lower()
                download_profile = raw_dlp if raw_dlp in {"int4_plato", "int4", "nvfp4", "int8"} else ""

                if is_foreign and "deleted_presets" in prof:
                    deleted_presets = _normalize_deleted_presets_list(prof.get("deleted_presets"))
                elif "deleted_presets" in raw:
                    deleted_presets = _normalize_deleted_presets_list(raw.get("deleted_presets"))
                else:
                    deleted_presets = _normalize_deleted_presets_list(prof.get("deleted_presets"))

                if is_foreign and "selected_optional_downloads" in prof:
                    selected_opt_dl = _normalize_optional_dl_ids(prof.get("selected_optional_downloads"))
                elif "selected_optional_downloads" in raw:
                    selected_opt_dl = _normalize_optional_dl_ids(raw.get("selected_optional_downloads"))
                else:
                    selected_opt_dl = _normalize_optional_dl_ids(prof.get("selected_optional_downloads"))

                if is_foreign and isinstance(prof.get("workspace_prefs"), dict):
                    workspace_prefs = _sanitize_workspace_prefs(prof.get("workspace_prefs"))
                elif isinstance(raw.get("workspace_prefs"), dict) and raw.get("workspace_prefs"):
                    workspace_prefs = _sanitize_workspace_prefs(raw.get("workspace_prefs"))
                else:
                    workspace_prefs = _sanitize_workspace_prefs(prof.get("workspace_prefs"))

                if is_foreign and prof:
                    restored_from_profile = True

                exp_pro_tok = _expected_local_pro_token()
                pro_tok = ""
                if str(prof.get("pro_unlock_token") or "") == exp_pro_tok:
                    pro_tok = exp_pro_tok
                elif not is_foreign and str(raw.get("pro_unlock_token") or "") == exp_pro_tok:
                    pro_tok = exp_pro_tok

                loaded = {
                    "comfy_models_dir": str(comfy_p),
                    "tela_models_dir": str(tela_p),
                    "output_dir": str(out_p),
                    "skills_dir": str(sk_p),
                    "comfy_api_url": api_url,
                    "auto_free_comfy_vram": auto_free,
                    "warm_engine_mode": warm_mode,
                    "warm_engine_default": warm_def,
                    "vram_limit": vram_lim,
                    "lora_dirs": dirs,
                    "aspect_buttons": aspect_btns,
                    "gemini_api_key": gem_key,
                    "gemini_model": gem_model,
                    "hf_token": hf_tok,
                    "ui_language": ui_lang,
                    "ui_theme": ui_theme,
                    "ui_font_scale": ui_font_scale,
                    "show_hover_tips": show_hover_tips,
                    "comfy_setup_mode": comfy_setup_mode,
                    "hide_welcome_splash": hide_splash,
                    "download_profile": download_profile,
                    "selected_optional_downloads": selected_opt_dl,
                    "workspace_prefs": workspace_prefs,
                    "deleted_presets": deleted_presets,
                    "pro_unlock_token": pro_tok,
                }
                if restored_from_profile:
                    save_settings(loaded)
                elif (gem_key and prof.get("gemini_api_key") != gem_key) or (ui_theme and prof_theme != ui_theme):
                    _sync_user_profile(loaded)
                return loaded
            except Exception:
                pass

        if prof_key:
            defaults["gemini_api_key"] = prof_key
        if prof_hf:
            defaults["hf_token"] = prof_hf
        if prof.get("gemini_model"):
            defaults["gemini_model"] = str(prof["gemini_model"]).strip() or defaults["gemini_model"]
        if prof.get("vram_limit"):
            defaults["vram_limit"] = normalize_vram_budget_spec(prof.get("vram_limit"))
        if prof_lang:
            defaults["ui_language"] = prof_lang
        if prof_theme:
            defaults["ui_theme"] = prof_theme
        if "ui_font_scale" in prof:
            defaults["ui_font_scale"] = normalize_font_scale(prof.get("ui_font_scale"))
        if "show_hover_tips" in prof:
            defaults["show_hover_tips"] = bool(prof.get("show_hover_tips"))
        if str(prof.get("comfy_setup_mode") or "").lower() in {"comfy", "standalone"}:
            defaults["comfy_setup_mode"] = str(prof.get("comfy_setup_mode")).lower()
        if "hide_welcome_splash" in prof:
            defaults["hide_welcome_splash"] = bool(prof.get("hide_welcome_splash"))
        if str(prof.get("download_profile") or "").lower() in {"int4_plato", "int4", "nvfp4", "int8"}:
            defaults["download_profile"] = str(prof.get("download_profile")).lower()
        if "deleted_presets" in prof:
            defaults["deleted_presets"] = _normalize_deleted_presets_list(prof.get("deleted_presets"))
        if "selected_optional_downloads" in prof:
            defaults["selected_optional_downloads"] = _normalize_optional_dl_ids(prof.get("selected_optional_downloads"))
        if "workspace_prefs" in prof:
            defaults["workspace_prefs"] = _sanitize_workspace_prefs(prof.get("workspace_prefs"))
        if prof.get("aspect_buttons"):
            defaults["aspect_buttons"] = normalize_aspect_buttons_list(prof.get("aspect_buttons"))
        if "auto_free_comfy_vram" in prof:
            defaults["auto_free_comfy_vram"] = bool(prof.get("auto_free_comfy_vram"))
        if "warm_engine_mode" in prof or "warm_engine_default" in prof:
            defaults["warm_engine_mode"] = normalize_warm_engine_mode(
                prof.get("warm_engine_mode"), prof.get("warm_engine_default", False)
            )
            defaults["warm_engine_default"] = defaults["warm_engine_mode"] == "on"
        if prof.get("comfy_api_url"):
            defaults["comfy_api_url"] = str(prof["comfy_api_url"]).strip() or DEFAULT_COMFY_API_URL
        prof_cm = str(prof.get("comfy_models_dir") or "").strip()
        if prof_cm and Path(prof_cm).is_dir():
            norm_cm = _normalize_comfy_models_dir(prof_cm)
            defaults["comfy_models_dir"] = str(norm_cm)
            defaults["lora_dirs"] = [str(norm_cm / "loras"), str(DEFAULT_TELA_MODELS / "loras")]
        if prof.get("tela_models_dir_custom") and Path(str(prof["tela_models_dir_custom"])).is_dir():
            defaults["tela_models_dir"] = str(Path(str(prof["tela_models_dir_custom"])))
        if prof.get("output_dir_custom") and Path(str(prof["output_dir_custom"])).is_dir():
            defaults["output_dir"] = str(Path(str(prof["output_dir_custom"])))
        if prof.get("skills_dir_custom") and Path(str(prof["skills_dir_custom"])).is_dir():
            defaults["skills_dir"] = str(Path(str(prof["skills_dir_custom"])))
        if isinstance(prof.get("extra_lora_dirs"), list):
            for ex_d in prof["extra_lora_dirs"]:
                ex_s = str(ex_d or "").strip()
                if ex_s and Path(ex_s).is_dir() and all(d.lower() != ex_s.lower() for d in defaults["lora_dirs"]):
                    defaults["lora_dirs"].append(ex_s)
        if str(prof.get("pro_unlock_token") or "") == _expected_local_pro_token():
            defaults["pro_unlock_token"] = _expected_local_pro_token()
        save_settings(defaults)
        return defaults


def save_settings(data: dict, *, explicit_clear_key: bool = False, explicit_clear_hf: bool = False) -> None:
    with SETTINGS_LOCK:
        to_write = dict(data)
        to_write["_machine_tag"] = _local_machine_tag()
        tmp_path = SETTINGS_FILE.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(to_write, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_path.replace(SETTINGS_FILE)
        _sync_user_profile(data, explicit_clear_key=explicit_clear_key, explicit_clear_hf=explicit_clear_hf)


def _migrate_and_clean_output_dir(out_dir: Path) -> None:
    """Keep outputs/ strictly limited to user media renders by moving internal files to studio/_runtime/."""
    try:
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        legacy_idx = out_dir / "_metadata_index.json"
        if legacy_idx.is_file():
            dst_idx = RUNTIME_DIR / "_metadata_index.json"
            if dst_idx.is_file():
                try:
                    old_d = json.loads(legacy_idx.read_text(encoding="utf-8"))
                    cur_d = json.loads(dst_idx.read_text(encoding="utf-8"))
                    if isinstance(old_d, dict) and isinstance(cur_d, dict):
                        merged = {**old_d, **cur_d}
                        dst_idx.write_text(json.dumps(merged, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
                except Exception:
                    pass
                legacy_idx.unlink(missing_ok=True)
            else:
                shutil.move(str(legacy_idx), str(dst_idx))

        for scratch_name in ("_last_2stage_job.json", "_last_prompt.txt", "_last_prompt_neg.txt", "_last_storyboard.json"):
            p = out_dir / scratch_name
            if p.is_file():
                p.unlink(missing_ok=True)

        legacy_up = out_dir / "_uploads"
        if legacy_up.is_dir():
            for item in legacy_up.iterdir():
                if item.is_file():
                    target_item = UPLOAD_DIR / item.name
                    if not target_item.exists():
                        shutil.move(str(item), str(target_item))
                    else:
                        item.unlink(missing_ok=True)
            try:
                legacy_up.rmdir()
            except Exception:
                pass
    except Exception:
        pass


def apply_runtime_settings(settings: dict | None = None) -> dict:
    global COMFY_MODELS, TELA_MODELS, OUTPUT_DIR, UPLOAD_DIR, TELA_SKILLS_DIR, DEFAULT_LORA_DIRS
    cfg = settings if isinstance(settings, dict) else load_settings()
    COMFY_MODELS = _normalize_comfy_models_dir(cfg.get("comfy_models_dir") or str(DEFAULT_COMFY_MODELS))
    TELA_MODELS = Path(cfg.get("tela_models_dir") or str(DEFAULT_TELA_MODELS))
    OUTPUT_DIR = Path(cfg.get("output_dir") or str(DEFAULT_OUTPUT_DIR))
    UPLOAD_DIR = RUNTIME_DIR / "uploads"
    TELA_SKILLS_DIR = Path(cfg.get("skills_dir") or str(DEFAULT_SKILLS_DIR))
    DEFAULT_LORA_DIRS = [str(COMFY_MODELS / "loras")]
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        (TELA_MODELS / "diffusion_models").mkdir(parents=True, exist_ok=True)
    except Exception:
        pass
    _migrate_and_clean_output_dir(OUTPUT_DIR)
    h3_compiler.set_skills_dir(TELA_SKILLS_DIR)
    return cfg


def has_ostris_image_vae() -> bool:
    for root in (TELA_MODELS, COMFY_MODELS):
        if (root / "vae" / "ostris_h3_image_vae_fp16.safetensors").is_file():
            return True
    return False


def inspect_system_paths(cfg: dict | None = None) -> dict:
    s = cfg if isinstance(cfg, dict) else load_settings()
    cm = Path(s["comfy_models_dir"])
    tm = Path(s["tela_models_dir"])
    od = Path(s["output_dir"])
    sd = Path(s["skills_dir"])

    def _count_ext(folder: Path, ext: str = ".safetensors", recursive: bool = False) -> int:
        if not folder.is_dir():
            return 0
        it = folder.rglob(f"*{ext}") if recursive else folder.glob(f"*{ext}")
        return sum(1 for _ in it)

    skills_found = []
    if sd.is_dir():
        for child in sorted(sd.iterdir(), key=lambda p: p.name.lower()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                skills_found.append(child.name)

    media_cnt = 0
    if od.is_dir():
        media_cnt = sum(
            1
            for f in od.iterdir()
            if f.is_file() and f.suffix.lower() in {".mp4", ".png", ".jpg", ".jpeg", ".webp"}
        )

    nvfp4_cnt = 0
    int4_cnt = 0
    if (tm / "diffusion_models").is_dir():
        for f in (tm / "diffusion_models").glob("*.safetensors"):
            low = f.name.lower()
            if "nvfp4" in low:
                nvfp4_cnt += 1
            elif "int4" in low:
                int4_cnt += 1

    return {
        "comfy_models": {
            "path": str(cm),
            "exists": cm.is_dir(),
            "diffusion_count": _count_ext(cm / "diffusion_models"),
            "lora_count": _count_ext(cm / "loras", recursive=True),
            "vae_count": _count_ext(cm / "vae"),
            "text_encoder_count": _count_ext(cm / "text_encoders") + _count_ext(cm / "clip"),
            "upscaler_count": _count_ext(cm / "latent_upscale_models"),
            "refmod_count": _count_ext(cm / "refmods"),
            "has_ostris_vae": (cm / "vae" / "ostris_h3_image_vae_fp16.safetensors").is_file()
            or (tm / "vae" / "ostris_h3_image_vae_fp16.safetensors").is_file(),
        },
        "tela_models": {
            "path": str(tm),
            "exists": tm.is_dir(),
            "nvfp4_count": nvfp4_cnt,
            "int4_count": int4_cnt,
        },
        "output_dir": {
            "path": str(od),
            "exists": od.is_dir(),
            "media_count": media_cnt,
        },
        "skills_dir": {
            "path": str(sd),
            "exists": sd.is_dir(),
            "skill_count": len(skills_found),
            "skill_names": skills_found,
        },
    }


apply_runtime_settings()


def resolve_lora_path(raw_val: str) -> str:
    val = (raw_val or "").strip()
    if not val or val.lower() == "none":
        return val
    p = Path(val)
    if p.is_file():
        return str(p)
    search_roots = [Path(d) for d in load_settings().get("lora_dirs", [])]
    for extra in (COMFY_MODELS / "loras", TELA_MODELS / "loras"):
        if extra not in search_roots:
            search_roots.append(extra)
    for root in search_roots:
        if not root.is_dir():
            continue
        direct = root / val
        if direct.is_file():
            return str(direct)
        for cand in root.rglob("*.safetensors"):
            if cand.name.lower() == p.name.lower():
                return str(cand)
    return val


# ---------------------------------------------------------------------------
# Model & Asset Discovery
# ---------------------------------------------------------------------------
def base_tela_env(preview_proto: str = "ansi") -> dict:
    cfg = load_settings()
    env = os.environ.copy()
    env["TELA_MODELS"] = str(TELA_MODELS)
    # Keep COMFYUI_MODELS available as a read-only fallback whenever the folder exists on disk
    # (TELA_MODELS always takes priority first), even if the user clicked "standalone" on the Welcome Splash.
    if COMFY_MODELS.is_dir():
        env["COMFYUI_MODELS"] = str(COMFY_MODELS)
    else:
        env["COMFYUI_MODELS"] = "off"
    env["TELA_OUTPUT_DIR"] = str(OUTPUT_DIR)
    if not IS_WINDOWS:
        ld_dirs = [str(d) for d in (TELA_BIN_DIR, TELA_LIB_DIR) if d.is_dir()]
        if ld_dirs:
            cur_ld = env.get("LD_LIBRARY_PATH", "")
            env["LD_LIBRARY_PATH"] = os.pathsep.join(ld_dirs + ([cur_ld] if cur_ld else []))
    env["TELA_PREVIEW_PROTO"] = preview_proto
    if preview_proto == "kitty":
        env.pop("NO_COLOR", None)
        env["TERM"] = "xterm-kitty"
    hf_tok = resolve_effective_hf_token(cfg)
    if hf_tok:
        env["HF_TOKEN"] = hf_tok
    sys_vram = resolve_effective_vram_budget("auto", cfg)
    if sys_vram and sys_vram != "auto":
        env["TELA_VRAM_BUDGET"] = sys_vram
    return env


def resolve_valid_taeh3_decoder_path() -> str:
    """
    Locates sfumato-ai's INT8 `taeh3_decoder_int8.safetensors` (~9.9 MB) across Tela & ComfyUI model directories,
    and ensures it is staged inside `TELA_MODELS/vae_approx/` so an incompatible ComfyUI FP16 `taeh3.safetensors`
    inside `COMFY_MODELS/vae_approx/` never shadows it and disables step-by-step live preview.
    """
    target_tela = TELA_MODELS / "vae_approx" / "taeh3_decoder_int8.safetensors"
    if target_tela.is_file() and target_tela.stat().st_size > 1_000_000:
        return str(target_tela)
    candidates = [
        TELA_MODELS / "vae" / "taeh3_decoder_int8.safetensors",
        COMFY_MODELS / "vae_approx" / "taeh3_decoder_int8.safetensors",
        COMFY_MODELS / "vae" / "taeh3_decoder_int8.safetensors",
    ]
    for cand in candidates:
        try:
            if cand.is_file() and cand.stat().st_size > 1_000_000:
                try:
                    target_tela.parent.mkdir(parents=True, exist_ok=True)
                    if not target_tela.is_file():
                        shutil.copy2(cand, target_tela)
                    return str(target_tela)
                except Exception:
                    return str(cand)
        except Exception:
            pass
    return ""


def find_taomate_upsampler_and_adapter() -> tuple[str, str]:
    upsampler = ""
    adapter = ""
    for root in (TELA_MODELS, COMFY_MODELS):
        lu_dir = root / "latent_upscale_models"
        if not upsampler and lu_dir.is_dir():
            for cand_name in ("taomate_refvsr_upsampler.safetensors", "upsampler.safetensors"):
                p = lu_dir / cand_name
                if p.is_file():
                    upsampler = str(p)
                    break
        lo_dir = root / "loras"
        if not adapter and lo_dir.is_dir():
            for cand_name in ("taomate_refvsr_adapter.safetensors",):
                p = lo_dir / cand_name
                if p.is_file():
                    adapter = str(p)
                    break
    return upsampler, adapter


def detect_installed_upscaler_flags() -> dict:
    has_relay_x2 = False
    has_relay_x4 = False
    has_seed_3b = False
    has_seed_7b = False
    for root in (TELA_MODELS, COMFY_MODELS):
        for sub_name in ("diffusion_models", "upscale_models"):
            dm_dir = root / sub_name
            if not dm_dir.is_dir():
                continue
            for f in dm_dir.glob("*.safetensors"):
                low = f.name.lower()
                if "relayvsr" in low:
                    if "x4" in low:
                        has_relay_x4 = True
                    else:
                        has_relay_x2 = True
                elif "seedvr" in low:
                    if "7b" in low:
                        has_seed_7b = True
                    else:
                        has_seed_3b = True
    return {
        "relay_x2": has_relay_x2,
        "relay_x4": has_relay_x4,
        "taomate_x2": bool(find_taomate_upsampler_and_adapter()[0]),
        "seedvr2_3b": has_seed_3b,
        "seedvr2_7b": has_seed_7b,
    }


def discover_plato_pairs() -> tuple[list[dict], bool]:
    """
    Scans active model roots for matching (Qwen3-VL 2B/4B/8B + calibrated Plato Key) pairs,
    plus checks whether a full Qwen3-VL 32B text encoder is installed.
    Note: skips `fp8` donor weights because Tela's Qwen3-VL loader accepts bf16, int8_convrot, w4a8, and nvfp4.
    """
    roots: list[tuple[str, Path]] = []
    for src_lbl, r in (("tela", TELA_MODELS), ("comfyui", COMFY_MODELS)):
        if r and r.is_dir() and all(r.resolve() != ex.resolve() for _, ex in roots):
            roots.append((src_lbl, r))

    has_full_32b = False
    te_by_tier: dict[str, tuple[Path, str]] = {}
    pk_by_tier: dict[str, tuple[Path, str]] = {}

    for src_lbl, r in roots:
        te_dir = r / "text_encoders"
        if te_dir.is_dir():
            for f in sorted(te_dir.glob("*.safetensors")):
                low = f.name.lower()
                try:
                    if f.stat().st_size < 500 * 1024 * 1024:
                        continue
                except OSError:
                    continue
                if "qwen" not in low:
                    continue
                if "32b" in low:
                    has_full_32b = True
                    continue
                if "fp8" in low:
                    continue
                for tier_tag in ("2b", "4b", "8b"):
                    if re.search(rf"(?:^|[_-]){tier_tag}(?:[_.-]|$)", low) and tier_tag not in te_by_tier:
                        te_by_tier[tier_tag] = (f, src_lbl)

        pk_dir = r / "plato_keys"
        if pk_dir.is_dir():
            for f in sorted(pk_dir.glob("*.safetensors")):
                low = f.name.lower()
                try:
                    if f.stat().st_size < 1024 * 1024:
                        continue
                except OSError:
                    continue
                for tier_tag in ("2b", "4b", "8b"):
                    if re.search(rf"(?:^|[_-]){tier_tag}(?:[_.-]|$)", low) and tier_tag not in pk_by_tier:
                        pk_by_tier[tier_tag] = (f, src_lbl)

    pairs: list[dict] = []
    tier_labels = {
        "2b": ("Plato Key + Qwen3-VL 2B (เบาสุด 4.3 GB ★)", "Plato Key + Qwen3-VL 2B (Ultra-Light 4.3 GB ★)"),
        "4b": ("Plato Key + Qwen3-VL 4B", "Plato Key + Qwen3-VL 4B"),
        "8b": ("Plato Key + Qwen3-VL 8B (สมดุลคมชัด)", "Plato Key + Qwen3-VL 8B (Balanced Precision)"),
    }
    for tier_tag in ("2b", "8b", "4b"):
        if tier_tag in te_by_tier and tier_tag in pk_by_tier:
            te_p, te_src = te_by_tier[tier_tag]
            pk_p, _ = pk_by_tier[tier_tag]
            l_th, l_en = tier_labels[tier_tag]
            pairs.append(
                {
                    "tier": tier_tag,
                    "label_th": l_th,
                    "label_en": l_en,
                    "text_encoder_name": te_p.name,
                    "text_encoder_path": str(te_p),
                    "plato_key_name": pk_p.name,
                    "plato_key_path": str(pk_p),
                    "source": te_src,
                    "total_gb": round((te_p.stat().st_size + pk_p.stat().st_size) / 1e9, 2),
                }
            )
    return pairs, has_full_32b


def run_system_health_doctor() -> dict:
    """
    Runs `tela.exe doctor --json` and combines it with Studio runtime checks to produce
    an actionable, beginner-friendly system health & root-cause diagnostic report.
    """
    checks: list[dict] = []
    raw_doc: dict = {}
    doctor_ok = False
    doctor_err = ""

    if not TELA_EXE.is_file():
        return {
            "ok": False,
            "overall": "error",
            "summary_th": f"ไม่พบไฟล์เอ็นจินหลัก {TELA_EXE}",
            "summary_en": f"Core engine binary missing: {TELA_EXE}",
            "checks": [
                {
                    "id": "engine_bin",
                    "level": "error",
                    "title_th": "เอ็นจิน Tela C++/CUDA",
                    "title_en": "Tela C++/CUDA Engine",
                    "detail_th": f"ไม่พบไฟล์ {TELA_EXE} (อาจถูกโปรแกรมสแกนไวรัสบล็อกหรือแตกไฟล์ไม่ครบ)",
                    "detail_en": f"Missing {TELA_EXE} (check antivirus quarantine or re-extract package).",
                    "fix_action": "",
                }
            ],
            "raw": {},
        }

    try:
        proc = subprocess.run(
            [str(TELA_EXE), "doctor", "--json"],
            capture_output=True,
            text=True,
            env=base_tela_env(),
            timeout=12.0,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        out_txt = (proc.stdout or "").strip()
        if out_txt:
            raw_doc = json.loads(out_txt)
            doctor_ok = bool(raw_doc.get("ok", proc.returncode == 0))
        else:
            doctor_err = (proc.stderr or "").strip() or f"exit code {proc.returncode}"
    except Exception as exc:
        doctor_err = str(exc)

    gpu = raw_doc.get("gpu") or {}
    build = raw_doc.get("build") or {}
    host = raw_doc.get("host") or {}
    media = raw_doc.get("media") or {}
    cache = raw_doc.get("cache") or {}
    spill = raw_doc.get("spill") or {}

    # 1. GPU & NVIDIA Driver / CUDA Kernel Check
    gpu_name = str(gpu.get("name") or "ไม่พบการ์ดจอ NVIDIA")
    gpu_cc = int(gpu.get("cc") or 0)
    drv_ver = int(gpu.get("driver_version") or 0)
    drv_str = f"CUDA {drv_ver // 1000}.{(drv_ver % 1000) // 10}" if drv_ver >= 1000 else "Unknown"
    kern_ok = bool(gpu.get("kernel_image_ok", True))
    gpu_supported = str(gpu.get("support") or "") == "supported" and bool(gpu.get("ok", False))
    if not raw_doc:
        checks.append(
            {
                "id": "gpu_driver",
                "level": "error",
                "title_th": "การ์ดจอ & ไดรเวอร์ CUDA",
                "title_en": "GPU & CUDA Driver",
                "detail_th": f"รัน tela doctor ไม่สำเร็จ: {doctor_err}",
                "detail_en": f"tela doctor failed: {doctor_err}",
                "fix_action": "",
            }
        )
    elif not gpu_supported or not kern_ok:
        kern_err = str(gpu.get("kernel_image_error") or "ไดรเวอร์เก่าเกินไปหรือการ์ดจอไม่รองรับ")
        checks.append(
            {
                "id": "gpu_driver",
                "level": "error",
                "title_th": f"การ์ดจอ & ไดรเวอร์ ({gpu_name})",
                "title_en": f"GPU & Driver ({gpu_name})",
                "detail_th": f"พบปัญหา CUDA Kernel ({drv_str}): {kern_err} — แนะนำอัปเดตไดรเวอร์ NVIDIA เป็นเวอร์ชัน 572+ / R580+",
                "detail_en": f"CUDA kernel issue ({drv_str}): {kern_err} — update NVIDIA driver to 572+ / R580+.",
                "fix_action": "",
            }
        )
    else:
        checks.append(
            {
                "id": "gpu_driver",
                "level": "ok",
                "title_th": f"การ์ดจอ & ไดรเวอร์ ({gpu_name})",
                "title_en": f"GPU & Driver ({gpu_name})",
                "detail_th": f"พร้อมใช้งานเต็มประสิทธิภาพ (sm_{gpu_cc} · ไดรเวอร์รองรับ {drv_str} · Engine Build CUDA {build.get('cuda_toolkit', '13.4')})",
                "detail_en": f"Ready (sm_{gpu_cc} · Driver {drv_str} · Engine Build CUDA {build.get('cuda_toolkit', '13.4')})",
                "fix_action": "",
            }
        )

    # 2. Live Free VRAM Check
    vram_free_mb = int(gpu.get("vram_free_mb") or 0)
    vram_tot_mb = int(gpu.get("vram_total_mb") or 0)
    vram_free_gb = round(vram_free_mb / 1024.0, 1)
    vram_tot_gb = round(vram_tot_mb / 1024.0, 1)
    if vram_tot_mb > 0:
        if vram_free_mb < 2600:
            checks.append(
                {
                    "id": "vram_headroom",
                    "level": "warn",
                    "title_th": f"แรมการ์ดจอที่ว่างตอนนี้ ({vram_free_gb} / {vram_tot_gb} GB)",
                    "title_en": f"Available GPU VRAM ({vram_free_gb} / {vram_tot_gb} GB)",
                    "detail_th": "VRAM เหลือว่างน้อยกว่า 2.6 GB (อาจมี ComfyUI หรือเกมเปิดแย่งแรมอยู่ เสี่ยงเกิด Out of Memory / Error 13)",
                    "detail_en": "Less than 2.6 GB VRAM currently free (another app like ComfyUI may be holding GPU memory).",
                    "fix_action": "vram_cap",
                }
            )
        else:
            checks.append(
                {
                    "id": "vram_headroom",
                    "level": "ok",
                    "title_th": f"แรมการ์ดจอ ({vram_free_gb} / {vram_tot_gb} GB ว่าง)",
                    "title_en": f"GPU VRAM ({vram_free_gb} / {vram_tot_gb} GB Free)",
                    "detail_th": "พื้นที่ VRAM เพียงพอสำหรับการเรนเดอร์",
                    "detail_en": "Healthy free VRAM headroom for rendering.",
                    "fix_action": "",
                }
            )

    # 3. Host System RAM & Spill/Cache Disk Check
    ram_avail_gb = round(int(host.get("ram_avail_mb") or 0) / 1024.0, 1)
    ram_tot_gb = round(int(host.get("ram_total_mb") or 0) / 1024.0, 1)
    spill_free_gb = round(int(spill.get("free_bytes") or cache.get("free_bytes") or 0) / (1024**3), 1)
    spill_writable = bool(spill.get("writable", True)) and bool(cache.get("writable", True))
    if not spill_writable or (spill_free_gb > 0 and spill_free_gb < 5.0):
        checks.append(
            {
                "id": "ram_disk",
                "level": "error" if not spill_writable else "warn",
                "title_th": "RAM เครื่อง & พื้นที่ดิสก์พักข้อมูล",
                "title_en": "System RAM & Cache Disk Space",
                "detail_th": f"RAM ว่าง {ram_avail_gb}/{ram_tot_gb} GB · พื้นที่ดิสก์ Cache เหลือ {spill_free_gb} GB (ควรมีพื้นที่ว่างอย่างน้อย 10 GB)",
                "detail_en": f"RAM {ram_avail_gb}/{ram_tot_gb} GB free · Cache drive has {spill_free_gb} GB free (10+ GB recommended).",
                "fix_action": "paths",
            }
        )
    elif ram_tot_gb > 0 and ram_avail_gb < 5.5:
        checks.append(
            {
                "id": "ram_disk",
                "level": "warn",
                "title_th": f"RAM เครื่องเหลือว่างน้อย ({ram_avail_gb} / {ram_tot_gb} GB)",
                "title_en": f"Low Free System RAM ({ram_avail_gb} / {ram_tot_gb} GB)",
                "detail_th": "แนะนำใช้โหมด 🪶 Plato Key 2B (4.3 GB) เพื่อประหยัด RAM เครื่องและป้องกันโปรแกรมค้าง",
                "detail_en": "Use 🪶 Plato Key 2B (4.3 GB) to dramatically lower system RAM usage.",
                "fix_action": "downloads",
            }
        )
    else:
        checks.append(
            {
                "id": "ram_disk",
                "level": "ok",
                "title_th": f"RAM เครื่อง & พื้นที่ดิสก์ ({ram_avail_gb}/{ram_tot_gb} GB ว่าง)",
                "title_en": f"System RAM & Disk ({ram_avail_gb}/{ram_tot_gb} GB Free)",
                "detail_th": f"พื้นที่พักไฟล์ Cache ว่าง {spill_free_gb} GB · Pinned RAM {'เปิด' if host.get('allow_pin') else 'อัตโนมัติ'}",
                "detail_en": f"Cache drive {spill_free_gb} GB free · Host pin {'enabled' if host.get('allow_pin') else 'auto'}.",
                "fix_action": "",
            }
        )

    # 4. FFmpeg / Media Pipeline Check
    ff_ok = bool(media.get("ffmpeg", True)) and bool(media.get("ffprobe", True))
    checks.append(
        {
            "id": "media_tools",
            "level": "ok" if ff_ok else "error",
            "title_th": "ตัวถอดรหัสวิดีโอ & เสียง (FFmpeg / FFprobe)",
            "title_en": "Video & Audio Pipeline (FFmpeg / FFprobe)",
            "detail_th": "พร้อมทำงานครบ (FFmpeg + FFprobe + CodecGazer)" if ff_ok else "ไม่พบไฟล์ ffmpeg.exe / ffprobe.exe ในโฟลเดอร์ bin/",
            "detail_en": "FFmpeg, FFprobe & CodecGazer ready." if ff_ok else "ffmpeg / ffprobe missing in bin/ folder.",
            "fix_action": "",
        }
    )

    # 5. Core Models + Plato Key Readiness
    cfg_now = load_settings()
    use_cm = cfg_now.get("comfy_setup_mode", "") != "standalone"
    dl_cat = model_downloader.build_model_catalog(
        tela_models_dir=TELA_MODELS,
        comfy_models_dir=COMFY_MODELS if use_cm else None,
        use_comfy=use_cm,
        profile=cfg_now.get("download_profile") or "",
        gpu_cc=gpu_cc,
    )
    plato_pairs, has_32b = discover_plato_pairs()
    if not dl_cat["required_ready"]:
        checks.append(
            {
                "id": "core_models",
                "level": "warn",
                "title_th": f"ไฟล์โมเดลหลัก ({dl_cat['required_ready_count']}/{dl_cat['required_total_count']} รายการ)",
                "title_en": f"Core Models ({dl_cat['required_ready_count']}/{dl_cat['required_total_count']} Ready)",
                "detail_th": f"ยังขาดไฟล์โมเดลหลักอีกประมาณ ~{dl_cat['required_missing_gb']} GB — กดปุ่มดาวน์โหลดอัตโนมัติได้เลย",
                "detail_en": f"Missing ~{dl_cat['required_missing_gb']} GB of core model files.",
                "fix_action": "downloads",
            }
        )
    else:
        te_summary_th = (
            f"มี Plato Key ({', '.join(p['tier'].upper() for p in plato_pairs)})"
            + (" + Qwen3-VL 32B" if has_32b else "")
            if plato_pairs
            else "ใช้ Qwen3-VL 32B (สามารถโหลด Plato Key 2B เพิ่มเพื่อประหยัดแรมได้)"
        )
        te_summary_en = (
            f"Plato Key ({', '.join(p['tier'].upper() for p in plato_pairs)}) ready"
            + (" + Qwen3-VL 32B" if has_32b else "")
            if plato_pairs
            else "Using Qwen3-VL 32B (Plato Key 2B available in Download Models)"
        )
        checks.append(
            {
                "id": "core_models",
                "level": "ok",
                "title_th": f"โมเดลหลักครบพร้อมใช้ ({dl_cat['required_ready_count']}/{dl_cat['required_total_count']})",
                "title_en": f"All Core Models Ready ({dl_cat['required_ready_count']}/{dl_cat['required_total_count']})",
                "detail_th": te_summary_th,
                "detail_en": te_summary_en,
                "fix_action": "",
            }
        )

    levels = [c["level"] for c in checks]
    overall = "error" if "error" in levels else ("warn" if "warn" in levels else "ok")
    if overall == "ok":
        sum_th = f"✅ สุขภาพเครื่องสมบูรณ์พร้อมเรนเดอร์ ({gpu_name} · VRAM ว่าง {vram_free_gb} GB)"
        sum_en = f"✅ System healthy & ready to render ({gpu_name} · {vram_free_gb} GB VRAM free)"
    elif overall == "warn":
        sum_th = "⚠️ เครื่องใช้งานได้ แต่มีจุดที่ควรระวัง (ดูคำแนะนำด้านล่าง)"
        sum_en = "⚠️ System usable with minor warnings (see recommendations below)"
    else:
        sum_th = "🔴 ตรวจพบจุดผิดปกติที่ต้องแก้ไขก่อนเรนเดอร์"
        sum_en = "🔴 Critical issue detected that blocks rendering"

    return {
        "ok": True,
        "doctor_ok": doctor_ok,
        "overall": overall,
        "version": str(raw_doc.get("version") or ""),
        "summary_th": sum_th,
        "summary_en": sum_en,
        "checks": checks,
        "plato_pairs": plato_pairs,
    }


def ensure_ascii_path_for_tela(path_str: str) -> str:
    """
    tela.exe on Windows uses narrow ANSI argv (`char** argv`), so non-ASCII (e.g. Thai) characters
    in file paths turn into `?????`. Whenever a local file path contains non-ASCII characters,
    transparently stage/reuse a deterministic ASCII alias inside `UPLOAD_DIR`.
    """
    s = (path_str or "").strip()
    if not s:
        return s
    p_check = Path(s)
    if not p_check.is_file():
        migrated_up = UPLOAD_DIR / p_check.name
        if migrated_up.is_file():
            s = str(migrated_up)
    if all(ord(ch) < 128 for ch in s):
        return s
    p = Path(s)
    if not p.is_file():
        return s
    st = p.stat()
    ext = re.sub(r"[^A-Za-z0-9.]+", "", p.suffix) or ".bin"
    digest = hashlib.sha1(f"{p.resolve()}|{st.st_size}|{st.st_mtime_ns}".encode("utf-8")).hexdigest()[:16]
    alias = UPLOAD_DIR / f"ascii_{digest}{ext}"
    if not alias.is_file():
        shutil.copy2(p, alias)
    return str(alias)


def normalize_image_ref_for_tela(path_str: str) -> str:
    """
    Ensures every reference image passed to `tela.exe` has a supported format & extension
    (`.png`, `.jpg`, `.jpeg`, `.webp`) and an ASCII-safe path.
    Automatically converts `.jfif`, `.bmp`, `.gif`, `.tiff`, `.avif`, or misnamed web downloads
    so Ideogram 4.6 and MiniMax-H3 never fail with `unsupported --ref extension`.
    """
    s = (path_str or "").strip()
    if not s:
        return s
    p = Path(s)
    if not p.is_file():
        migrated_up = UPLOAD_DIR / p.name
        if migrated_up.is_file():
            p = migrated_up
        else:
            return ensure_ascii_path_for_tela(s)

    try:
        st = p.stat()
        with open(p, "rb") as f:
            head = f.read(16)
    except Exception:
        return ensure_ascii_path_for_tela(str(p))

    ext = p.suffix.lower()
    is_png = head.startswith(b"\x89PNG\r\n\x1a\n")
    is_jpg = head.startswith(b"\xff\xd8\xff")
    is_webp = len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP"

    # Fast path: file bytes and extension already match one of Tela's native image decoders
    if (is_png and ext == ".png") or (is_jpg and ext in {".jpg", ".jpeg"}) or (is_webp and ext == ".webp"):
        return ensure_ascii_path_for_tela(str(p))

    digest = hashlib.sha1(f"{p.resolve()}|{st.st_size}|{st.st_mtime_ns}".encode("utf-8")).hexdigest()[:16]
    # Fast byte-copy path when bytes are valid PNG/JPEG/WebP under another extension (e.g. `.jfif` from Chrome/FB)
    if is_jpg or is_png or is_webp:
        true_ext = ".jpg" if is_jpg else (".png" if is_png else ".webp")
        alias = UPLOAD_DIR / f"normimg_{digest}{true_ext}"
        if not alias.is_file():
            shutil.copy2(p, alias)
        return str(alias)

    # Transcode BMP / GIF / TIFF / AVIF / HEIC via bundled ffmpeg into clean RGB PNG
    out_png = UPLOAD_DIR / f"normimg_{digest}.png"
    if not out_png.is_file():
        try:
            ffmpeg_bin = _resolve_local_media_tool("ffmpeg")
            proc = subprocess.run(
                [ffmpeg_bin, "-y", "-loglevel", "error", "-i", str(p), "-frames:v", "1", str(out_png)],
                capture_output=True,
                text=True,
                timeout=20.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if proc.returncode == 0 and out_png.is_file():
                return str(out_png)
        except Exception:
            pass
    return ensure_ascii_path_for_tela(str(p))


def list_convertible_checkpoints() -> list[dict]:
    """
    Lists INT8 / BF16 MiniMax-H3 & Viggle checkpoints in ComfyUI diffusion_models
    that can be quantized to NVFP4 or INT4 via `tela quantize`.
    """
    items = []
    tela_dm = TELA_MODELS / "diffusion_models"
    scan_dirs: list[Path] = []
    for cand_dm in (COMFY_MODELS / "diffusion_models", tela_dm):
        if cand_dm.is_dir() and all(cand_dm.resolve() != d.resolve() for d in scan_dirs):
            scan_dirs.append(cand_dm)
    if not scan_dirs:
        return items
    non_h3_keywords = ("acestep", "krea", "relayvsr", "seedvr", "flux", "sdxl", "wan", "hunyuan", "ltx", "ideogram", "taomate", "taeh3")
    seen_src_names: set[str] = set()
    all_src_files = [f for d in scan_dirs for f in d.glob("*.safetensors")]
    for f in sorted(all_src_files, key=lambda p: p.name.lower()):
        low = f.name.lower()
        if low in seen_src_names:
            continue
        seen_src_names.add(low)
        if "nvfp4" in low or "int4" in low or "w4a4" in low:
            continue
        if any(k in low for k in non_h3_keywords) and "h3" not in low and "minimax" not in low and "viggle" not in low:
            continue
        stem_clean = re.sub(
            r"_(?:pruned_)?int8(?:_convrot(?:_r\d+)?)?|(?:-int8)|(?:_bf16)",
            "",
            f.stem,
            flags=re.IGNORECASE,
        )
        nv_name = f"{stem_clean}_nvfp4.safetensors"
        i4_name = f"{stem_clean}_int4.safetensors"
        is_h3_family = any(k in low for k in ("h3", "minimax", "singularity", "denomix", "viggle", "prism", "omniref"))
        items.append(
            {
                "name": f.name,
                "path": str(f),
                "size_gb": round(f.stat().st_size / 1e9, 2),
                "is_image": "image" in low,
                "is_h3_family": is_h3_family,
                "suggested_nvfp4": nv_name,
                "suggested_int4": i4_name,
                "has_nvfp4": (tela_dm / nv_name).is_file(),
                "has_int4": (tela_dm / i4_name).is_file(),
            }
        )
    items.sort(key=lambda x: (0 if x["is_h3_family"] else 1, x["name"].lower()))
    return items


_LORA_HEADER_CACHE: dict[str, tuple[int, int, dict]] = {}
_H3_LORA_SIG_DIMS = {5376, 21504, 28672, 96768}
_IDEOGRAM46_KEY_TOKENS = (
    "layers.",
    "layers_",
    "transformer_blocks.",
    "transformer_blocks_",
    "input_proj",
    "ref_latent_proj",
    "llm_cond_proj",
    "t_embedding",
    "adaln_proj",
    "final_layer",
)


def inspect_lora_safetensors_arch(file_path: Path) -> dict:
    """Fast header-only .safetensors architecture probe (cached by mtime_ns & size)."""
    try:
        st = file_path.stat()
    except OSError:
        return {"arch": "unknown", "arch_label": "", "has_audio_layers": False}
    cache_key = str(file_path).lower()
    cached = _LORA_HEADER_CACHE.get(cache_key)
    if cached and cached[0] == st.st_mtime_ns and cached[1] == st.st_size:
        return cached[2]

    low_fn = file_path.name.lower()
    res = {"arch": "unknown", "arch_label": "", "has_audio_layers": False}
    if "dwd_adapter" in low_fn or "dwd-adapter" in low_fn:
        res = {"arch": "dwd_adapter", "arch_label": "pi-H3 DWD", "has_audio_layers": True}
    elif "taomate_refvsr_adapter" in low_fn or "refvsr_adapter" in low_fn:
        res = {"arch": "upscaler_adapter", "arch_label": "TaoMate 2K", "has_audio_layers": False}
    else:
        try:
            with file_path.open("rb") as fh:
                raw8 = fh.read(8)
                if len(raw8) == 8:
                    hlen = struct.unpack("<Q", raw8)[0]
                    if 2 < hlen <= 32_000_000:
                        hdr = json.loads(fh.read(hlen).decode("utf-8", errors="replace"))
                        keys = [k for k in hdr.keys() if k != "__metadata__"]
                        has_lora_key = False
                        has_weight_scale = False
                        has_audio_key = False
                        dims: set[int] = set()
                        checked_2d = 0
                        for k in keys:
                            kl = k.lower()
                            if not has_lora_key and any(
                                tok in kl for tok in ("lora_", ".alpha", "curve_", "dora_", "adaln_t_table")
                            ):
                                has_lora_key = True
                            if not has_weight_scale and "weight_scale" in kl:
                                has_weight_scale = True
                            if not has_audio_key and any(
                                tok in kl for tok in ("audio_proj", "audio_out", "audio_attn", "audio_mlp")
                            ):
                                has_audio_key = True
                            if checked_2d < 64 and not kl.endswith(".alpha"):
                                v = hdr.get(k)
                                if isinstance(v, dict):
                                    sh = v.get("shape") or ()
                                    if len(sh) >= 2:
                                        checked_2d += 1
                                        for d in sh:
                                            if isinstance(d, int) and d >= 256:
                                                dims.add(d)
                        if keys:
                            k_join = " ".join(keys[:64]).lower()
                            if not has_lora_key and has_weight_scale:
                                res = {"arch": "dwd_adapter", "arch_label": "pi-H3 DWD", "has_audio_layers": has_audio_key}
                            elif (dims & _H3_LORA_SIG_DIMS) or has_audio_key:
                                res = {"arch": "h3", "arch_label": "MiniMax-H3", "has_audio_layers": has_audio_key}
                            elif (4608 in dims or {13824, 18432} <= dims or {12288, 24576} <= dims) and any(
                                tok in k_join for tok in _IDEOGRAM46_KEY_TOKENS
                            ):
                                res = {"arch": "ideogram", "arch_label": "Ideogram 4.6", "has_audio_layers": False}
                            else:
                                if "double_blocks" in k_join or "single_blocks" in k_join or (3072 in dims and 12288 in dims):
                                    res = {"arch": "other_arch", "arch_label": "Flux", "has_audio_layers": False}
                                elif (5120 in dims and 13824 in dims) or (1536 in dims and 8960 in dims):
                                    res = {"arch": "other_arch", "arch_label": "Wan", "has_audio_layers": False}
                                elif (
                                    "lora_te1_" in k_join
                                    or "lora_te2_" in k_join
                                    or "conditioner_embedders" in k_join
                                    or ({2048, 1280} <= dims)
                                    or (1280 in dims and ("input_blocks" in k_join or "down_blocks" in k_join or "output_blocks" in k_join))
                                ):
                                    res = {"arch": "other_arch", "arch_label": "SDXL", "has_audio_layers": False}
                                elif "lora_te_" in k_join or (768 in dims and 320 in dims) or (
                                    320 in dims and 2048 not in dims and ("input_blocks" in k_join or "down_blocks" in k_join)
                                ):
                                    res = {"arch": "other_arch", "arch_label": "SD1.5", "has_audio_layers": False}
                                elif 3840 in dims and ("layers." in k_join or "layers_" in k_join):
                                    res = {"arch": "other_arch", "arch_label": "Lumina / Z-Image", "has_audio_layers": False}
                                elif dims:
                                    res = {"arch": "other_arch", "arch_label": "คนละสถาปัตยกรรม", "has_audio_layers": False}
        except Exception:
            pass

    _LORA_HEADER_CACHE[cache_key] = (st.st_mtime_ns, st.st_size, res)
    return res


def discover_all() -> dict:
    checkpoints = []
    upscalers = []
    tela_version = "0.5.20"
    gpu_info = {"name": "", "cc": 0, "cuda_toolkit": "13.4", "l2_hints": False}

    if TELA_EXE.exists():
        try:
            proc = subprocess.run(
                [str(TELA_EXE), "doctor", "--json"],
                capture_output=True,
                text=True,
                env=base_tela_env(),
                timeout=10.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if proc.returncode == 0 and proc.stdout.strip():
                doc = json.loads(proc.stdout)
                if "gpu" in doc:
                    gpu_info["name"] = doc["gpu"].get("name", gpu_info["name"])
                    gpu_info["cc"] = doc["gpu"].get("cc", gpu_info["cc"])
                if "build" in doc:
                    gpu_info["cuda_toolkit"] = doc["build"].get("cuda_toolkit", "13.4")
                    gpu_info["l2_hints"] = doc["build"].get("l2_hints", False)
                raw_ckpts = doc.get("models", {}).get("checkpoints", [])
                seen_ckpt_keys: set[str] = set()
                seen_up_keys: set[str] = set()
                for c in raw_ckpts:
                    c_name = str(c.get("name") or "")
                    c_fam = str(c.get("family") or "").lower()
                    low_cn = c_name.lower()
                    fmt_up = str(c.get("format", "INT8")).upper()
                    is_up = bool(c.get("upscaler")) or c_fam in {"relayvsr", "seedvr2"} or "relayvsr" in low_cn or "seedvr" in low_cn
                    if is_up:
                        if low_cn in seen_up_keys:
                            continue
                        seen_up_keys.add(low_cn)
                        up_family = c_fam or ("relayvsr" if "relayvsr" in low_cn else "seedvr2")
                        upscalers.append(
                            {
                                "name": c_name,
                                "family": up_family,
                                "format": fmt_up,
                                "source": c.get("source", "comfyui"),
                                "size_gb": round(c.get("bytes", 0) / 1e9, 2),
                            }
                        )
                        continue
                    if low_cn in seen_ckpt_keys:
                        continue
                    seen_ckpt_keys.add(low_cn)
                    fam_norm = "ideogram" if ("ideogram" in c_fam or "ideogram" in low_cn) else (c_fam or "h3")
                    checkpoints.append(
                        {
                            "name": c_name,
                            "family": fam_norm,
                            "format": fmt_up,
                            "source": c.get("source", "tela"),
                            "size_gb": round(c.get("bytes", 0) / 1e9, 2),
                            "capabilities": c.get("capabilities", {}),
                        }
                    )
            vproc = subprocess.run(
                [str(TELA_EXE), "--version"],
                capture_output=True,
                text=True,
                timeout=3.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if vproc.returncode == 0 and vproc.stdout.strip():
                m = re.search(r"tela\s+([0-9]+\.[0-9]+\.[0-9]+)", vproc.stdout)
                if m:
                    tela_version = m.group(1)
        except Exception:
            pass

    if not checkpoints:
        seen_fb_ckpts: set[str] = set()
        seen_fb_ups: set[str] = set()
        for source_lbl, root in (("tela", TELA_MODELS), ("comfyui", COMFY_MODELS)):
            dm = root / "diffusion_models"
            if dm.is_dir():
                for f in sorted(dm.glob("*.safetensors")):
                    low_fn = f.name.lower()
                    fmt = "NVFP4" if "nvfp4" in low_fn else ("INT4" if "int4" in low_fn else "INT8")
                    if "relayvsr" in low_fn or "seedvr" in low_fn:
                        if low_fn in seen_fb_ups:
                            continue
                        seen_fb_ups.add(low_fn)
                        upscalers.append(
                            {
                                "name": f.name,
                                "family": "relayvsr" if "relayvsr" in low_fn else "seedvr2",
                                "format": fmt,
                                "source": source_lbl,
                                "size_gb": round(f.stat().st_size / 1e9, 2),
                            }
                        )
                        continue
                    if low_fn in seen_fb_ckpts:
                        continue
                    seen_fb_ckpts.add(low_fn)
                    is_ideo = "ideogram" in low_fn
                    checkpoints.append(
                        {
                            "name": f.name,
                            "family": "ideogram" if is_ideo else "h3",
                            "format": fmt,
                            "source": source_lbl,
                            "size_gb": round(f.stat().st_size / 1e9, 2),
                            "capabilities": {
                                "image": True,
                                "video": (not is_ideo) and ("image" not in low_fn),
                                "audio": (not is_ideo) and ("image" not in low_fn),
                            },
                        }
                    )

    fmt_rank = {"NVFP4": 0, "INT4": 1, "W4A4": 1, "INT8": 2, "BF16": 3}
    src_rank = {"tela": 0, "comfyui": 1}
    checkpoints.sort(key=lambda c: (src_rank.get(c["source"], 9), fmt_rank.get(c["format"], 5), c["name"].lower()))

    settings = load_settings()
    lora_dirs = settings.get("lora_dirs", list(DEFAULT_LORA_DIRS))
    loras = []
    dwd_adapters = []
    lora_dir_stats = []
    seen_lora_paths = set()
    for dir_str in lora_dirs:
        root = Path(dir_str)
        low_root = str(root).lower()
        if "comfy" in low_root:
            source_lbl = "ComfyUI"
        elif low_root.startswith(str(TELA_ROOT).lower()):
            source_lbl = "Tela"
        else:
            source_lbl = root.name or "Custom"
        if not root.is_dir():
            lora_dir_stats.append({"path": str(root), "exists": False, "count": 0, "source": source_lbl})
            continue
        found_in_dir = 0
        for f in sorted(root.rglob("*.safetensors")):
            norm_p = str(f.resolve()).lower()
            if norm_p in seen_lora_paths:
                continue
            seen_lora_paths.add(norm_p)
            found_in_dir += 1
            rel = f.relative_to(root).as_posix()
            sz_mb = round(f.stat().st_size / (1024**2), 1)
            arch_meta = inspect_lora_safetensors_arch(f)
            entry = {
                "label": rel,
                "name": f.name,
                "value": str(f),
                "folder": str(root),
                "source": source_lbl,
                "size_mb": sz_mb,
                "arch": arch_meta["arch"],
                "arch_label": arch_meta["arch_label"],
                "has_audio_layers": arch_meta["has_audio_layers"],
            }
            loras.append(entry)
            if "dwd_adapter" in f.name.lower() or "dwd-adapter" in f.name.lower():
                steps_hint = 2 if "2step" in f.name.lower() else (8 if "8step" in f.name.lower() else 4)
                dwd_adapters.append(
                    {
                        "name": f.name,
                        "value": str(f),
                        "steps": steps_hint,
                        "size_mb": sz_mb,
                        "source": source_lbl,
                    }
                )
        lora_dir_stats.append({"path": str(root), "exists": True, "count": found_in_dir, "source": source_lbl})

    dwd_adapters.sort(key=lambda d: (d["steps"], d["name"].lower()))

    # Discover RefMods across Tela models/refmods and ComfyUI models/refmods
    refmods = []
    seen_rm = set()
    for rm_src, rm_root in (("tela", TELA_MODELS / "refmods"), ("comfyui", COMFY_MODELS / "refmods")):
        if rm_root.is_dir():
            for f in sorted(rm_root.glob("*.safetensors")):
                stem = f.stem
                if stem.lower() in seen_rm:
                    continue
                seen_rm.add(stem.lower())
                refmods.append(
                    {
                        "name": stem,
                        "value": str(f),
                        "source": rm_src,
                        "size_mb": round(f.stat().st_size / (1024**2), 1),
                    }
                )

    outputs = []
    if OUTPUT_DIR.is_dir():
        media_files = [
            f
            for f in OUTPUT_DIR.iterdir()
            if f.is_file() and f.suffix.lower() in {".mp4", ".png", ".jpg", ".jpeg", ".webp"}
        ]
        media_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        for f in media_files[:25]:
            outputs.append(
                {
                    "name": f.name,
                    "path": str(f),
                    "url": "/media/" + urllib.parse.quote(f.name),
                    "kind": "video" if f.suffix.lower() == ".mp4" else "image",
                    "mtime": int(f.stat().st_mtime),
                }
            )

    plato_pairs, has_full_32b = discover_plato_pairs()

    return {
        "ui_version": get_current_ui_version(),
        "tela_exe": str(TELA_EXE),
        "tela_version": tela_version,
        "comfy_models_dir": str(COMFY_MODELS),
        "tela_models_dir": str(TELA_MODELS),
        "output_dir": str(OUTPUT_DIR),
        "gpu": gpu_info,
        "checkpoints": checkpoints,
        "upscalers": upscalers,
        "plato_pairs": plato_pairs,
        "has_full_32b": has_full_32b,
        "loras": loras,
        "dwd_adapters": dwd_adapters,
        "has_ostris_image_vae": has_ostris_image_vae(),
        "has_taomate_2k": bool(find_taomate_upsampler_and_adapter()[0]),
        "has_ideogram": any(c.get("family") == "ideogram" or "ideogram" in c["name"].lower() for c in checkpoints),
        "quantize_sources": list_convertible_checkpoints(),
        "warm_status": WARM_MGR.snapshot(),
        "lora_dirs": lora_dirs,
        "lora_dir_stats": lora_dir_stats,
        "default_lora_dirs": list(DEFAULT_LORA_DIRS),
        "refmods": refmods,
        "skills_dir": str(TELA_SKILLS_DIR),
        "skills": h3_compiler.discover_tela_skills(),
        "pro_unlocked": is_pro_unlocked(settings),
        "pro_machine_id": get_pro_machine_id(),
        "system_settings": public_system_settings(settings),
        "recent_outputs": outputs,
    }


# ---------------------------------------------------------------------------
# Persistent Warm Engine Manager (`tela serve`)
# ---------------------------------------------------------------------------
class WarmEngineManager:
    def __init__(self, port: int = TELA_SERVE_PORT):
        self.lock = threading.Lock()
        self.port = port
        self.base_url = f"http://127.0.0.1:{port}"
        boot_cfg = load_settings()
        self.mode = normalize_warm_engine_mode(
            boot_cfg.get("warm_engine_mode"), boot_cfg.get("warm_engine_default", False)
        )
        self.enabled = self.mode == "on"
        self.proc: subprocess.Popen | None = None
        self.checkpoint = ""
        self.vram_budget = "auto"
        self.parked = False
        self.last_error = ""
        self.forward_line_cb = None

    def can_auto_warm_job(
        self, checkpoint: str = "", duration_s: float = 6.0, is_image: bool = False
    ) -> tuple[bool, str]:
        vram_mb = detect_gpu_total_vram_mb()
        try:
            ram_gb = float(HW_MON.snapshot().get("ram_total_gb") or 0.0)
        except Exception:
            ram_gb = 0.0
        vram_gb_disp = round(vram_mb / 1024.0, 1) if vram_mb > 0 else 0.0
        ckpt_low = (checkpoint or "").lower()
        is_4bit = any(k in ckpt_low for k in ("int4", "nvfp4", "fp4"))

        if vram_mb >= 22000:
            if is_image or duration_s <= 20.5:
                return True, f"การ์ดจอ VRAM {vram_gb_disp:g} GB"
            return False, f"คลิปยาว {duration_s:g} วิ (เลือกโหมดเคลียร์แรมรายคลิปเพื่อความเสถียร)"

        if vram_mb >= 15000 and (ram_gb <= 0.0 or ram_gb >= 23.0):
            if not is_4bit:
                return False, f"โมเดล INT8 บนการ์ดจอ {vram_gb_disp:g} GB"
            if is_image or duration_s <= 12.5:
                return True, f"การ์ดจอ VRAM {vram_gb_disp:g} GB + โมเดล 4-Bit"
            return False, f"คลิปยาว {duration_s:g} วิ บนการ์ดจอ {vram_gb_disp:g} GB"

        gpu_lbl = f"VRAM {vram_gb_disp:g} GB" if vram_gb_disp > 0 else "สเปกประหยัดแรม"
        return False, gpu_lbl

    def _is_alive_unlocked(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def query_health(self, timeout: float = 1.2) -> dict | None:
        try:
            req = urllib.request.Request(f"{self.base_url}/health", method="GET")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except Exception:
            return None

    def snapshot(self) -> dict:
        with self.lock:
            alive = self._is_alive_unlocked()
            mode = self.mode
            enabled = self.enabled
            parked = self.parked
            ckpt = self.checkpoint
            err = self.last_error

        health = self.query_health(0.6) if alive else None
        ready = bool(health and health.get("ready"))
        renders = int(health.get("renders", 0)) if health else 0
        vram_mb = detect_gpu_total_vram_mb()

        if mode == "auto" and not alive:
            state_code = "auto"
            status_text = "อัตโนมัติตามสเปกเครื่อง"
        elif not enabled and not alive:
            state_code = "off"
            status_text = "ปิด (เคลียร์แรมทุกรอบ)"
        elif alive and not ready:
            state_code = "loading"
            status_text = "กำลังอุ่นโมเดล..."
        elif alive and ready and parked:
            state_code = "parked"
            status_text = "พัก VRAM แล้ว (พร้อมคืนไว)"
        elif alive and ready:
            state_code = "auto_ready" if mode == "auto" else "ready"
            status_text = (
                f"อัตโนมัติ · กำลังปั่น ({renders})"
                if mode == "auto"
                else f"พร้อมเรนเดอร์ไว (Warm · {renders})"
            )
        else:
            state_code = "standby"
            status_text = "เปิดไว้ (จะเริ่มอุ่นเมื่อเรนเดอร์)"

        return {
            "mode": mode,
            "enabled": enabled,
            "auto_hw_capable": vram_mb >= 15000,
            "vram_total_gb": round(vram_mb / 1024.0, 1) if vram_mb > 0 else 0.0,
            "alive": alive,
            "ready": ready,
            "parked": parked,
            "state": state_code,
            "status_text": status_text,
            "checkpoint": ckpt,
            "renders": renders,
            "port": self.port,
            "error": err,
        }

    def _stdout_reader(self, proc: subprocess.Popen) -> None:
        assert proc.stdout is not None
        buf = bytearray()
        while True:
            ch = proc.stdout.read(1)
            if not ch:
                if buf:
                    line = buf.decode("utf-8", errors="replace")
                    cb = self.forward_line_cb
                    if cb:
                        cb(line)
                    buf.clear()
                break
            if ch in (b"\r", b"\n"):
                if buf:
                    line = buf.decode("utf-8", errors="replace")
                    cb = self.forward_line_cb
                    if cb:
                        cb(line)
                    buf.clear()
            else:
                buf.extend(ch)

    def ensure_started_and_ready(self, checkpoint: str, log_fn=None) -> tuple[bool, str]:
        if not TELA_EXE.is_file():
            return False, f"ไม่พบไฟล์ {TELA_EXE}"
        with self.lock:
            alive = self._is_alive_unlocked()
            if not alive:
                self.last_error = ""
                self.parked = False
                self.checkpoint = checkpoint
                eff_vram = resolve_effective_vram_budget("auto")
                self.vram_budget = eff_vram
                cmd = [
                    str(TELA_EXE),
                    "serve",
                    "--listen",
                    f"127.0.0.1:{self.port}",
                    "--allow-local-paths",
                    "--allow-legacy-render",
                    "--checkpoint",
                    checkpoint,
                ]
                if eff_vram and eff_vram != "auto":
                    cmd += ["--vram-budget", eff_vram]
                try:
                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        env=base_tela_env(),
                        cwd=str(TELA_ROOT),
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    self.proc = proc
                    threading.Thread(target=self._stdout_reader, args=(proc,), daemon=True).start()
                    if log_fn:
                        log_fn(f"🔥 เริ่มต้นโหมด Warm Engine (tela serve 127.0.0.1:{self.port}) — ค้างโมเดล {checkpoint} ในหน่วยความจำ...")
                except Exception as exc:
                    self.last_error = str(exc)
                    return False, str(exc)

        t0 = time.monotonic()
        while time.monotonic() - t0 < 240.0:
            with self.lock:
                if not self._is_alive_unlocked():
                    rc = self.proc.returncode if self.proc else -1
                    self.last_error = f"tela serve ปิดตัวก่อนพร้อม (exit {rc})"
                    return False, self.last_error
            h = self.query_health(1.5)
            if h and h.get("ready"):
                with self.lock:
                    self.parked = False
                return True, "ready"
            time.sleep(0.4)
        return False, "รอ Warm Engine โหลดโมเดลเกินเวลา 240 วินาที"

    def free_vram(self) -> dict:
        with self.lock:
            alive = self._is_alive_unlocked()
        if not alive:
            return {"ok": True, "freed": False, "message": "Warm Engine ไม่ได้ทำงานอยู่"}
        try:
            req = urllib.request.Request(f"{self.base_url}/free", data=b"", method="POST")
            with urllib.request.urlopen(req, timeout=15.0) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            with self.lock:
                self.parked = True
            free_gb = round(float(data.get("vram_free_mb", 0)) / 1024.0, 1)
            return {"ok": True, "freed": True, "vram_free_gb": free_gb, "message": f"คืนพื้นที่ VRAM เรียบร้อย (ว่าง {free_gb} GB)"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def stop(self) -> dict:
        with self.lock:
            p = self.proc
            self.proc = None
            self.parked = False
        if p and p.poll() is None:
            _terminate_process_tree(p)
        return {"ok": True}

    def toggle(self, enabled: bool = False, checkpoint: str = "", mode: str | None = None) -> dict:
        next_mode = normalize_warm_engine_mode(mode, enabled) if mode is not None else ("on" if enabled else "off")
        with self.lock:
            self.mode = next_mode
            self.enabled = next_mode == "on"
        cfg = load_settings()
        cfg["warm_engine_mode"] = next_mode
        cfg["warm_engine_default"] = next_mode == "on"
        save_settings(cfg)

        if next_mode != "on":
            if not RENDER_MGR.running:
                self.stop()
            return {"ok": True, "warm_status": self.snapshot()}

        if checkpoint:
            # Start warming asynchronously in background so UI doesn't freeze!
            def _bg_warm():
                self.ensure_started_and_ready(checkpoint)

            threading.Thread(target=_bg_warm, daemon=True).start()
        return {"ok": True, "warm_status": self.snapshot()}


WARM_MGR = WarmEngineManager()
atexit.register(WARM_MGR.stop)


# ---------------------------------------------------------------------------
# 1-Click Model Quantizer Manager (`tela quantize` -> NVFP4 / INT4)
# ---------------------------------------------------------------------------
class QuantizeManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.running = False
        self.phase = "idle"  # idle | running | done | error | stopped
        self.percent = 0
        self.message = "พร้อมแปลงโมเดล"
        self.logs: list[str] = []
        self.output_path = ""
        self.start_ts = 0.0
        self.elapsed_s = 0.0
        self.error = ""

    def _append_log(self, line: str) -> None:
        line = line.strip()
        if not line:
            return
        if self.logs and self.logs[-1] == line:
            return
        self.logs.append(line)
        if len(self.logs) > 200:
            self.logs = self.logs[-200:]

    def snapshot(self) -> dict:
        with self.lock:
            el = (time.monotonic() - self.start_ts) if self.running and self.start_ts > 0 else self.elapsed_s
            return {
                "running": self.running,
                "phase": self.phase,
                "percent": self.percent,
                "message": self.message,
                "elapsed_s": round(el, 1),
                "output_path": self.output_path,
                "error": self.error,
                "logs": list(self.logs[-60:]),
            }

    def stop(self) -> dict:
        with self.lock:
            p = self.proc
            if not p or not self.running:
                return {"ok": True, "stopped": False}
            self.phase = "stopped"
            self.message = "ยกเลิกการแปลงโมเดลแล้ว"
        _terminate_process_tree(p)
        with self.lock:
            self.running = False
            self.proc = None
        return {"ok": True, "stopped": True}

    def start_quantize(self, payload: dict) -> dict:
        if RENDER_MGR.running:
            return {"ok": False, "error": "กรุณารอให้งานเรนเดอร์ปัจจุบันเสร็จสิ้นก่อนแปลงโมเดลครับ"}
        with self.lock:
            if self.running:
                return {"ok": False, "error": "กำลังแปลงโมเดลอยู่ กรุณารอสักครู่ครับ"}

        raw_jobs = payload.get("jobs")
        if isinstance(raw_jobs, list) and raw_jobs:
            job_specs = raw_jobs
        else:
            job_specs = [payload]

        out_dir = TELA_MODELS / "diffusion_models"
        out_dir.mkdir(parents=True, exist_ok=True)
        prepared_jobs: list[tuple[list[str], Path, str, str]] = []

        for spec in job_specs:
            if not isinstance(spec, dict):
                continue
            src_raw = (spec.get("source_checkpoint") or "").strip()
            fmt = (spec.get("format") or payload.get("format") or "nvfp4").strip().lower()
            if fmt not in {"nvfp4", "int4"}:
                return {"ok": False, "error": "รูปแบบเป้าหมายต้องเป็น nvfp4 หรือ int4 เท่านั้น"}
            if not src_raw:
                return {"ok": False, "error": "กรุณาเลือกไฟล์โมเดลต้นฉบับ (INT8 / BF16) จาก ComfyUI"}

            src_path = Path(src_raw)
            if not src_path.is_file():
                cand = COMFY_MODELS / "diffusion_models" / src_raw
                cand_tela = TELA_MODELS / "diffusion_models" / src_raw
                if cand.is_file():
                    src_path = cand
                elif cand_tela.is_file():
                    src_path = cand_tela
                else:
                    return {"ok": False, "error": f"ไม่พบไฟล์โมเดลต้นฉบับ: {src_raw}"}

            out_name = (spec.get("output_name") or "").strip()
            if not out_name:
                stem_clean = re.sub(
                    r"_(?:pruned_)?int8(?:_convrot(?:_r\d+)?)?|(?:-int8)|(?:_bf16)",
                    "",
                    src_path.stem,
                    flags=re.IGNORECASE,
                )
                out_name = f"{stem_clean}_{fmt}.safetensors"
            if not out_name.lower().endswith(".safetensors"):
                out_name += ".safetensors"
            out_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", Path(out_name).name)
            out_path = out_dir / out_name

            is_img = "image" in src_path.name.lower()
            scales_file = TELA_ROOT / "assets" / ("h3-image-act-scales.safetensors" if is_img else "h3-act-scales.safetensors")

            cmd = [
                str(TELA_EXE),
                "quantize",
                "--in",
                ensure_ascii_path_for_tela(str(src_path)),
                "--format",
                fmt,
            ]
            if scales_file.is_file():
                cmd += ["--act-scales", str(scales_file)]

            bake_lora = (spec.get("bake_lora") or "").strip()
            if bake_lora and bake_lora.lower() != "none":
                resolved_l = ensure_ascii_path_for_tela(resolve_lora_path(bake_lora))
                try:
                    bake_str = float(spec.get("bake_strength", 1.0))
                except Exception:
                    bake_str = 1.0
                cmd += ["--lora", f"{resolved_l}:{bake_str:g}"]

            cmd += ["-o", str(out_path)]
            cmd_str = " ".join(f'"{a}"' if " " in a else a for a in cmd)
            prepared_jobs.append((cmd, out_path, fmt, cmd_str))

        if not prepared_jobs:
            return {"ok": False, "error": "ไม่มีรายการโมเดลที่ต้องการแปลงครับ"}

        first_cmd, first_out, first_fmt, first_cmd_str = prepared_jobs[0]
        tot_jobs = len(prepared_jobs)
        prefix_lbl = f"[1/{tot_jobs}] " if tot_jobs > 1 else ""

        with self.lock:
            self.running = True
            self.phase = "running"
            self.percent = 4
            self.start_ts = time.monotonic()
            self.elapsed_s = 0.0
            self.output_path = str(first_out)
            self.error = ""
            self.message = f"{prefix_lbl}กำลังแปลงเป็น {first_fmt.upper()} → {first_out.name} ..."
            self.logs = [f"> {first_cmd_str}"]

        threading.Thread(target=self._worker, args=(prepared_jobs,), daemon=True).start()
        return {
            "ok": True,
            "output_path": str(first_out),
            "job_count": tot_jobs,
            "command": first_cmd_str,
        }

    def _worker(self, prepared_jobs: list[tuple[list[str], Path, str, str]]) -> None:
        WARM_MGR.free_vram()
        RENDER_MGR._preflight_comfy_vram()
        tot_jobs = len(prepared_jobs)
        done_names: list[str] = []
        try:
            for idx, (cmd, out_path, fmt, cmd_str) in enumerate(prepared_jobs, 1):
                with self.lock:
                    if self.phase == "stopped":
                        return
                    self.output_path = str(out_path)
                    base_pct = int(((idx - 1) / tot_jobs) * 100)
                    self.percent = max(self.percent, base_pct + 2)
                    prefix_lbl = f"[{idx}/{tot_jobs}] " if tot_jobs > 1 else ""
                    self.message = f"{prefix_lbl}กำลังแปลงเป็น {fmt.upper()} → {out_path.name} ..."
                    if idx > 1:
                        self._append_log(f"> {cmd_str}")

                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    env=base_tela_env(preview_proto="ansi"),
                    cwd=str(TELA_ROOT),
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                with self.lock:
                    self.proc = proc

                assert proc.stdout is not None
                buf = bytearray()
                while True:
                    ch = proc.stdout.read(1)
                    if not ch:
                        if buf:
                            self._parse_line(buf.decode("utf-8", errors="replace"), fmt, idx, tot_jobs)
                            buf.clear()
                        break
                    if ch in (b"\r", b"\n"):
                        if buf:
                            self._parse_line(buf.decode("utf-8", errors="replace"), fmt, idx, tot_jobs)
                            buf.clear()
                    else:
                        buf.extend(ch)

                rc = proc.wait()
                with self.lock:
                    self.proc = None
                    if self.phase == "stopped":
                        out_path.unlink(missing_ok=True)
                        self.running = False
                        return
                    if rc != 0 or not out_path.is_file():
                        self.elapsed_s = time.monotonic() - self.start_ts
                        self.running = False
                        self.phase = "error"
                        self.error = f"tela quantize จบการทำงานด้วยรหัส {rc}"
                        self.message = f"✖ แปลงโมเดลไม่สำเร็จ: {out_path.name} (Exit {rc})"
                        return
                    done_names.append(out_path.name)
                    sz_gb = out_path.stat().st_size / 1e9
                    self._append_log(f"✓ [{idx}/{tot_jobs}] แปลงสำเร็จ: {out_path.name} ({sz_gb:.2f} GB)")

            with self.lock:
                self.elapsed_s = time.monotonic() - self.start_ts
                self.running = False
                self.phase = "done"
                self.percent = 100
                if tot_jobs == 1:
                    sz_gb = prepared_jobs[0][1].stat().st_size / 1e9
                    self.message = f"✓ แปลงโมเดลสำเร็จ: {done_names[0]} ({sz_gb:.2f} GB ใน {self.elapsed_s:.1f} วินาที)"
                else:
                    self.message = f"✓ แปลงโมเดลอัตโนมัติครบ {tot_jobs} โมเดลสำเร็จ! (ใช้เวลา {self.elapsed_s:.1f} วินาที)"
                self._append_log(self.message)
        except Exception as exc:
            with self.lock:
                self.running = False
                self.proc = None
                self.phase = "error"
                self.error = str(exc)
                self.message = f"✖ ข้อผิดพลาด: {exc}"

    def _parse_line(self, raw: str, fmt: str, job_idx: int = 1, tot_jobs: int = 1) -> None:
        clean = ANSI_RE.sub("", raw).strip()
        if not clean:
            return
        with self.lock:
            m_blk = re.search(r"(\d+)\s*/\s*(\d+)", clean)
            if m_blk:
                cur, tot = int(m_blk.group(1)), max(1, int(m_blk.group(2)))
                if 10 <= tot <= 5000 and cur <= tot:
                    sub_frac = (cur / tot) * 0.92 + 0.04
                    overall_pct = min(98, max(3, round(((job_idx - 1 + sub_frac) / max(1, tot_jobs)) * 100)))
                    self.percent = max(self.percent, overall_pct)
                    prefix_lbl = f"[{job_idx}/{tot_jobs}] " if tot_jobs > 1 else ""
                    self.message = f"{prefix_lbl}กำลังคำนวณบีบอัด {fmt.upper()} : {cur} / {tot} ({self.percent}%)"
            self._append_log(clean)


QUANT_MGR = QuantizeManager()
atexit.register(QUANT_MGR.stop)


# ---------------------------------------------------------------------------
# Video Frame Extractor for Interactive Canvas Mask Painter
# ---------------------------------------------------------------------------
def extract_first_frame_for_mask(media_path_str: str) -> dict:
    p = Path((media_path_str or "").strip())
    if not p.is_file():
        return {"ok": False, "error": f"ไม่พบไฟล์ต้นฉบับ: {media_path_str}"}

    ext = p.suffix.lower()
    if ext in {".png", ".jpg", ".jpeg", ".webp"}:
        # Ensure accessible under /media/
        try:
            rel = p.resolve().relative_to(OUTPUT_DIR.resolve()).as_posix()
            url = "/media/" + "/".join(urllib.parse.quote(seg) for seg in rel.split("/"))
        except Exception:
            dst = UPLOAD_DIR / f"canvas_frame_{int(p.stat().st_mtime)}_{p.name}"
            if not dst.is_file():
                shutil.copy2(p, dst)
            url = "/media/_uploads/" + urllib.parse.quote(dst.name)
        return {"ok": True, "frame_url": url, "source_kind": "image"}

    # Video -> extract frame 0 with ffmpeg
    st = p.stat()
    digest = hashlib.sha1(f"{p.resolve()}|{st.st_size}|{st.st_mtime_ns}".encode("utf-8")).hexdigest()[:14]
    frame_png = UPLOAD_DIR / f"mask_guide_{digest}.png"
    if not frame_png.is_file():
        ffmpeg_bin = _resolve_local_media_tool("ffmpeg")
        proc = subprocess.run(
            [ffmpeg_bin, "-y", "-loglevel", "error", "-i", str(p), "-frames:v", "1", str(frame_png)],
            capture_output=True,
            text=True,
            timeout=20.0,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if proc.returncode != 0 or not frame_png.is_file():
            return {"ok": False, "error": f"ดึงเฟรมจากวิดีโอไม่สำเร็จ: {(proc.stderr or '').strip()}"}
    return {
        "ok": True,
        "frame_url": "/media/_uploads/" + urllib.parse.quote(frame_png.name),
        "source_kind": "video",
    }


# ---------------------------------------------------------------------------
# Render Job Runner & Live HUD Telemetry Parser
# ---------------------------------------------------------------------------
PIKA_6STEP_KNOTS = "1.0,0.972973,0.923077,0.8,0.571429,0.333333,0.0"
VIGGLE_REMAKE_6STEP_KNOTS = "1.0,0.990476,0.965243,0.923077,0.8,0.631579,0.0"
VIGGLE_EDIT_6STEP_KNOTS = "1.0,0.983607,0.96,0.923077,0.857143,0.705882,0.0"
LATENT_UPSCALER_3D_NAME = "minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors"

ASPECT_RATIOS_MAP = {
    "16:9": 16.0 / 9.0,
    "9:16": 9.0 / 16.0,
    "1:1": 1.0,
    "21:9": 21.0 / 9.0,
    "2.37:1": 21.0 / 9.0,
}


def parse_aspect_ratio_value(aspect: str) -> float:
    s = str(aspect or "").strip()
    if s in ASPECT_RATIOS_MAP:
        return ASPECT_RATIOS_MAP[s]
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[:/xX]\s*(\d+(?:\.\d+)?)\s*$", s)
    if m:
        w_f = float(m.group(1))
        h_f = float(m.group(2))
        if w_f > 0 and h_f > 0:
            return max(0.15, min(7.0, w_f / h_f))
    return 16.0 / 9.0


def mp_to_aligned_wh(mp: float, aspect: str, align: int = 32) -> tuple[int, int]:
    ratio = parse_aspect_ratio_value(aspect)
    target_pixels = max(0.05, float(mp)) * 1024.0 * 1024.0
    h_raw = (target_pixels / ratio) ** 0.5
    w_raw = h_raw * ratio
    w = max(64, int(round(w_raw / align) * align))
    h = max(64, int(round(h_raw / align) * align))
    return w, h


H3_WINDOW_OVERLAP = 22
H3_WINDOW_MIN = 141
H3_WINDOW_MAX = 362


def seconds_to_h3_frames(sec: float) -> int:
    raw = max(5, round(sec * 24.0))
    k = max(0, round((raw - 5) / 17.0))
    return 17 * k + 5


def min_windows_for_h3_frames(frames: int) -> int:
    f = max(5, int(frames))
    if f <= H3_WINDOW_MAX:
        return 1
    stride_max = H3_WINDOW_MAX - H3_WINDOW_OVERLAP  # 340 frames (~14.17s)
    return 1 + math.ceil((f - H3_WINDOW_MAX) / stride_max)


def compute_window_frames_for_beats(frames: int, beat_count: int) -> int:
    """
    Compute an H3 temporal-grid (17*k + 5) window size in [141, 362] so that `beat_count`
    prompt beats map cleanly 1-to-1 onto sliding windows (overlap = 22 frames) without
    collapsing to a single pass or creating tiny leftover tail loops.
    """
    f = max(5, int(frames))
    b = max(1, int(beat_count))
    if b <= 1:
        return H3_WINDOW_MAX if f > H3_WINDOW_MAX else H3_WINDOW_MIN

    # Exact coverage target: W + (b - 1) * (W - overlap) >= f  =>  W >= (f + overlap*(b-1)) / b
    raw_w = (f + H3_WINDOW_OVERLAP * (b - 1)) / b
    k = math.ceil((raw_w - 5.0) / 17.0)
    win_f = 17 * k + 5
    win_f = max(H3_WINDOW_MIN, min(H3_WINDOW_MAX, win_f))

    # Ensure windowing actually activates when the user explicitly split beats on a clip > 141f
    if f > H3_WINDOW_MIN and win_f >= f:
        k_under = max(8, math.floor((f - 1 - 5) / 17.0))
        win_f = max(H3_WINDOW_MIN, min(H3_WINDOW_MAX, 17 * k_under + 5))
    return win_f


def _resolve_int8_fallback_for_dwd(checkpoint: str, ckpt_formats: dict[str, str]) -> tuple[str, str]:
    """
    `--dwd-adapter` requires an INT8 / BF16 base checkpoint (typically FL2VA or Ref2VA INT8).
    If the user currently has a 4-bit NVFP4/INT4 checkpoint selected, resolve a matching ComfyUI INT8 checkpoint.
    """
    fmt = ckpt_formats.get(checkpoint, "").upper()
    if not fmt:
        low = checkpoint.lower()
        fmt = "NVFP4" if "nvfp4" in low else ("INT4" if "int4" in low else "INT8")
    if fmt not in {"NVFP4", "INT4", "W4A4"}:
        return checkpoint, ""

    mapped = metadata_bridge.NVFP4_TO_COMFY_HINT.get(checkpoint, "")
    candidates = [
        "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
        mapped,
        "Minimax-h3_Singularity_ref2va_v2_pruned_int8_convrot_r2.safetensors",
        "Minimax-h3_Singularity_ref2va_Pruned_v1.3_int8.safetensors",
    ]
    for c in candidates:
        if c and (COMFY_MODELS / "diffusion_models" / c).is_file():
            return (
                c,
                f"⚡ โหมดพรีวิวด่วน DWD ต้องใช้ฐานโมเดล INT8 — ระบบสลับจาก '{checkpoint}' เป็น '{c}' เฉพาะรอบนี้ให้อัตโนมัติ",
            )
    for name, c_fmt in ckpt_formats.items():
        if c_fmt.upper() in {"INT8", "BF16"} and "image" not in name.lower():
            return (
                name,
                f"⚡ โหมดพรีวิวด่วน DWD ต้องใช้ฐานโมเดล INT8 — ระบบสลับเป็น '{name}' เฉพาะรอบนี้ให้อัตโนมัติ",
            )
    return checkpoint, ""


class RenderManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.running = False
        self.using_warm_engine = False
        self.phase = "idle"
        self.phase_text = "พร้อมเรนเดอร์"
        self.step = 0
        self.total_steps = 0
        self.percent = 0
        self.start_ts = 0.0
        self.elapsed_s = 0.0
        self.eta_s: float | None = None
        self.sec_per_step: float | None = None
        self.command_str = ""
        self.logs: list[str] = []
        self.live_hud_summary = ""
        self.output_path = ""
        self.output_url = ""
        self.output_kind = "video"
        self.output_size_label = ""
        self.error_msg = ""
        self._live_preview_enabled = True
        self._live_preview_png = b""
        self._live_preview_seq = 0
        self._kitty_b64_chunks: list[str] = []
        self._kitty_meta: dict[str, str] = {}
        self.batch_index = 1
        self.batch_total = 1

    def _append_log(self, line: str) -> None:
        line = line.strip()
        if not line:
            return
        if self.logs and self.logs[-1] == line:
            return
        self.logs.append(line)
        if len(self.logs) > 400:
            self.logs = self.logs[-400:]

    def snapshot(self) -> dict:
        with self.lock:
            elapsed = (time.monotonic() - self.start_ts) if self.running and self.start_ts > 0 else self.elapsed_s
            eta = self.eta_s
            if self.running and self.phase == "sample" and self.sec_per_step and self.total_steps > 0:
                rem_steps = max(0, self.total_steps - self.step)
                eta = rem_steps * self.sec_per_step
            logs_out = list(self.logs)
            if self.live_hud_summary:
                logs_out.append("▶ " + self.live_hud_summary)
            out_exists = bool(self.output_path and Path(self.output_path).is_file())
            disp_phase_text = self.phase_text
            if self.batch_total > 1 and self.running and not disp_phase_text.startswith("[รอบ "):
                disp_phase_text = f"[รอบ {self.batch_index}/{self.batch_total}] {disp_phase_text}"
            return {
                "running": self.running,
                "using_warm_engine": self.using_warm_engine,
                "phase": self.phase,
                "phase_text": disp_phase_text,
                "step": self.step,
                "total_steps": self.total_steps,
                "percent": self.percent,
                "batch_index": self.batch_index,
                "batch_total": self.batch_total,
                "elapsed_s": round(elapsed, 1),
                "eta_s": round(eta, 1) if eta is not None else None,
                "sec_per_step": round(self.sec_per_step, 2) if self.sec_per_step is not None else None,
                "command": self.command_str,
                "logs": logs_out[-160:],
                "output_path": self.output_path if out_exists else "",
                "output_url": self.output_url if out_exists else "",
                "output_kind": self.output_kind,
                "output_size_label": self.output_size_label,
                "live_preview_seq": self._live_preview_seq,
                "error": self.error_msg,
            }

    def get_live_preview_png(self) -> bytes:
        with self.lock:
            return self._live_preview_png

    def _ingest_kitty_graphics(self, raw_line: str) -> None:
        if "\x1b_G" not in raw_line:
            return
        for m in KITTY_GFX_RE.finditer(raw_line):
            ctrl_str, b64_part = m.group(1), m.group(2)
            kv: dict[str, str] = {}
            for pair in ctrl_str.split(","):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    kv[k.strip()] = v.strip()
            if kv:
                # Start of a new transmission when action a=T/t or format f= is present
                if "f" in kv or kv.get("a") in {"T", "t"}:
                    self._kitty_b64_chunks = []
                    self._kitty_meta = dict(kv)
                else:
                    self._kitty_meta.update(kv)
            if b64_part:
                self._kitty_b64_chunks.append(b64_part)
            more = kv.get("m", "0")
            if more == "0" and self._kitty_b64_chunks:
                full_b64 = "".join(self._kitty_b64_chunks)
                meta = dict(self._kitty_meta)
                self._kitty_b64_chunks = []
                self._kitty_meta = {}
                try:
                    raw_payload = base64.b64decode(full_b64)
                    fmt_code = meta.get("f", "32")
                    comp = meta.get("o", "")
                    if comp == "z":
                        raw_payload = zlib.decompress(raw_payload)
                    png_bytes = b""
                    if fmt_code == "100" or raw_payload.startswith(b"\x89PNG"):
                        png_bytes = raw_payload
                    elif fmt_code in {"24", "32"}:
                        w_px = int(meta.get("s") or 0)
                        h_px = int(meta.get("v") or 0)
                        ch = 4 if fmt_code == "32" else 3
                        png_bytes = _encode_raw_rgb_to_png(raw_payload, w_px, h_px, ch)
                    if png_bytes:
                        with self.lock:
                            self._live_preview_png = png_bytes
                            self._live_preview_seq += 1
                except Exception:
                    pass

    def stop(self) -> dict:
        with self.lock:
            if not self.running:
                return {"ok": True, "stopped": False}
            p = self.proc
            was_warm = self.using_warm_engine
            self.phase = "stopped"
            self.phase_text = "หยุดการเรนเดอร์แล้ว"

        if was_warm:
            WARM_MGR.stop()
        elif p:
            _terminate_process_tree(p)

        with self.lock:
            self.running = False
            self.using_warm_engine = False
            self.proc = None
            self.elapsed_s = time.monotonic() - self.start_ts if self.start_ts > 0 else 0.0
            self._append_log("■ ผู้ใช้สั่งหยุดการเรนเดอร์ (Process terminated)")
        return {"ok": True, "stopped": True}

    def start_render(self, payload: dict, ckpt_formats: dict[str, str]) -> dict:
        with self.lock:
            if self.running:
                return {"ok": False, "error": "กำลังเรนเดอร์งานอื่นอยู่ กรุณารอหรือกดหยุดก่อนครับ"}
            if QUANT_MGR.running:
                return {"ok": False, "error": "ระบบกำลังแปลงโมเดล NVFP4/INT4 อยู่ กรุณารอให้แปลงเสร็จก่อนครับ"}

            tab = payload.get("tab", "ref2va")
            checkpoint = (payload.get("checkpoint") or "").strip()
            if not checkpoint:
                return {"ok": False, "error": "กรุณาเลือกโมเดลหลัก (Checkpoint)"}

            is_ideogram_ckpt = "ideogram" in checkpoint.lower() or (
                tab == "image" and str(payload.get("image_engine") or "").strip().lower() == "ideogram"
            )
            if is_ideogram_ckpt:
                tab = "image"

            video_tool_mode = (payload.get("video_tool_mode") or "off").strip().lower()
            if tab == "image" or is_ideogram_ckpt or video_tool_mode not in {"extend", "dub"}:
                video_tool_mode = "off"
            dub_enabled = video_tool_mode == "dub"
            extend_enabled = video_tool_mode == "extend"

            storyboard_enabled = (
                bool(payload.get("storyboard_enabled", False))
                and tab != "image"
                and not is_ideogram_ckpt
                and not dub_enabled
                and not extend_enabled
            )
            raw_shots = payload.get("shots") if storyboard_enabled else []
            valid_shots = []
            batch_prompt_mode = str(payload.get("batch_prompt_mode") or "same").strip().lower()
            if batch_prompt_mode not in {"same", "list", "concept"}:
                batch_prompt_mode = "same"
            batch_prompts: list[str] = []
            if storyboard_enabled:
                if not isinstance(raw_shots, list) or not raw_shots:
                    return {"ok": False, "error": "โหมด Storyboard หลายช็อต ต้องมีอย่างน้อย 1 ช็อตครับ"}
                for idx_s, sh in enumerate(raw_shots, 1):
                    sp = str((sh or {}).get("prompt") or "").strip()
                    if not sp:
                        return {"ok": False, "error": f"กรุณาใส่คำสั่งบรรยาย (Prompt) ในช็อตที่ {idx_s} ครับ"}
                    s_dur = max(2.0, min(30.0, float((sh or {}).get("duration_s") or 5)))
                    s_chain = bool((sh or {}).get("chain", idx_s > 1))
                    s_seed_raw = (sh or {}).get("seed")
                    shot_entry: dict = {
                        "prompt": sp,
                        "frames": seconds_to_h3_frames(s_dur),
                        "duration_s": s_dur,
                        "chain": s_chain if idx_s > 1 else False,
                    }
                    if s_seed_raw not in (None, "", -1, "-1"):
                        try:
                            sv = int(s_seed_raw)
                            if sv >= 0:
                                shot_entry["seed"] = sv
                        except Exception:
                            pass
                    valid_shots.append(shot_entry)
                prompt = valid_shots[0]["prompt"]
            else:
                if batch_prompt_mode in {"list", "concept"}:
                    raw_bp = payload.get("batch_prompts")
                    if isinstance(raw_bp, list):
                        batch_prompts = [str(p or "").strip() for p in raw_bp if str(p or "").strip()]
                    elif (payload.get("prompt") or "").strip():
                        batch_prompts = h3_compiler.parse_multi_prompt_items(str(payload.get("prompt") or ""))
                if batch_prompts:
                    prompt = batch_prompts[0]
                else:
                    prompt = (payload.get("prompt") or "").strip()
                    if not prompt:
                        return {"ok": False, "error": "กรุณาใส่คำสั่งบรรยาย (Prompt)"}

            prompt_neg = (payload.get("prompt_neg") or "").strip()

            # Check DWD adapter early (may switch NVFP4 -> ComfyUI INT8 base)
            dwd_raw = (payload.get("dwd_adapter") or "").strip()
            dwd_resolved = ""
            dwd_note = ""
            if dwd_raw and tab != "image":
                dwd_resolved = ensure_ascii_path_for_tela(resolve_lora_path(dwd_raw))
                checkpoint, dwd_note = _resolve_int8_fallback_for_dwd(checkpoint, ckpt_formats)

            ckpt_fmt = ckpt_formats.get(checkpoint, "").upper()
            if not ckpt_fmt:
                low_c = checkpoint.lower()
                ckpt_fmt = "NVFP4" if "nvfp4" in low_c else ("INT4" if "int4" in low_c else "INT8")
            is_prequant_4bit = ckpt_fmt in {"NVFP4", "INT4", "W4A4"}

            prompt_file = RUNTIME_DIR / "_last_prompt.txt"
            prompt_neg_file = RUNTIME_DIR / "_last_prompt_neg.txt"
            storyboard_file = RUNTIME_DIR / "_last_storyboard.json"
            extra_notes: list[str] = []
            if dwd_note:
                extra_notes.append(dwd_note)

            remake_mode = (bool(payload.get("remake_mode", False)) or ("viggle" in checkpoint.lower())) and tab != "image"
            if remake_mode and "viggle" not in checkpoint.lower():
                swap_ckpt = next(
                    (k for k in ckpt_formats.keys() if "viggle" in k.lower() and "edit" not in k.lower()),
                    "",
                )
                if swap_ckpt:
                    checkpoint = swap_ckpt
                    ckpt_fmt = ckpt_formats.get(checkpoint, "").upper()
                    if not ckpt_fmt:
                        low_c = checkpoint.lower()
                        ckpt_fmt = "NVFP4" if "nvfp4" in low_c else ("INT4" if "int4" in low_c else "INT8")
                    is_prequant_4bit = ckpt_fmt in {"NVFP4", "INT4", "W4A4"}
                    extra_notes.append(f"🎭 สลับโมเดลหลักเป็น '{checkpoint}' สำหรับโหมด Viggle Remake ให้อัตโนมัติ")
                else:
                    return {
                        "ok": False,
                        "error": "โหมดสลับตัวละคร (Viggle Remake) ต้องใช้ไฟล์โมเดล 'viggle-remake-swap' เท่านั้น (โมเดล H3 ปกติจะมองไม่เห็นรูปตัวละครและคายคลิปเดิมออกมา) — กดดาวน์โหลดฟรีได้ที่เมนู ⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล → 🎭 Viggle สลับตัวละคร ครับ",
                    }
            pins_csv = (payload.get("pins") or "").strip() if tab != "image" else ""
            try:
                keyframe_until = float(payload.get("keyframe_until") or (0.9 if remake_mode else 0.0))
            except Exception:
                keyframe_until = 0.0

            cmd = [str(TELA_EXE), "render"]
            serve_options: list[str] = []

            if remake_mode:
                cmd += ["--preset", "viggle-remake"]
                serve_options.append("remake=on")
            cmd += ["--checkpoint", checkpoint]

            quant_preset = (payload.get("quant_preset") or "auto").strip()
            if dwd_resolved and quant_preset.startswith("nvfp4"):
                quant_preset = "int8"
            elif is_prequant_4bit and not dwd_resolved and quant_preset in {"int8", "w4a8"}:
                quant_preset = "auto"
                extra_notes.append(f"ℹ โมเดล '{checkpoint}' เป็นไฟล์ 4-Bit ({ckpt_fmt}) อยู่แล้ว — ปรับความแม่นยำจาก '{payload.get('quant_preset')}' เป็น 'auto' ให้อัตโนมัติ")

            text_quant = (payload.get("text_quant") or "auto").strip().lower()
            vae_video_dec = (payload.get("vae_video_dec") or "auto").strip().lower()

            # Resolve optional Plato Key + Compact Qwen3-VL (2B / 4B / 8B) Encoder (Recommended Default: 'auto_plato')
            # IMPORTANT: Plato Key 2B/8B linear Ridge projection was calibrated on English prompts and scrambles Thai
            # speech phonemes inside <d>[Thai] ...</d>. Whenever Thai speech/dialogue is detected in video mode and a
            # genuine Qwen3-VL 32B-MiniMax-H3 text encoder is installed on disk, auto-bypass Plato Key and use 32B!
            plato_mode = (payload.get("plato_mode") or "auto_plato").strip().lower()
            active_plato_pair: dict | None = None
            explicit_32b_te_path = ""
            if not is_ideogram_ckpt:
                installed_plato, has_32b_on_disk = discover_plato_pairs()
                all_prompt_texts = "\n".join(
                    [prompt]
                    + [str(sh.get("prompt") or "") for sh in valid_shots]
                    + [str(bp or "") for bp in batch_prompts]
                )
                req_audio_mode = (payload.get("audio_mode") or "generate").strip().lower()
                has_thai_speech = (
                    tab != "image"
                    and req_audio_mode != "none"
                    and bool(
                        re.search(
                            r"<d>\s*\[(?:Thai|TH|ไทย)\]|<d>[^<]*[\u0E00-\u0E7F]|[\"“][^\"”]*[\u0E00-\u0E7F]|(?:พูดว่า|บอกว่า|ถามว่า|ตอบว่า|คุยกัน)",
                            all_prompt_texts,
                            flags=re.IGNORECASE,
                        )
                    )
                )

                found_32b_files: list[Path] = []
                for r_te in (TELA_MODELS, COMFY_MODELS):
                    if r_te and (r_te / "text_encoders").is_dir():
                        for f_te in sorted((r_te / "text_encoders").glob("*.safetensors")):
                            low_te = f_te.name.lower()
                            if "qwen" in low_te and "32b" in low_te and f_te.stat().st_size > 500 * 1024 * 1024:
                                found_32b_files.append(f_te)

                sys_ram_gb_te = float(HW_MON.snapshot().get("ram_total_gb") or 0.0)
                can_fit_int8_32b = sys_ram_gb_te == 0.0 or sys_ram_gb_te >= 30.0

                def _pick_best_32b_encoder_path(prefer_full_precision: bool = False) -> str:
                    if not found_32b_files:
                        return ""
                    if (not is_prequant_4bit) or (prefer_full_precision and can_fit_int8_32b):
                        pref = next(
                            (f for f in found_32b_files if any(q in f.name.lower() for q in ("int8", "fp8", "bf16"))),
                            found_32b_files[0],
                        )
                    else:
                        pref = next(
                            (f for f in found_32b_files if any(q in f.name.lower() for q in ("nvfp4", "w4a8", "int4"))),
                            found_32b_files[0],
                        )
                    return ensure_ascii_path_for_tela(str(pref))

                if plato_mode == "full_32b":
                    if not has_32b_on_disk:
                        if installed_plato:
                            return {
                                "ok": False,
                                "error": "คุณเลือก '💎 Qwen3-VL 32B เต็มพิกัด' แต่ในเครื่องยังไม่มีไฟล์ Text Encoder 32B (มีเฉพาะชุด Plato Key) — สามารถกดดาวน์โหลดข้อ '3. Qwen3-VL 32B' ได้ที่เมนู ⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล หรือสลับกลับเป็น '🪶 Plato Key' ก่อนเรนเดอร์ครับ",
                            }
                    else:
                        explicit_32b_te_path = _pick_best_32b_encoder_path(prefer_full_precision=True)
                elif plato_mode == "auto_plato" and has_thai_speech and has_32b_on_disk and found_32b_files:
                    # Auto-upgrade Thai speech renders to genuine Qwen3-VL 32B INT8 (matching v1.2.0 / v1.3.0 fidelity!)
                    explicit_32b_te_path = _pick_best_32b_encoder_path(prefer_full_precision=True)
                    extra_notes.append(
                        f"🗣️ ตรวจพบบทพูดภาษาไทย: สลับจาก Plato Key 2B ไปใช้สมองแปลภาษาแท้ Qwen3-VL 32B ({Path(explicit_32b_te_path).name}) อัตโนมัติ เพื่อให้ออกเสียงภาษาไทยชัดเจนไม่เพี้ยน"
                    )
                elif installed_plato:
                    if plato_mode in {"plato_2b", "2b"}:
                        active_plato_pair = next((p for p in installed_plato if p["tier"] == "2b"), installed_plato[0])
                    elif plato_mode in {"plato_8b", "8b"}:
                        active_plato_pair = next((p for p in installed_plato if p["tier"] == "8b"), installed_plato[0])
                    elif plato_mode in {"plato_4b", "4b"}:
                        active_plato_pair = next((p for p in installed_plato if p["tier"] == "4b"), installed_plato[0])
                    elif has_thai_speech:
                        # No 32B installed on disk yet: prefer 8B over 2B if available and notify user
                        active_plato_pair = (
                            next((p for p in installed_plato if p["tier"] == "8b"), None)
                            or next((p for p in installed_plato if p["tier"] == "4b"), None)
                            or installed_plato[0]
                        )
                        extra_notes.append(
                            "⚠️ คำแนะนำเสียงพูดไทย: Plato Key ถูกคาลิเบรตเน้นภาษาอังกฤษ อาจทำให้พูดไทยเพี้ยน — แนะนำดาวน์โหลดไฟล์ 'Qwen3-VL 32B' เพิ่มที่เมนู ⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล เพื่อให้พูดไทยชัดเหมือน v1.3.0 ครับ"
                        )
                    else:
                        # auto_plato (non-Thai-speech / silent): prefer 2B first for fastest/lowest-RAM starter experience
                        active_plato_pair = (
                            next((p for p in installed_plato if p["tier"] == "2b"), None)
                            or next((p for p in installed_plato if p["tier"] == "8b"), None)
                            or installed_plato[0]
                        )
                elif found_32b_files:
                    explicit_32b_te_path = _pick_best_32b_encoder_path(prefer_full_precision=has_thai_speech)

            quant_list: list[str] = []
            if is_ideogram_ckpt:
                # Ideogram 4.6 supports dit=int8|bf16 and defaults text=bf16 in tela v0.5.26 unless text=int8 is passed
                ideo_roots = [TELA_MODELS]
                if COMFY_MODELS and COMFY_MODELS.is_dir() and COMFY_MODELS != TELA_MODELS:
                    ideo_roots.append(COMFY_MODELS)
                q8_candidates: list[Path] = []
                flux2_found = False
                for mr in ideo_roots:
                    te_dir = mr / "text_encoders"
                    if te_dir.is_dir():
                        for fp in sorted(te_dir.glob("*qwen*8b*.safetensors")):
                            if fp.is_file() and fp.stat().st_size > 1024 * 1024:
                                q8_candidates.append(fp)
                    for vd_sub in ("vae", "vae_approx"):
                        vp = mr / vd_sub / "flux2-vae.safetensors"
                        if vp.is_file() and vp.stat().st_size > 1024 * 1024:
                            flux2_found = True
                if not q8_candidates or not flux2_found:
                    missing_parts = []
                    if not q8_candidates:
                        missing_parts.append("qwen3vl_8b_int8_convrot.safetensors (Text Encoder)")
                    if not flux2_found:
                        missing_parts.append("flux2-vae.safetensors (VAE)")
                    return {
                        "ok": False,
                        "error": f"โมเดล Ideogram 4.6 ยังขาดไฟล์ประกอบ: {', '.join(missing_parts)} — สามารถกดดาวน์โหลดให้ครบชุด 3 ไฟล์ได้ที่เมนู ⚙ ตั้งค่าระบบ/โมเดล ครับ",
                    }
                ideo_dit_q = "bf16" if ("bf16" in checkpoint.lower() and quant_preset == "bf16") else "int8"
                has_q8_int8 = any("int8" in p.name.lower() or "fp8" in p.name.lower() for p in q8_candidates)
                has_q8_bf16 = any("bf16" in p.name.lower() for p in q8_candidates)
                if text_quant == "bf16" and has_q8_bf16:
                    ideo_txt_q = "bf16"
                elif has_q8_int8:
                    ideo_txt_q = "int8"
                else:
                    ideo_txt_q = "bf16"
                quant_list = [f"dit={ideo_dit_q}", f"text={ideo_txt_q}"]
            else:
                if quant_preset == "nvfp4":
                    quant_list = ["dit=nvfp4"]
                elif quant_preset == "nvfp4a8":
                    quant_list = ["dit=nvfp4a8"]
                elif quant_preset == "nvfp4_fp4attn":
                    quant_list = ["dit=nvfp4", "attn=fp4"]
                elif quant_preset == "nvfp4a8_fp4attn":
                    quant_list = ["dit=nvfp4a8", "attn=fp4"]
                elif quant_preset == "w4a8":
                    quant_list = ["dit=w4a8"]
                elif quant_preset == "int8":
                    quant_list = ["dit=int8"]
                elif quant_preset == "bf16":
                    quant_list = ["dit=bf16"]

                eff_text_quant = text_quant
                if not active_plato_pair and eff_text_quant == "auto" and explicit_32b_te_path:
                    te_low = Path(explicit_32b_te_path).name.lower()
                    if "int8" in te_low or "fp8" in te_low:
                        eff_text_quant = "int8"
                    elif "bf16" in te_low or "fp16" in te_low:
                        eff_text_quant = "bf16"
                if not active_plato_pair and eff_text_quant in {"int8", "int4", "w4a8", "w4a16", "nvfp4", "nvfp4a8", "bf16"}:
                    quant_list.append(f"text={eff_text_quant}")
                    text_quant = eff_text_quant

                if tab != "image" and vae_video_dec in {"fp16", "int4", "int8", "int8:bf16"}:
                    quant_list.append(f"vae-video-dec={vae_video_dec}")

            for q in quant_list:
                cmd += ["--quant", q]
                serve_options.append(f"quant={q}")

            if active_plato_pair:
                cli_te_p = ensure_ascii_path_for_tela(active_plato_pair["text_encoder_path"])
                cli_pk_p = ensure_ascii_path_for_tela(active_plato_pair["plato_key_path"])
                cmd += ["--text-encoder", cli_te_p, "--plato-key", cli_pk_p]
                extra_notes.append(
                    f"🪶 ใช้สมองแปลภาษา Plato Key + Qwen3-VL {active_plato_pair['tier'].upper()} ({active_plato_pair['total_gb']} GB) — ประหยัดแรมและอ่าน Prompt ความเร็วสูง"
                )
            elif explicit_32b_te_path:
                cmd += ["--text-encoder", explicit_32b_te_path]
                serve_options.append(f"text-encoder={explicit_32b_te_path}")

            spark_on = bool(payload.get("spark", True))
            if not is_ideogram_ckpt:
                cmd += ["--spark", "on" if spark_on else "off"]
                serve_options.append(f"spark={'on' if spark_on else 'off'}")

            spectral_mode = (payload.get("spectral") or "off").strip().lower()

            step_cache = (payload.get("step_cache") or "off").strip().lower()
            if (
                step_cache in {"liteca", "tea", "taylor", "reuse", "reuse+tea", "reuse+taylor"}
                and not dub_enabled
                and not is_ideogram_ckpt
                and not dwd_resolved
            ):
                cmd += ["--step-cache", step_cache]
                serve_options.append(f"step-cache={step_cache}")

            vram_budget_raw = normalize_vram_budget_spec(payload.get("vram_budget"))
            vram_budget = resolve_effective_vram_budget(vram_budget_raw)
            if vram_budget and vram_budget != "auto" and re.match(r"^\d+(?:gb|mb)$", vram_budget):
                cmd += ["--vram-budget", vram_budget]
                serve_options.append(f"vram-budget={vram_budget}")

            ram_budget = (payload.get("ram_budget") or "auto").strip().lower()
            if ram_budget and ram_budget != "auto" and re.match(r"^\d+(?:gb|mb)$", ram_budget):
                cmd += ["--ram-budget", ram_budget]
                serve_options.append(f"ram-budget={ram_budget}")

            swiglu_quant = (payload.get("swiglu_quant") or "auto").strip().lower()
            if swiglu_quant in {"on", "off"}:
                cmd += ["--swiglu-quant", swiglu_quant]
                serve_options.append(f"swiglu-quant={swiglu_quant}")

            cuda_graph = (payload.get("cuda_graph") or "off").strip().lower()
            if cuda_graph in {"on", "auto"}:
                cmd += ["--cuda-graph", cuda_graph]
                serve_options.append(f"cuda-graph={cuda_graph}")

            # LoRAs — always prepend --lora none so Tela v0.5.26+ presets/default.txt never injects an unrequested default LoRA
            loras = payload.get("loras") or []
            valid_loras = [] if (dwd_resolved and not is_ideogram_ckpt) else [l for l in loras if (l.get("file") or "").strip()]
            for l in valid_loras:
                resolved_lp = Path(resolve_lora_path(l["file"].strip()))
                if resolved_lp.is_file():
                    l_arch = inspect_lora_safetensors_arch(resolved_lp)
                    if l_arch["arch"] == "dwd_adapter":
                        return {
                            "ok": False,
                            "error": f"ไฟล์ '{resolved_lp.name}' เป็นตัวเร่งพรีวิว pi-H3 DWD Adapter (ไม่ใช่ไฟล์ LoRA ปกติ) — กรุณาลบออกจากรายการ LoRA แล้วเลือกจากช่อง 'พรีวิวด่วน pi-H3 DWD' ด้านบนแทนครับ",
                        }
                    if l_arch["arch"] == "upscaler_adapter":
                        return {
                            "ok": False,
                            "error": f"ไฟล์ '{resolved_lp.name}' เป็นตัวเสริมของระบบอัพสเกล TaoMate-RefVSR 2K — กรุณาลบออกจากรายการ LoRA (ระบบจะเรียกใช้อัตโนมัติเมื่อเลือกอัพสเกล TaoMate 2K ครับ)",
                        }
                    if is_ideogram_ckpt:
                        if l_arch["arch"] in {"h3", "other_arch"}:
                            fam_lbl = l_arch["arch_label"] or "คนละสถาปัตยกรรม"
                            return {
                                "ok": False,
                                "error": f"ไฟล์ LoRA '{resolved_lp.name}' เป็นของตระกูล {fam_lbl} (ไม่ใช่ LoRA ที่เทรนสำหรับ Ideogram 4.6) ไม่สามารถใช้ร่วมกับโมเดล Ideogram 4.6 ได้ครับ กรุณาถอดออกจากรายการ LoRA ก่อนเรนเดอร์",
                            }
                    else:
                        if l_arch["arch"] in {"ideogram", "other_arch"}:
                            fam_lbl = l_arch["arch_label"] or "คนละสถาปัตยกรรม"
                            return {
                                "ok": False,
                                "error": f"ไฟล์ LoRA '{resolved_lp.name}' เป็นโมเดลตระกูล {fam_lbl} (ไม่ใช่ LoRA ของ MiniMax-H3) ไม่สามารถใช้เรนเดอร์ร่วมกับโมเดลนี้ได้ครับ กรุณาลบออกจากรายการ LoRA ก่อนเรนเดอร์",
                            }
            cmd += ["--lora", "none"]
            serve_options.append("lora=none")
            for l in valid_loras:
                l_file = ensure_ascii_path_for_tela(resolve_lora_path(l["file"].strip()))
                try:
                    l_str = float(l.get("strength", 1.0))
                except Exception:
                    l_str = 1.0
                l_mode = (l.get("mode") or "auto").strip().lower()
                if is_ideogram_ckpt:
                    eff_mode = "fold"
                elif l_mode.startswith("auto"):
                    eff_mode = "branch" if is_prequant_4bit else "fold"
                elif l_mode in {"fold", "branch", "ref"}:
                    eff_mode = "branch" if (l_mode == "fold" and is_prequant_4bit) else l_mode
                else:
                    eff_mode = "branch" if is_prequant_4bit else "fold"
                spec_l = f"{l_file}:{l_str:g}:{eff_mode}"
                cmd += ["--lora", spec_l]
                serve_options.append(f"lora={spec_l}")

            if dwd_resolved:
                cmd += ["--dwd-adapter", dwd_resolved]
                serve_options.append(f"dwd-adapter={dwd_resolved}")

            # FL2VA Keyframes & Seamless Loop
            seamless_loop = bool(payload.get("seamless_loop", False)) and tab == "t2v"
            first_frame = (payload.get("first_frame") or "").strip()
            last_frame = (payload.get("last_frame") or "").strip()
            if seamless_loop and first_frame:
                last_frame = first_frame
                extra_notes.append("🔁 เปิดโหมด Seamless Loop — ใช้เฟรมเริ่มต้นเป็นเฟรมสุดท้ายเพื่อให้วิดีโอวนลูปไร้รอยต่อ")
            has_keyframes = tab == "t2v" and bool(first_frame or last_frame)

            # RefMods
            if not has_keyframes:
                for rm in payload.get("refmods") or []:
                    rm_name = ensure_ascii_path_for_tela((rm.get("name") or "").strip())
                    if not rm_name:
                        continue
                    try:
                        rm_s = max(0.0, min(1.0, float(rm.get("strength", 1.0))))
                    except Exception:
                        rm_s = 1.0
                    try:
                        rm_c = max(1, min(10, int(rm.get("copies", 1))))
                    except Exception:
                        rm_c = 1
                    rm_spec = f"{rm_name}:{rm_s:g}:{rm_c}"
                    cmd += ["--refmod", rm_spec]
                    serve_options.append(f"refmod={rm_spec}")

            # Reference files + optional per-window scopes (:w0, :w1, :w0-2)
            pics = [p.strip() for p in (payload.get("ref_images") or []) if p and p.strip()]
            vids = [v.strip() for v in (payload.get("ref_videos") or []) if v and v.strip()]
            auds = [a.strip() for a in (payload.get("ref_audios") or []) if a and a.strip()]
            pic_scopes = [str(s or "").strip().lower() for s in (payload.get("ref_image_scopes") or [])]
            vid_scopes = [str(s or "").strip().lower() for s in (payload.get("ref_video_scopes") or [])]

            cli_pics = [normalize_image_ref_for_tela(p) for p in pics]
            cli_vids = [ensure_ascii_path_for_tela(v) for v in vids]
            cli_auds = [ensure_ascii_path_for_tela(a) for a in auds]
            cli_first = normalize_image_ref_for_tela(first_frame) if first_frame else ""
            cli_last = normalize_image_ref_for_tela(last_frame) if last_frame else ""

            snapback_on = bool(payload.get("snapback", True))
            serve_refs: list[str] = []
            if tab == "image" or is_ideogram_ckpt:
                if is_ideogram_ckpt:
                    for p in cli_pics:
                        cmd += ["--ref", p]
                        serve_refs.append(p)
                    if cli_pics:
                        sb_val = "on" if snapback_on else "off"
                        cmd += ["--snapback", sb_val]
                        serve_options.append(f"snapback={sb_val}")
                else:
                    for p in cli_pics:
                        r_spec = f"{p}:0.92mp"
                        cmd += ["--ref", r_spec]
                        serve_refs.append(r_spec)
                    cmd += ["--image-vae", "auto"]
                    serve_options.append("image-vae=auto")
            elif dub_enabled:
                for a in cli_auds:
                    cmd += ["--ref", a]
                    serve_refs.append(a)
            elif tab == "t2v":
                if cli_first:
                    cmd += ["--first-frame", cli_first]
                    serve_options.append(f"first-frame={cli_first}")
                if cli_last:
                    cmd += ["--last-frame", cli_last]
                    serve_options.append(f"last-frame={cli_last}")
                if not has_keyframes:
                    for a in cli_auds:
                        cmd += ["--ref", a]
                        serve_refs.append(a)
            else:
                if remake_mode:
                    if not cli_vids:
                        return {
                            "ok": False,
                            "error": "โหมดสลับตัวละคร (Viggle Remake) ต้องใส่คลิปท่าทางต้นแบบในช่อง '🎬 1. คลิปท่าทางต้นแบบ' ก่อนเริ่มเรนเดอร์ครับ",
                        }
                    if not cli_pics and not (payload.get("refmods") or []):
                        return {
                            "ok": False,
                            "error": "โหมดสลับตัวละคร (Viggle Remake) ต้องใส่ภาพตัวละครที่จะใส่แทนในช่อง '🧑 2. ภาพตัวละครที่จะใส่แทน' ก่อนเริ่มเรนเดอร์ครับ",
                        }
                    # Viggle Remake expects [guide_video, character_sheets...] order
                    for idx_v, v in enumerate(cli_vids):
                        sc = vid_scopes[idx_v] if idx_v < len(vid_scopes) and WIN_SCOPE_RE.match(vid_scopes[idx_v]) else ""
                        v_spec = v + (f":{sc}" if sc else "")
                        cmd += ["--ref", v_spec]
                        serve_refs.append(v_spec)
                    for idx_p, p in enumerate(cli_pics):
                        sc = pic_scopes[idx_p] if idx_p < len(pic_scopes) and WIN_SCOPE_RE.match(pic_scopes[idx_p]) else ""
                        p_spec = p + (f":{sc}" if sc else "")
                        cmd += ["--ref", p_spec]
                        serve_refs.append(p_spec)
                else:
                    for idx_p, p in enumerate(cli_pics):
                        sc = pic_scopes[idx_p] if idx_p < len(pic_scopes) and WIN_SCOPE_RE.match(pic_scopes[idx_p]) else ""
                        p_spec = f"{p}:0.92mp" + (f":{sc}" if sc else "")
                        cmd += ["--ref", p_spec]
                        serve_refs.append(p_spec)
                    for idx_v, v in enumerate(cli_vids):
                        sc = vid_scopes[idx_v] if idx_v < len(vid_scopes) and WIN_SCOPE_RE.match(vid_scopes[idx_v]) else ""
                        v_spec = v + (f":{sc}" if sc else "")
                        cmd += ["--ref", v_spec]
                        serve_refs.append(v_spec)
                    for a in cli_auds:
                        cmd += ["--ref", a]
                        serve_refs.append(a)

            if pins_csv:
                cmd += ["--pins", pins_csv]
                serve_options.append(f"pins={pins_csv}")
                if keyframe_until > 0:
                    cmd += ["--keyframe-until", f"{keyframe_until:g}"]
                    serve_options.append(f"keyframe-until={keyframe_until:g}")

            # Seamless Video Continuation (--extend) & Lossless Video-to-Audio Dubbing (--dub)
            extend_video_path = (payload.get("extend_video_path") or "").strip() if extend_enabled else ""
            dub_video_path = (payload.get("dub_video_path") or "").strip() if dub_enabled else ""
            try:
                extend_anchor_frames = max(0, min(240, int(payload.get("extend_anchor_frames") or 39)))
            except Exception:
                extend_anchor_frames = 39
            extend_no_audio = bool(payload.get("extend_no_audio", False))
            extend_soft = bool(payload.get("extend_soft", False))
            extend_inherit_size = bool(payload.get("extend_inherit_size", True))

            if dub_enabled:
                if not dub_video_path or not Path(dub_video_path).is_file():
                    return {"ok": False, "error": "เปิดโหมดพากย์เสียง/ซาวด์ทับวิดีโอ (--dub) อยู่ กรุณาเลือกไฟล์วิดีโอต้นฉบับ (.mp4) ก่อนครับ"}
                cli_dub = ensure_ascii_path_for_tela(dub_video_path)
                cmd += ["--dub", cli_dub]
                serve_options.append(f"dub={cli_dub}")
                extra_notes.append("🎙️ เปิดโหมดพากย์เสียง/สร้างซาวด์ทับวิดีโอ (--dub) — ล็อกภาพวิดีโอเดิมคมชัด 100% (Lossless Copy)")
            elif extend_enabled:
                if not extend_video_path or not Path(extend_video_path).is_file():
                    return {"ok": False, "error": "เปิดโหมดต่อความยาวคลิป (--extend) อยู่ กรุณาเลือกไฟล์วิดีโอต้นฉบับ (.mp4) ก่อนครับ"}
                cli_ext = ensure_ascii_path_for_tela(extend_video_path)
                ext_mods: list[str] = []
                if extend_anchor_frames > 0:
                    ext_mods.append(str(extend_anchor_frames))
                if extend_no_audio:
                    ext_mods.append("no-audio")
                if extend_soft:
                    ext_mods.append("soft")
                ext_spec = cli_ext + ((":" + ":".join(ext_mods)) if ext_mods else "")
                cmd += ["--extend", ext_spec]
                serve_options.append(f"extend={ext_spec}")
                extra_notes.append(f"⏩ เปิดโหมดต่อความยาววิดีโอ+เสียงไร้รอยต่อ (--extend · เชื่อม {extend_anchor_frames or 'auto'} เฟรม)")

            # Localized Inpainting & FaceFix
            inpaint_enabled = bool(payload.get("inpaint_enabled", False)) and not dub_enabled and not extend_enabled
            canvas_path = (payload.get("canvas_path") or "").strip() if inpaint_enabled else ""
            mask_path = (payload.get("mask_path") or "").strip() if inpaint_enabled else ""
            facefix_on = bool(payload.get("facefix", False)) and inpaint_enabled
            mask_invert = bool(payload.get("mask_invert", False))
            try:
                mask_grow = max(0, min(128, int(payload.get("mask_grow") or 0)))
            except Exception:
                mask_grow = 0
            try:
                mask_feather = max(0, min(128, int(payload.get("mask_feather") if payload.get("mask_feather") is not None else 12)))
            except Exception:
                mask_feather = 12
            try:
                denoise_val = max(0.05, min(1.0, float(payload.get("denoise") if payload.get("denoise") is not None else 1.0)))
            except Exception:
                denoise_val = 1.0
            keep_canvas_audio = bool(payload.get("keep_canvas_audio", True)) and inpaint_enabled

            cli_canvas = ""
            if inpaint_enabled:
                if not canvas_path or not Path(canvas_path).is_file():
                    return {"ok": False, "error": "เปิดโหมดแก้ไขเฉพาะจุด (Inpaint/FaceFix) อยู่ กรุณาเลือกไฟล์ต้นฉบับ (Canvas) ก่อนครับ"}
                if facefix_on and (not mask_path or not Path(mask_path).is_file()):
                    return {"ok": False, "error": "โหมดซ่อมใบหน้า (--facefix) ต้องระบุไฟล์มาสก์ (หรือกดปุ่มวาดมาสก์ระบายทับบริเวณใบหน้า) ก่อนครับ"}
                if facefix_on and (has_keyframes or remake_mode or pins_csv):
                    return {"ok": False, "error": "โหมด --facefix ไม่สามารถใช้ร่วมกับ FL2VA Keyframes, Pins หรือ Viggle Remake ได้ครับ"}

                cli_canvas = ensure_ascii_path_for_tela(canvas_path)
                cmd += ["--canvas", cli_canvas]
                serve_options.append(f"canvas={cli_canvas}")

                if mask_path and Path(mask_path).is_file():
                    cli_mask = ensure_ascii_path_for_tela(mask_path)
                    mods = []
                    if mask_invert:
                        mods.append("invert")
                    if mask_grow > 0:
                        mods.append(f"grow={mask_grow}")
                    if mask_feather > 0:
                        mods.append(f"feather={mask_feather}")
                    m_spec = cli_mask + ((":" + ":".join(mods)) if mods else "")
                    cmd += ["--mask", m_spec, "--diff-diffusion", "auto"]
                    serve_options.append(f"mask={m_spec}")
                    serve_options.append("diff-diffusion=auto")

                cmd += ["--denoise", f"{denoise_val:g}"]
                serve_options.append(f"denoise={denoise_val:g}")
                if facefix_on:
                    cmd += ["--facefix"]
                    serve_options.append("facefix=on")

            # Render stages (1-Stage vs 2-Stage ComfyUI Upscale)
            aspect = (payload.get("aspect") or "16:9").strip()
            try:
                render_stages = int(payload.get("render_stages") or 1)
            except Exception:
                render_stages = 1
            render_stages = 2 if render_stages == 2 else 1

            stage1_mp = 0.50
            stage2_mp = 1.50
            w1 = h1 = 0

            if render_stages == 2:
                if dwd_resolved or storyboard_enabled or inpaint_enabled or remake_mode:
                    return {
                        "ok": False,
                        "error": "ฟีเจอร์ DWD, Storyboard หลายช็อต, Inpaint/FaceFix และ Viggle Remake ทำงานบนเอ็นจิน Tela โหมด '1 ขั้นตอน' กรุณาเลือก '1 ขั้นตอน' ครับ",
                    }
                if valid_loras and any("anyflow2" in l["file"].lower() for l in valid_loras):
                    return {
                        "ok": False,
                        "error": "LoRA ตระกูล AnyFlow2 4-Step ใช้ระบบถอดรหัส Horizon Basis ของเอ็นจิน Tela โหมด '1 ขั้นตอน' กรุณาเลือก '1 ขั้นตอน' ครับ",
                    }
                try:
                    stage1_mp = round(float(payload.get("stage1_mp") or 0.50), 3)
                    stage2_mp = round(float(payload.get("stage2_mp") or 1.50), 3)
                except Exception:
                    return {"ok": False, "error": "กรุณาระบุค่า Megapixel ของ Stage 1 และ Stage 2 เป็นตัวเลขที่ถูกต้องครับ"}
                if stage1_mp < 0.10 or stage1_mp > 12.0:
                    return {"ok": False, "error": "ค่า Megapixel ของ Stage 1 ต้องอยู่ระหว่าง 0.10 ถึง 12.0 MP ครับ"}
                if stage2_mp < stage1_mp:
                    return {"ok": False, "error": f"ค่า Megapixel ของ Stage 2 ({stage2_mp:g} MP) ต้องมากกว่าหรือเท่ากับ Stage 1 ({stage1_mp:g} MP) ครับ"}
                if stage2_mp > 20.0:
                    return {"ok": False, "error": "ค่า Megapixel ของ Stage 2 ต้องไม่เกิน 20.0 MP ครับ"}

                up_candidates = [
                    TELA_MODELS / "latent_upscale_models" / LATENT_UPSCALER_3D_NAME,
                    COMFY_MODELS / "latent_upscale_models" / LATENT_UPSCALER_3D_NAME,
                ]
                if not any(p.is_file() for p in up_candidates):
                    return {
                        "ok": False,
                        "error": f"ไม่พบไฟล์โมเดลขยายภาพ '{LATENT_UPSCALER_3D_NAME}' ใน {COMFY_MODELS / 'latent_upscale_models'}",
                    }

                w1, h1 = mp_to_aligned_wh(stage1_mp, aspect, 32)
                w2, h2 = mp_to_aligned_wh(stage2_mp, aspect, 32)
                w2 = max(w1, w2)
                h2 = max(h1, h2)
                size_clean = f"{w2}x{h2}"
                size_label = f"{w2} × {h2}"
            else:
                size_raw = (payload.get("size") or "1312x736").lower().replace("×", "x").replace(" ", "")
                m_sz = re.match(r"^(\d+)x(\d+)$", size_raw)
                if m_sz:
                    w = max(64, (int(m_sz.group(1)) // 32) * 32)
                    h = max(64, (int(m_sz.group(2)) // 32) * 32)
                    size_clean = f"{w}x{h}"
                    size_label = f"{w} × {h}"
                else:
                    size_clean = "1312x736"
                    size_label = "1312 × 736"

            # Sampler, Steps, Shift, CFG, Seed, CRF, PixFmt, RefCache
            sampler = (payload.get("sampler") or ("piflow" if dwd_resolved else ("euler" if tab != "ref2va" else "lcm"))).strip()
            try:
                steps = max(1, int(payload.get("steps") or 6))
            except Exception:
                steps = 6
            shift = (payload.get("shift") or ("3/3" if tab == "image" else "12/3")).strip()
            try:
                cfg = max(0.0, float(payload.get("cfg") or 1.0))
            except Exception:
                cfg = 1.0
            if dwd_resolved and cfg > 1.0:
                cfg = 1.0
                extra_notes.append("ℹ โหมด DWD บังคับใช้ CFG = 1.0 ตามข้อกำหนดของโมเดล")

            try:
                crf_val = max(0, min(51, int(payload.get("crf") if payload.get("crf") is not None else 16)))
            except Exception:
                crf_val = 16
            pix_fmt = (payload.get("pix_fmt") or "yuv420p").strip().lower()
            if pix_fmt not in {"yuv420p", "yuv444p"}:
                pix_fmt = "yuv420p"

            ref_cache = (payload.get("ref_cache") or "off").strip().lower()
            if ref_cache not in {"off", "auto", "dna", "dna:0,2", "dna:0,3"}:
                ref_cache = "off"

            try:
                seed = int(payload.get("seed") if payload.get("seed") is not None else -1)
            except Exception:
                seed = -1
            actual_seed = (secrets.randbelow(9000000000) + 1000000000) if seed < 0 else seed

            is_h3_image_ckpt = "h3_image" in checkpoint.lower() or "h3-image" in checkpoint.lower()
            audio_mode = "none"
            audio_lock_range = ""
            window_blend = (payload.get("window_blend") or "auto").strip()
            try:
                dur_s = max(1.0, min(120.0, float(payload.get("duration_s") or 6)))
            except Exception:
                dur_s = 6.0
            is_windowed = False
            video_codec = (payload.get("video_codec") or "libx264").strip().lower()
            if video_codec not in {"libx264", "h264_nvenc", "auto"}:
                video_codec = "libx264"

            # Pro Feature Set A + Set B server-side verification
            if not is_pro_unlocked():
                is_longtake_req = (
                    tab != "image"
                    and not is_h3_image_ckpt
                    and not is_ideogram_ckpt
                    and not storyboard_enabled
                    and not dub_enabled
                    and (
                        dur_s > 15.5
                        or int(payload.get("frames") or seconds_to_h3_frames(dur_s)) > seconds_to_h3_frames(15.5)
                    )
                )
                uses_pro_feature = (
                    is_longtake_req
                    or storyboard_enabled
                    or extend_enabled
                    or dub_enabled
                    or inpaint_enabled
                    or facefix_on
                    or remake_mode
                    or "viggle" in checkpoint.lower()
                )
                if uses_pro_feature:
                    return {
                        "ok": False,
                        "pro_locked": True,
                        "error": "ฟีเจอร์นี้อยู่ในชุด Pro (ปลดล็อกฟรีถาวรเมื่อกดติดตามเพจ Khumsub Reel) กรุณากดปลดล็อกบนหน้าเว็บก่อนเริ่มเรนเดอร์ครับ",
                    }

            if tab == "image" or is_h3_image_ckpt or is_ideogram_ckpt:
                frames = 1
                out_kind = "image"
                ts = next_output_prefix(OUTPUT_DIR)
                ideo_sfx = "_ideogram" if is_ideogram_ckpt else ""
                target_out = OUTPUT_DIR / f"{ts}{ideo_sfx}_s{actual_seed}.png"
            elif dub_enabled:
                out_kind = "video"
                frames = 0
                audio_mode = "generate"
                ts = next_output_prefix(OUTPUT_DIR)
                target_out = OUTPUT_DIR / f"{ts}_dub_s{actual_seed}.mp4"
            else:
                out_kind = "video"
                if storyboard_enabled:
                    frames = sum(int(sh["frames"]) for sh in valid_shots)
                    dur_s = round(frames / 24.0, 1)
                else:
                    max_allowed_frames = seconds_to_h3_frames(120.0)
                    frames = min(max_allowed_frames, max(5, int(payload.get("frames") or seconds_to_h3_frames(dur_s))))

                audio_mode = (payload.get("audio_mode") or "generate").strip()
                audio_lock_range_raw = (payload.get("audio_lock_range") or "").strip().lower().replace(" ", "")
                audio_lock_range = ""
                m_alr = re.match(r"^(\d+(?:\.\d+)?)(ms|s)?-(\d+(?:\.\d+)?)(ms|s)?$", audio_lock_range_raw)
                if m_alr:
                    u1 = m_alr.group(2) or "s"
                    u2 = m_alr.group(4) or u1
                    audio_lock_range = f"{m_alr.group(1)}{u1}-{m_alr.group(3)}{u2}"
                if cli_canvas and keep_canvas_audio and Path(cli_canvas).suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}:
                    aud_arg = cli_canvas
                    if audio_lock_range:
                        aud_arg = f"{cli_canvas}:{audio_lock_range}"
                    cmd += ["--audio", aud_arg]
                    serve_options.append(f"audio={aud_arg}")
                else:
                    if audio_mode == "forced" and not vids and len(auds) != 1 and not remake_mode:
                        audio_mode = "generate"
                    if len(auds) >= 2 and audio_mode == "forced":
                        audio_mode = "generate"
                    aud_arg = audio_mode
                    if audio_mode == "forced" and audio_lock_range:
                        aud_arg = f"forced:{audio_lock_range}"
                    cmd += ["--audio", aud_arg]
                    serve_options.append(f"audio={aud_arg}")

                if auds and audio_mode == "generate" and not has_keyframes and not storyboard_enabled:
                    low_ck = checkpoint.lower()
                    if "fl2va" in low_ck and "ref2va" not in low_ck and "hybrid" not in low_ck and "omniref" not in low_ck:
                        extra_notes.append(
                            f"⚠ คำเตือน: โมเดล '{checkpoint}' เป็นรุ่น FL2VA ล้วน (ไม่ได้เทรนโคลนเสียง <Audio 1>) — "
                            "แนะนำให้เลือกโมเดลตระกูล ref2va เพื่อโคลนเสียงครับ"
                        )
                    patched_p, did_bind = h3_compiler.ensure_audio_ref_bindings(prompt, len(auds))
                    if did_bind:
                        prompt = patched_p
                        extra_notes.append(
                            f"🔊 ผูกต้นแบบเสียงโคลน <Audio 1..{len(auds)}> เข้ากับตัวละคร (S1) ตามโครงสร้าง 4 จุดให้อัตโนมัติแล้ว"
                        )

                # Windowing logic & multistep / CFG / DWD guards
                raw_beats = (
                    [s.strip() for s in re.split(r"\s*\|\|\s*", prompt) if s.strip()]
                    if (not storyboard_enabled and "||" in prompt)
                    else []
                )
                has_beat_splits = (len(raw_beats) >= 2) and not storyboard_enabled
                if has_beat_splits:
                    # tela.exe requires whitespace/newlines around `||` to split per-window beats reliably
                    prompt = "\n || \n".join(raw_beats)

                if not dwd_resolved and not storyboard_enabled:
                    if window_blend not in ("", "auto", "single"):
                        eff_blend = window_blend
                        if sampler in MULTISTEP_SAMPLERS and (eff_blend == "average" or eff_blend.startswith("warmup")):
                            eff_blend = "pin"
                            extra_notes.append(f"ℹ Sampler '{sampler}' เป็นแบบ Multistep — ปรับ Window Mode เป็น 'pin' อัตโนมัติเพื่อป้องกันข้อผิดพลาด")
                        win_f_int = (
                            compute_window_frames_for_beats(frames, len(raw_beats))
                            if has_beat_splits
                            else (H3_WINDOW_MAX if frames > H3_WINDOW_MAX else H3_WINDOW_MIN)
                        )
                        win_f = str(win_f_int)
                        cmd += ["--window-frames", win_f, "--window-overlap", str(H3_WINDOW_OVERLAP), "--window-blend", eff_blend]
                        serve_options += [f"window-frames={win_f}", f"window-overlap={H3_WINDOW_OVERLAP}", f"window-blend={eff_blend}"]
                        is_windowed = True
                    elif (frames > H3_WINDOW_MAX or (has_beat_splits and frames > H3_WINDOW_MIN)) and window_blend != "single":
                        win_f_int = compute_window_frames_for_beats(frames, len(raw_beats)) if has_beat_splits else H3_WINDOW_MAX
                        win_f = str(win_f_int)
                        eff_blend = "pin" if sampler in MULTISTEP_SAMPLERS else "auto"
                        cmd += ["--window-frames", win_f, "--window-overlap", str(H3_WINDOW_OVERLAP), "--window-blend", eff_blend]
                        serve_options += [f"window-frames={win_f}", f"window-overlap={H3_WINDOW_OVERLAP}", f"window-blend={eff_blend}"]
                        is_windowed = True

                    if is_windowed:
                        if has_beat_splits:
                            extra_notes.append(
                                f"🎞 คลิปลองเทคแบ่ง {len(raw_beats)} ช่วงจังหวะ (หน้าต่างละ {win_f} เฟรม ≈ {int(win_f) / 24.0:.1f} วิ/ช่วง · เชื่อมรอยต่ออัตโนมัติ)"
                            )
                        elif frames > H3_WINDOW_MAX:
                            rec_b = min_windows_for_h3_frames(frames)
                            extra_notes.append(
                                f"ℹ คลิปลองเทค {dur_s:.0f}s ใช้ Prompt ชุดเดียว (หน้าต่างละ 362 เฟรม ≈ 15 วิ) — หากต้องการให้เหตุการณ์เปลี่ยนต่อไม่ซ้ำ แนะนำแบ่ง {rec_b} ช่วงด้วย || หรือใช้โหมด 🎬 หลายช็อต"
                            )

                if is_windowed and cfg > 1.0:
                    cfg = 1.0
                    extra_notes.append("ℹ โหมดแบ่งหน้าต่างวิดีโอยาว (Windowed) รองรับเฉพาะ CFG = 1.0 — ปรับเป็น 1.0 อัตโนมัติ")
                if is_windowed and steps <= 4 and spark_on:
                    cmd += ["--spark-reblock-reuse", "off"]
                    serve_options.append("spark-reblock-reuse=off")

                cmd += ["--crf", str(crf_val), "--pix-fmt", pix_fmt]
                if video_codec in {"h264_nvenc", "auto"}:
                    cmd += ["--video-codec", video_codec]
                    if video_codec == "h264_nvenc":
                        cmd += ["--video-preset", "p4"]

                ts = next_output_prefix(OUTPUT_DIR)
                tag_sfx = (
                    "_story"
                    if storyboard_enabled
                    else ("_extend" if extend_enabled else ("_facefix" if facefix_on else ("_inpaint" if inpaint_enabled else "")))
                )
                target_out = OUTPUT_DIR / f"{ts}_{int(round(frames/24.0))}s{tag_sfx}_s{actual_seed}.mp4"

            if ref_cache != "off" and not is_windowed and not is_ideogram_ckpt and not dub_enabled and (pics or vids or payload.get("refmods")):
                cmd += ["--ref-cache", ref_cache]
                serve_options.append(f"ref-cache={ref_cache}")

            guidance_spec = (payload.get("guidance") or "linear").strip()
            slg_spec = (payload.get("slg") or "off").strip()

            custom_knots_raw = str(payload.get("knots") or "").strip()
            custom_knots = ""
            if custom_knots_raw and re.match(r"^[0-9.,]+$", custom_knots_raw):
                k_parts = [x.strip() for x in custom_knots_raw.split(",") if x.strip()]
                if len(k_parts) == steps + 1:
                    custom_knots = ",".join(k_parts)

            if is_ideogram_ckpt:
                if cfg != 1.0:
                    cfg = 1.0
                    extra_notes.append("ℹ โมเดล Ideogram 4.6 เป็นแบบ CFG-Free — ปรับค่า CFG เป็น 1.0 ให้อัตโนมัติเพื่อป้องกันข้อผิดพลาด")
                cmd += ["--sampler", sampler, "--steps", str(steps)]
                serve_options += [f"sampler={sampler}", f"steps={steps}"]
            elif not is_h3_image_ckpt:
                cmd += ["--sampler", sampler]
                serve_options.append(f"sampler={sampler}")
                if custom_knots and not dwd_resolved:
                    cmd += ["--knots", custom_knots]
                    serve_options.append(f"knots={custom_knots}")
                elif (
                    remake_mode
                    and not dwd_resolved
                    and sampler == "euler"
                    and steps == 6
                    and not valid_loras
                ):
                    vig_knots = VIGGLE_EDIT_6STEP_KNOTS if "edit" in checkpoint.lower() else VIGGLE_REMAKE_6STEP_KNOTS
                    cmd += ["--knots", vig_knots]
                    serve_options.append(f"knots={vig_knots}")
                elif (
                    not remake_mode
                    and not dwd_resolved
                    and sampler == "lcm"
                    and steps == 6
                    and (
                        ("pika" in checkpoint.lower() and "4step" not in checkpoint.lower())
                        or (
                            valid_loras
                            and any(
                                "pika" in l["file"].lower() and "4step" not in l["file"].lower()
                                for l in valid_loras
                            )
                        )
                    )
                ):
                    cmd += ["--knots", PIKA_6STEP_KNOTS]
                    serve_options.append(f"knots={PIKA_6STEP_KNOTS}")
                else:
                    cmd += ["--steps", str(steps)]
                    serve_options.append(f"steps={steps}")
                if shift and "--knots" not in cmd:
                    cmd += ["--shift", shift]
                    serve_options.append(f"shift={shift}")
                if cfg != 1.0:
                    cmd += ["--cfg", f"{cfg:g}"]
                if guidance_spec and guidance_spec.lower() not in {"linear", "off"} and re.match(r"^[A-Za-z0-9._:,=-]+$", guidance_spec):
                    cmd += ["--guidance", guidance_spec]
                    serve_options.append(f"guidance={guidance_spec}")
                if slg_spec and slg_spec.lower() != "off" and re.match(r"^[A-Za-z0-9._:,=-]+$", slg_spec):
                    cmd += ["--slg", slg_spec]
                    serve_options.append(f"slg={slg_spec}")

            if prompt_neg:
                if is_ideogram_ckpt:
                    extra_notes.append("ℹ โมเดล Ideogram 4.6 ไม่รองรับ Negative Prompt — ข้ามช่อง Negative Prompt ให้อัตโนมัติ")
                elif cfg <= 1.0:
                    extra_notes.append("💡 หมายเหตุ: มีการระบุ Negative Prompt แต่ CFG = 1.0 (หากต้องการให้ Negative Prompt ออกฤทธิ์ แนะนำตั้งค่า CFG = 2.0–4.5 บนโมเดล Base ครับ)")
                else:
                    prompt_neg_file.write_text(prompt_neg, encoding="utf-8")
                    cmd += ["--prompt-neg", f"@{prompt_neg_file}"]

            live_preview_on = bool(payload.get("live_preview", True)) and not dub_enabled
            omit_size = (
                dub_enabled
                or (extend_enabled and extend_inherit_size)
                or (is_ideogram_ckpt and cli_pics and snapback_on and str(payload.get("size") or "").strip().lower() in {"match", "auto"})
            )
            if omit_size:
                size_label = "Match Source"
            else:
                cmd += ["--size", size_clean]

            preview_arg = "off"
            taeh3_dec = ""
            if live_preview_on:
                taeh3_dec = ensure_ascii_path_for_tela(resolve_valid_taeh3_decoder_path())
                preview_arg = taeh3_dec if taeh3_dec else "on"

            cmd += [
                "--seed",
                str(actual_seed),
                "--preview",
                preview_arg,
            ]
            if live_preview_on:
                cmd += ["--preview-scale", "2"]

            # Native C++/CUDA Upscaler (--upscaler relayvsr / seedvr2 / seedvr2-7b / auto:x2 or --latent-upscaler TaoMate-RefVSR 2K)
            native_upscaler_raw = (payload.get("native_upscaler") or "off").strip()
            native_upscaler_requested = native_upscaler_raw
            native_upscaler_spec = ""
            if render_stages == 1 and not dub_enabled and native_upscaler_raw and native_upscaler_raw.lower() != "off":
                up_flags = detect_installed_upscaler_flags()
                low_up = native_upscaler_raw.lower()
                m_base_wh = re.match(r"^(\d+)x(\d+)$", size_clean)
                base_mp = ((int(m_base_wh.group(1)) * int(m_base_wh.group(2))) / 1_000_000.0) if (m_base_wh and not omit_size) else 1.0

                if low_up in {"auto", "auto:x2"}:
                    if out_kind == "image" and base_mp >= 3.0:
                        native_upscaler_raw = "off"
                        extra_notes.append(
                            f"ℹ ภาพต้นฉบับมีความละเอียดสูงอยู่แล้ว ({size_label}) — ระบบอัพสเกลอัตโนมัติข้ามการขยายซ้ำเพื่อคงความเนียนของผิวและประหยัดเวลา"
                        )
                    elif out_kind == "image" and up_flags["seedvr2_3b"]:
                        native_upscaler_raw = "seedvr2:x2"
                        extra_notes.append("✨ อัพสเกลอัตโนมัติ (โหมดภาพนิ่ง): เลือกใช้ SeedVR2 3B ×2 เพื่อผิวเนียนละเอียดและตัวอักษรคมชัด")
                    elif out_kind == "image" and up_flags["seedvr2_7b"]:
                        native_upscaler_raw = "seedvr2-7b:x2"
                        extra_notes.append("✨ อัพสเกลอัตโนมัติ (โหมดภาพนิ่ง): เลือกใช้ SeedVR2 7B ×2 เพื่อรายละเอียดผิวระดับมาสเตอร์")
                    elif up_flags["relay_x2"]:
                        native_upscaler_raw = "relayvsr:x2"
                        extra_notes.append("✨ อัพสเกลอัตโนมัติ: เลือกใช้ RelayVSR ×2 ให้เข้ากับโมเดลที่เลือก")
                    elif (
                        out_kind == "video"
                        and not is_ideogram_ckpt
                        and not is_windowed
                        and not storyboard_enabled
                        and not extend_enabled
                        and not inpaint_enabled
                        and not remake_mode
                        and not dwd_resolved
                        and up_flags["taomate_x2"]
                    ):
                        native_upscaler_raw = "taomate:x2"
                        extra_notes.append("✨ อัพสเกลอัตโนมัติ: เลือกใช้ TaoMate-RefVSR 2K ×2 ให้เข้ากับงานวิดีโอ H3")
                    elif up_flags["seedvr2_3b"]:
                        native_upscaler_raw = "seedvr2:x2"
                        extra_notes.append("✨ อัพสเกลอัตโนมัติ: เลือกใช้ SeedVR2 3B ×2 ตามโมเดลที่มีในเครื่อง")
                    elif up_flags["seedvr2_7b"]:
                        native_upscaler_raw = "seedvr2-7b:x2"
                        extra_notes.append("✨ อัพสเกลอัตโนมัติ: เลือกใช้ SeedVR2 7B ×2 ตามโมเดลที่มีในเครื่อง")
                    else:
                        native_upscaler_raw = "off"
                        extra_notes.append(
                            "ℹ เปิดอัพสเกลอัตโนมัติไว้ แต่ในเครื่องยังไม่มีไฟล์โมเดล Upscaler — เรนเดอร์ขนาดปกติให้ก่อน (กดดาวน์โหลดฟรีได้ที่ ⚙ ตั้งค่าระบบ/โมเดล)"
                        )
                elif low_up.startswith("seedvr2") and not up_flags["seedvr2_3b"] and not up_flags["seedvr2_7b"]:
                    native_upscaler_raw = "off"
                    extra_notes.append(
                        "ℹ พรีเซ็ตนี้แนะนำ SeedVR2 สำหรับเกลี่ยผิว แต่ในเครื่องยังไม่มีไฟล์ SeedVR2 — เรนเดอร์ขนาดปกติให้ก่อน (กดดาวน์โหลดฟรีได้ที่ ⚙ ตั้งค่าระบบ/โมเดล)"
                    )
                elif low_up.startswith("seedvr2:") and not up_flags["seedvr2_3b"] and up_flags["seedvr2_7b"]:
                    native_upscaler_raw = "seedvr2-7b:x2"
                elif low_up.startswith("seedvr2-7b") and not up_flags["seedvr2_7b"] and up_flags["seedvr2_3b"]:
                    native_upscaler_raw = "seedvr2:x2"
                elif low_up.startswith("taomate") and (is_ideogram_ckpt or out_kind != "video" or (extend_enabled and not extend_soft)):
                    # Auto-heal when user left TaoMate selected and switched to Still Image or hard --extend mode
                    if (extend_enabled and not extend_soft) and up_flags["relay_x2"]:
                        native_upscaler_raw = "relayvsr:x2"
                        extra_notes.append("ℹ โหมดต่อความยาวคลิป (--extend แบบปกติ) ไม่รองรับ TaoMate 2K — สลับเป็น RelayVSR ×2 อัตโนมัติ")
                    elif extend_enabled and not extend_soft:
                        native_upscaler_raw = "off"
                        extra_notes.append("ℹ โหมดต่อความยาวคลิป (--extend แบบปกติ) ไม่รองรับ TaoMate 2K — ข้ามการอัพสเกลอัตโนมัติ (หากต้องการใช้ TaoMate ให้ติ๊ก 'เชื่อมเนียน :soft')")
                    elif up_flags["seedvr2_3b"]:
                        native_upscaler_raw = "seedvr2:x2"
                        extra_notes.append("ℹ สลับตัวอัพสเกลจาก TaoMate 2K (เฉพาะวิดีโอ) เป็น SeedVR2 3B ×2 ให้เข้ากับโหมดภาพนิ่งอัตโนมัติ")
                    elif up_flags["seedvr2_7b"]:
                        native_upscaler_raw = "seedvr2-7b:x2"
                        extra_notes.append("ℹ สลับตัวอัพสเกลจาก TaoMate 2K (เฉพาะวิดีโอ) เป็น SeedVR2 7B ×2 ให้เข้ากับโหมดภาพนิ่งอัตโนมัติ")
                    elif up_flags["relay_x2"]:
                        native_upscaler_raw = "relayvsr:x2"
                        extra_notes.append("ℹ สลับตัวอัพสเกลจาก TaoMate 2K (เฉพาะวิดีโอ) เป็น RelayVSR ×2 ให้เข้ากับโหมดภาพนิ่งอัตโนมัติ")

            if render_stages == 1 and not dub_enabled and native_upscaler_raw and native_upscaler_raw.lower() != "off":
                if native_upscaler_raw.lower().startswith("taomate"):
                    tm_up, tm_ad = find_taomate_upsampler_and_adapter()
                    if not tm_up:
                        return {
                            "ok": False,
                            "error": "ยังไม่ได้ดาวน์โหลดโมเดล 'TaoMate-RefVSR 2K' — สามารถกดดาวน์โหลดฟรีได้ที่เมนู ⚙ ตั้งค่าระบบ/โมเดล ครับ",
                        }
                    if is_ideogram_ckpt or out_kind != "video":
                        return {"ok": False, "error": "ตัวอัพสเกล TaoMate-RefVSR 2K รองรับเฉพาะงานวิดีโอ MiniMax-H3 ครับ (สำหรับภาพนิ่งแนะนำเลือก RelayVSR ×2 หรือ SeedVR2)"}
                    native_upscaler_spec = "taomate:x2"
                    cli_tm_up = ensure_ascii_path_for_tela(tm_up)
                    cmd += ["--latent-upscaler", f"{cli_tm_up}:x2"]
                    if tm_ad:
                        cli_tm_ad = ensure_ascii_path_for_tela(tm_ad)
                        tm_ad_mode = "branch" if is_prequant_4bit else "fold"
                        cmd += ["--lora", f"{cli_tm_ad}:1.0:{tm_ad_mode}"]
                    m_wh = re.match(r"^(\d+)x(\d+)$", size_clean)
                    if m_wh and not omit_size:
                        size_label = f"{int(m_wh.group(1)) * 2} × {int(m_wh.group(2)) * 2} (2K)"
                    target_out = target_out.with_name(f"{target_out.stem}_taomate2k{target_out.suffix}")
                    extra_notes.append("🎬 เปิดใช้งาน TaoMate-RefVSR 2K Latent Upscaler — ขยายวิดีโอระดับ 2K พร้อมเติมรายละเอียดผิวอัตโนมัติ")
                elif re.match(r"^[A-Za-z0-9._\-:=]+$", native_upscaler_raw) and ".." not in native_upscaler_raw and "/" not in native_upscaler_raw and "\\" not in native_upscaler_raw:
                    native_upscaler_spec = native_upscaler_raw
                    up_scale_m = re.search(r":x([24])", native_upscaler_spec, flags=re.IGNORECASE)
                    up_factor = int(up_scale_m.group(1)) if up_scale_m else (4 if "x4" in native_upscaler_spec.lower() else 2)
                    m_wh = re.match(r"^(\d+)x(\d+)$", size_clean)
                    if m_wh and not omit_size:
                        uw = int(m_wh.group(1)) * up_factor
                        uh = int(m_wh.group(2)) * up_factor
                        size_label = f"{uw} × {uh}"
                    target_out = target_out.with_name(f"{target_out.stem}_up{up_factor}x{target_out.suffix}")
                    cmd += ["--upscaler", native_upscaler_spec]
                    extra_notes.append(f"⚡ เปิดใช้งาน Native C++ Upscaler (--upscaler {native_upscaler_spec}) — ขยายความละเอียด ×{up_factor} อัตโนมัติหลังเรนเดอร์")

                auto_2k_cap = resolve_auto_2k_upscale_vram_cap(vram_budget, native_upscaler_spec)
                if auto_2k_cap:
                    cmd += ["--vram-budget", auto_2k_cap]
                    vram_budget = auto_2k_cap
                    extra_notes.append(
                        f"🛡️ การ์ดจอ VRAM ≤ 16 GB + โหมดอัพสเกล 2K: จำกัดเพดาน VRAM ที่ {auto_2k_cap.upper()} อัตโนมัติ (พักส่วนเกินลง RAM เครื่อง ป้องกัน Error 13)"
                    )

            # Emit --spectral only after all conflicting modes/flags (--extend, --canvas, --latent-upscaler, windowed, etc.) are resolved
            if spectral_mode in {"on", "speed"}:
                spectral_supported_samplers = {"lcm", "euler", "piflow", "res_multistep", "dpmpp_2m"}
                spectral_conflict = ""
                if extend_enabled:
                    spectral_conflict = "ต่อความยาวคลิป (--extend)"
                elif dub_enabled:
                    spectral_conflict = "พากย์เสียงทับ (--dub)"
                elif storyboard_enabled:
                    spectral_conflict = "Storyboard หลายช็อต (--shots)"
                elif inpaint_enabled:
                    spectral_conflict = "แก้ไขเฉพาะจุด / FaceFix (--canvas)"
                elif dwd_resolved:
                    spectral_conflict = "พรีวิวด่วน pi-H3 DWD"
                elif remake_mode:
                    spectral_conflict = "สลับตัวละคร (Viggle Remake)"
                elif is_windowed:
                    spectral_conflict = "คลิปลองเทคแบ่งหน้าต่าง (Windowed)"
                elif out_kind == "image" or is_ideogram_ckpt or is_h3_image_ckpt:
                    spectral_conflict = "สร้างภาพนิ่ง"
                elif "--latent-upscaler" in cmd:
                    spectral_conflict = "อัพสเกล TaoMate-RefVSR 2K (--latent-upscaler)"
                elif sampler.lower() not in spectral_supported_samplers:
                    spectral_conflict = f"Sampler '{sampler}'"

                if spectral_conflict:
                    extra_notes.append(
                        f"ℹ โหมด{spectral_conflict} ไม่รองรับตัวเร่ง Spectral — ข้าม --spectral ให้อัตโนมัติเพื่อป้องกันข้อผิดพลาดของเอ็นจิน"
                    )
                    spectral_mode = "off"
                else:
                    cmd += ["--spectral", spectral_mode]
                    serve_options.append(f"spectral={spectral_mode}")

            eff_vis_refs_cnt = (
                ((1 if cli_first else 0) + (1 if cli_last else 0))
                if tab == "t2v"
                else (len(cli_pics) + len(cli_vids))
            )
            if "--refmod" in cmd or dub_enabled or extend_enabled or inpaint_enabled:
                eff_vis_refs_cnt = max(1, eff_vis_refs_cnt)
            raw_thai_draft_for_norm = (payload.get("thai_draft") or "").strip()
            prompt = h3_compiler.normalize_h3_dialogue_and_phantom_refs(
                prompt, eff_vis_refs_cnt, raw_user_text=raw_thai_draft_for_norm
            )
            for sh in valid_shots:
                sh["prompt"] = h3_compiler.normalize_h3_dialogue_and_phantom_refs(
                    sh["prompt"], eff_vis_refs_cnt, raw_user_text=raw_thai_draft_for_norm
                )
            if batch_prompts:
                batch_prompts = [
                    h3_compiler.normalize_h3_dialogue_and_phantom_refs(
                        bp, eff_vis_refs_cnt, raw_user_text=raw_thai_draft_for_norm
                    )
                    for bp in batch_prompts
                ]
            if out_kind == "video" and not is_ideogram_ckpt and req_audio_mode != "none":
                d_blocks_th = [
                    m_d.group(1)
                    for m_d in re.finditer(r"<d>([\s\S]*?)</d>", prompt)
                    if re.search(r"[\u0E00-\u0E7F]", m_d.group(1))
                ]
                if d_blocks_th:
                    if "hybrid" in checkpoint.lower():
                        extra_notes.append(
                            "💡 คำแนะนำความชัดเสียงพูดไทย: โมเดล Hybrid (ผสมบล็อก FL2VA+Ref2VA) อาจทำให้พูดไทยตกหล่นบางคำ — แนะนำสลับเป็นโมเดล Ref2VA แท้ เช่น 'Minimax-h3_Singularity_ref2va_v3_pruned_int8' หรือ 'minimax_h3_ref2va_pruned_int8_convrot' (คู่กับ AnyFlow2 4-Step หรือ 20-Step Base) เพื่อให้พูดไทยชัดและครบคำที่สุดครับ"
                        )
                    th_char_total = sum(len(re.findall(r"[\u0E00-\u0E7F]", b)) for b in d_blocks_th)
                    if not storyboard_enabled and ((len(d_blocks_th) >= 2 and dur_s <= 10.0) or (th_char_total >= 40 and dur_s <= 8.5)):
                        span_lbl = f"{len(d_blocks_th)} ช่วงโต้ตอบ" if len(d_blocks_th) >= 2 else f"บทพูดไทย ~{th_char_total} ตัวอักษร"
                        extra_notes.append(
                            f"💡 คำแนะนำความยาวคลิปบทพูดไทย: {span_lbl} แต่ตั้งความยาวไว้ {dur_s:g} วินาที — แนะนำปรับความยาวเป็น 10–12 วินาที และให้เริ่มพูดทันทีในช็อตแรก เพื่อให้ออกเสียงครบทุกคำและคำลงท้ายครับ"
                        )
                    if steps <= 8 or spark_on:
                        extra_notes.append(
                            "💡 คำแนะนำความชัดเสียงพูดไทย: Speed LoRA (4–8 Steps) และ Spark ON เน้นความเร็ว — หากต้องการพูดไทยชัดและครบคำที่สุด แนะนำกดปุ่ม '🗣️ พูดไทยชัดสุด (Base 20 Steps · CFG 1.0 · Spark OFF)' หรือใช้โมเดล Official Base 'minimax_h3_ref2va_pruned_int8_convrot.safetensors' ถอด Speed LoRA · 20 Steps · CFG 1.0 · Spark OFF (หรือแนบไฟล์เสียงพูดไทย TTS จริงในช่อง <Audio 1>)"
                        )

            if storyboard_enabled:
                sb_payload = {
                    "shots": [
                        {
                            "prompt": sh["prompt"],
                            "frames": sh["frames"],
                            "chain": sh["chain"],
                            **({"seed": sh["seed"]} if "seed" in sh else {}),
                        }
                        for sh in valid_shots
                    ]
                }
                storyboard_file.write_text(json.dumps(sb_payload, ensure_ascii=False, indent=2), encoding="utf-8")
                cmd += ["--shots", f"@{storyboard_file}", "-o", str(target_out)]
            elif dub_enabled:
                prompt_file.write_text(prompt, encoding="utf-8")
                cmd += ["--prompt", f"@{prompt_file}", "-o", str(target_out)]
            else:
                prompt_file.write_text(prompt, encoding="utf-8")
                if not is_ideogram_ckpt:
                    cmd += ["--frames", str(frames)]
                cmd += ["--prompt", f"@{prompt_file}", "-o", str(target_out)]

            if batch_prompts:
                batch_count = len(batch_prompts)
            else:
                try:
                    batch_count = max(1, int(payload.get("batch_count") or 1))
                except Exception:
                    batch_count = 1
            tot_planned_rounds = batch_count
            if "warm_engine_mode" in payload:
                req_warm_mode = normalize_warm_engine_mode(payload.get("warm_engine_mode"), payload.get("warm_engine", False))
            elif "warm_engine" in payload and WARM_MGR.mode != "auto":
                req_warm_mode = "on" if bool(payload.get("warm_engine")) else "off"
            else:
                req_warm_mode = WARM_MGR.mode

            feature_supports_warm = (
                render_stages == 1
                and not storyboard_enabled
                and not native_upscaler_spec
                and not dub_enabled
                and not extend_enabled
                and not active_plato_pair
            )
            auto_ephemeral_warm = False
            if req_warm_mode == "on":
                use_warm = feature_supports_warm
            elif req_warm_mode == "off":
                use_warm = False
            else:
                if tot_planned_rounds >= 2 and feature_supports_warm:
                    est_dur_s = 0.0 if out_kind == "image" else max(1.0, (frames - 1) / 24.0)
                    hw_ok, hw_note = WARM_MGR.can_auto_warm_job(
                        checkpoint=checkpoint,
                        duration_s=est_dur_s,
                        is_image=(out_kind == "image"),
                    )
                    if hw_ok:
                        use_warm = True
                        auto_ephemeral_warm = True
                        extra_notes.append(
                            f"✨ [Warm อัตโนมัติ] ปั่นต่อเนื่อง {tot_planned_rounds} รอบ ({hw_note}) — เปิดค้างโมเดลเร่งความเร็วให้อัตโนมัติ และจะคืน VRAM ทันทีเมื่อปั่นจบครับ"
                        )
                    else:
                        use_warm = False
                        extra_notes.append(
                            f"🛡️ [Warm อัตโนมัติ] ปั่นต่อเนื่อง {tot_planned_rounds} รอบ ({hw_note}) — เคลียร์คืน VRAM ให้สะอาดทุกรอบอัตโนมัติเพื่อป้องกันแรมเต็มครับ"
                        )
                else:
                    use_warm = False
                    if WARM_MGR.mode == "auto" and WARM_MGR._is_alive_unlocked():
                        WARM_MGR.stop()
            if live_preview_on:
                if use_warm:
                    extra_notes.append(
                        "🔥 เปิดโหมด Warm Engine อยู่ — ข้ามการแสดงภาพพรีวิวสดเพื่อเรนเดอร์ไวสุด (หากต้องการดูพรีวิวสดระหว่างเจน ให้สลับมุมบนขวาเป็น 🔥 Warm: ปิด)"
                    )
                elif not taeh3_dec and render_stages == 1:
                    extra_notes.append(
                        "💡 ยังไม่พบไฟล์ '6. TAEH3 Live Preview (9.9 MB)' — กดดาวน์โหลดฟรีได้ที่เมนู ⚙ → ⬇ ดาวน์โหลดโมเดล เพื่อดูภาพพรีวิวสดรายสเต็ป"
                    )

            render_meta = {
                "tab": tab,
                "checkpoint": checkpoint,
                "quant_preset": quant_preset,
                "loras": [
                    {
                        "file": l["file"].strip(),
                        "strength": str(l.get("strength", "1.0")),
                        "mode": (l.get("mode") or "auto").strip(),
                    }
                    for l in valid_loras
                ],
                "refmods": [
                    {
                        "name": (r.get("name") or "").strip(),
                        "strength": str(r.get("strength", "1.0")),
                        "copies": str(r.get("copies", "1")),
                    }
                    for r in (payload.get("refmods") or [])
                    if (r.get("name") or "").strip()
                ],
                "aspect": aspect,
                "render_stages": render_stages,
                "stage1_mp": stage1_mp if render_stages == 2 else None,
                "stage2_mp": stage2_mp if render_stages == 2 else None,
                "stage1_size": f"{w1}x{h1}" if render_stages == 2 else None,
                "stage1_scheduler": (payload.get("stage1_scheduler") or "beta").strip() if render_stages == 2 else None,
                "stage2_sigmas": (payload.get("stage2_sigmas") or "0.9035, 0.6316, 0.3158, 0.0000").strip() if render_stages == 2 else None,
                "upscaler_model": LATENT_UPSCALER_3D_NAME if render_stages == 2 else (native_upscaler_spec or None),
                "native_upscaler": native_upscaler_spec or "off",
                "size": size_clean,
                "duration_s": int(round(dur_s)) if out_kind == "video" else 15,
                "frames": frames,
                "audio_mode": audio_mode,
                "audio_lock_range": audio_lock_range if out_kind == "video" else "",
                "spark": spark_on,
                "ref_cache": ref_cache,
                "dwd_adapter": dwd_raw if dwd_resolved else "",
                "sampler": sampler,
                "steps": steps,
                "shift": shift,
                "cfg": cfg,
                "crf": crf_val,
                "pix_fmt": pix_fmt,
                "cuda_graph": cuda_graph,
                "swiglu_quant": swiglu_quant,
                "seed": actual_seed,
                "actual_seed": actual_seed,
                "requested_seed": seed,
                "vram_budget": vram_budget_raw,
                "ram_budget": ram_budget,
                "window_blend": window_blend,
                "prompt": prompt,
                "prompt_neg": prompt_neg,
                "thai_draft": (payload.get("thai_draft") or "").strip(),
                "ref_images": pics,
                "ref_videos": vids,
                "ref_audios": auds,
                "ref_image_scopes": pic_scopes,
                "ref_video_scopes": vid_scopes,
                "first_frame": first_frame,
                "last_frame": last_frame,
                "seamless_loop": seamless_loop,
                "remake_mode": remake_mode,
                "pins": pins_csv,
                "keyframe_until": keyframe_until,
                "inpaint_enabled": inpaint_enabled,
                "canvas_path": canvas_path,
                "mask_path": mask_path,
                "mask_invert": mask_invert,
                "mask_grow": mask_grow,
                "mask_feather": mask_feather,
                "denoise": denoise_val,
                "facefix": facefix_on,
                "keep_canvas_audio": keep_canvas_audio,
                "storyboard_enabled": storyboard_enabled,
                "shots": valid_shots if storyboard_enabled else [],
                "image_engine": "ideogram" if is_ideogram_ckpt else "h3",
                "snapback": snapback_on,
                "spectral": spectral_mode,
                "step_cache": step_cache,
                "live_preview": live_preview_on,
                "guidance": guidance_spec,
                "slg": slg_spec,
                "vae_video_dec": vae_video_dec,
                "text_quant": text_quant,
                "plato_mode": plato_mode,
                "video_codec": video_codec,
                "video_tool_mode": video_tool_mode,
                "extend_video_path": extend_video_path,
                "extend_anchor_frames": extend_anchor_frames,
                "extend_no_audio": extend_no_audio,
                "extend_soft": extend_soft,
                "extend_inherit_size": extend_inherit_size,
                "dub_video_path": dub_video_path,
            }

            compile_ctx_template = {
                "tab": tab,
                "checkpoint": checkpoint,
                "image_engine": "ideogram" if is_ideogram_ckpt else "h3",
                "snapback": snapback_on,
                "num_pics": len(pics),
                "num_vids": len(vids),
                "num_auds": len(auds),
                "num_refmods": len(render_meta["refmods"]),
                "has_first": bool(first_frame),
                "has_last": bool(last_frame),
                "duration_s": int(round(dur_s)) if out_kind == "video" else 15,
                "pic_paths": pics[:4],
                "first_frame_path": first_frame,
                "last_frame_path": last_frame,
            }
            if batch_prompts:
                extra_notes.append(
                    f"📚 เปิดโหมดปั่นคลิปต่อเนื่อง {batch_count} คลิป — ทุกคลิปใช้พร้อมต์ต่างกันไม่ซ้ำเรื่อง · สุ่ม Seed ใหม่ทุกรอบ (กิน VRAM เท่าเดิม)"
                )
            elif batch_count > 1:
                extra_notes.append(
                    f"🔁 เปิดโหมด Batch เรนเดอร์ต่อเนื่อง {batch_count} รอบ — ใช้พร้อมต์เดิม สุ่ม Seed ใหม่ทุกรอบอัตโนมัติ (กิน VRAM เท่าเดิม)"
                )

            two_stage_job_template: dict | None = None
            if render_stages == 2:
                stage1_scheduler = (payload.get("stage1_scheduler") or "beta").strip()
                stage2_sigmas = (payload.get("stage2_sigmas") or "0.9035, 0.6316, 0.3158, 0.0000").strip()
                sigma_nums = re.findall(r"[-+]?(?:\d*\.*\d+)", stage2_sigmas)
                if len(sigma_nums) < 2:
                    return {
                        "ok": False,
                        "error": "Stage 2 ManualSigmas ต้องมีค่าตัวเลขอย่างน้อย 2 ค่า (เช่น 0.9035, 0.6316, 0.3158, 0.0000) ครับ",
                    }

                resolved_loras = []
                for l in valid_loras:
                    l_raw = l["file"].strip()
                    try:
                        l_str = float(l.get("strength", 1.0))
                    except Exception:
                        l_str = 1.0
                    resolved_loras.append({"file": l_raw, "path": resolve_lora_path(l_raw), "strength": l_str})

                cur_cfg = load_settings()
                s2_w, s2_h = [int(v) for v in size_clean.split("x", 1)]
                job_obj = {
                    "tab": tab,
                    "out_kind": out_kind,
                    "checkpoint": checkpoint,
                    "upscaler_model": LATENT_UPSCALER_3D_NAME,
                    "comfy_models_dir": str(COMFY_MODELS),
                    "tela_models_dir": str(TELA_MODELS),
                    "comfy_api_url": cur_cfg.get("comfy_api_url", DEFAULT_COMFY_API_URL),
                    "auto_free_comfy_vram": bool(cur_cfg.get("auto_free_comfy_vram", True)),
                    "loras": resolved_loras,
                    "lora_dirs": cur_cfg.get("lora_dirs", []),
                    "refmods": render_meta["refmods"],
                    "prompt": prompt,
                    "cfg_scale": cfg,
                    "seed": actual_seed,
                    "frames": frames,
                    "stage1_w": w1,
                    "stage1_h": h1,
                    "stage1_mp": stage1_mp,
                    "stage2_w": s2_w,
                    "stage2_h": s2_h,
                    "stage2_mp": stage2_mp,
                    "sampler": sampler,
                    "steps": steps,
                    "stage1_scheduler": stage1_scheduler,
                    "stage2_sigmas": stage2_sigmas,
                    "shift": shift,
                    "spark": spark_on,
                    "audio_mode": audio_mode,
                    "ref_image_size": "match",
                    "ref_images": pics if tab != "t2v" else [],
                    "ref_videos": vids if tab == "ref2va" else [],
                    "ref_audios": auds if (tab != "image" and not has_keyframes) else [],
                    "first_frame": first_frame if tab == "t2v" else "",
                    "last_frame": last_frame if tab == "t2v" else "",
                    "target_out": str(target_out),
                }
                comfy_py = resolve_comfy_python_exe()
                if not comfy_py:
                    return {
                        "ok": False,
                        "error": "โหมด '2 ขั้นตอน - อัพสเกล (Latent Upscaler 3D)' ต้องใช้ร่วมกับชุด ComfyUI_windows_portable ครับ — สำหรับการใช้งานแบบ Stand-alone แนะนำให้เลือกโหมด '1 ขั้นตอน' คู่กับ '⚡ อัพสเกล C++ (RelayVSR ×2)' แทนได้เลยครับ",
                    }
                job_file = RUNTIME_DIR / "_last_2stage_job.json"
                two_stage_job_template = dict(job_obj)
                job_file.write_text(json.dumps(job_obj, ensure_ascii=False, indent=2), encoding="utf-8")
                runner_script = STUDIO_DIR / "two_stage_runner.py"
                if not runner_script.is_file() and _EMBEDDED_UI is not None:
                    raw_runner = _EMBEDDED_UI.get_asset("_internal/two_stage_runner.py")
                    if raw_runner:
                        runner_script = RUNTIME_DIR / "_ts_runner.py"
                        runner_script.write_bytes(raw_runner)
                cmd = [comfy_py, "-u", str(runner_script), "--job", str(job_file)]
                cmd_display = (
                    f"[2-Stage Workflow] Stage 1: {checkpoint} ({w1}×{h1}, {stage1_mp:g} MP, {sampler}/{stage1_scheduler}, {steps} steps) "
                    f"→ Upscale: {LATENT_UPSCALER_3D_NAME} ({s2_w}×{s2_h}, {stage2_mp:g} MP) "
                    f"→ Stage 2 Refine: ManualSigmas[{stage2_sigmas}] -o \"{target_out}\""
                )
            elif use_warm:
                cmd_display = f"[🔥 Warm Engine · tela serve] " + " ".join(f'"{a}"' if " " in a else a for a in cmd[2:])
            else:
                cmd_display = " ".join(f'"{a}"' if " " in a else a for a in cmd)

            self.running = True
            self.using_warm_engine = use_warm
            self.batch_index = 1
            self.batch_total = batch_count
            self.phase = "load"
            self.phase_text = "เชื่อมต่อ Warm Engine (โมเดลพร้อมในหน่วยความจำ)..." if use_warm else "กำลังโหลดโมเดลเข้าสู่ GPU..."
            self.step = 0
            self.total_steps = steps * (len(valid_shots) if storyboard_enabled else 1)
            self.percent = 3
            self.start_ts = time.monotonic()
            self.elapsed_s = 0.0
            self.eta_s = None
            self.sec_per_step = None
            self.command_str = cmd_display
            self.logs = [f"> {cmd_display}"] + extra_notes
            self.live_hud_summary = ""
            self._detected_saved_path = ""
            self.output_kind = out_kind
            self.output_size_label = size_label
            self.error_msg = ""
            self._live_preview_enabled = live_preview_on
            self._live_preview_png = b""
            self._live_preview_seq = 0
            self._kitty_b64_chunks = []
            self._kitty_meta = {}
            metadata_bridge.save_sidecar_metadata(target_out, render_meta)

            base_serve_req = {
                "checkpoint": checkpoint,
                "prompt": prompt,
                "prompt_neg": prompt_neg if (cfg > 1.0 and not is_ideogram_ckpt) else "",
                "size": size_clean,
                "frames": frames,
                "seed": actual_seed,
                "cfg": cfg,
                "crf": crf_val,
                "pix_fmt": pix_fmt,
                "refs": serve_refs,
                "options": serve_options,
                "out": str(target_out),
            }
            t = threading.Thread(
                target=self._run_batch_orchestrator,
                args=(
                    batch_count,
                    use_warm,
                    base_serve_req,
                    cmd,
                    target_out,
                    actual_seed,
                    out_kind,
                    render_meta,
                    render_stages,
                    two_stage_job_template,
                    batch_prompts if batch_prompts else None,
                    compile_ctx_template,
                    prompt_file,
                    auto_ephemeral_warm,
                ),
                daemon=True,
            )
            t.start()
            return {
                "ok": True,
                "command": cmd_display,
                "actual_seed": actual_seed,
                "batch_count": batch_count,
                "multi_prompt_batch": bool(batch_prompts),
            }

    def start_standalone_upscale(self, payload: dict) -> dict:
        with self.lock:
            if self.running:
                return {"ok": False, "error": "กำลังเรนเดอร์งานอื่นอยู่ กรุณารอหรือกดหยุดก่อนครับ"}
            if QUANT_MGR.running:
                return {"ok": False, "error": "ระบบกำลังแปลงโมเดล NVFP4/INT4 อยู่ กรุณารอให้แปลงเสร็จก่อนครับ"}

            src_raw = (payload.get("input_path") or self.output_path or "").strip()
            if not src_raw or not Path(src_raw).is_file():
                return {"ok": False, "error": "ไม่พบไฟล์วิดีโอหรือภาพต้นฉบับสำหรับอัพสเกล กรุณาเรนเดอร์หรือเลือกผลงานบนจอก่อนครับ"}
            src_path = Path(src_raw).resolve()
            allowed_roots = (str(OUTPUT_DIR.resolve()), str(UPLOAD_DIR.resolve()))
            if not any(str(src_path).lower().startswith(r.lower()) for r in allowed_roots):
                return {"ok": False, "error": "อนุญาตให้อัพสเกลเฉพาะไฟล์ในโฟลเดอร์ outputs หรือไฟล์ที่อัปโหลดเข้าโปรแกรมเท่านั้นครับ"}

            is_vid = src_path.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}
            up_spec = (payload.get("upscaler") or "auto:x2").strip()
            if up_spec.lower() in ("", "off", "auto", "auto:x2") or (up_spec.lower().startswith("taomate") and not is_vid):
                up_flags = detect_installed_upscaler_flags()
                if not is_vid and up_flags["seedvr2_3b"]:
                    up_spec = "seedvr2:x2"
                elif not is_vid and up_flags["seedvr2_7b"]:
                    up_spec = "seedvr2-7b:x2"
                elif up_flags["relay_x2"]:
                    up_spec = "relayvsr:x2"
                elif is_vid and up_flags["taomate_x2"]:
                    up_spec = "taomate:x2"
                elif up_flags["seedvr2_3b"]:
                    up_spec = "seedvr2:x2"
                elif up_flags["seedvr2_7b"]:
                    up_spec = "seedvr2-7b:x2"
                else:
                    up_spec = "relayvsr:x2"
            if not re.match(r"^[A-Za-z0-9._\-:=]+$", up_spec) or ".." in up_spec:
                return {"ok": False, "error": "รูปแบบคำสั่ง --upscaler ไม่ถูกต้องครับ"}

            out_kind = "video" if is_vid else "image"
            out_ext = ".mp4" if is_vid else ".png"
            up_scale_m = re.search(r":x([24])", up_spec, flags=re.IGNORECASE)
            up_factor = int(up_scale_m.group(1)) if up_scale_m else (4 if "x4" in up_spec.lower() else 2)
            is_taomate = up_spec.lower().startswith("taomate")
            up_tag = (
                "taomate2k"
                if is_taomate
                else ("relayvsr" if "relay" in up_spec.lower() else ("seedvr2" if "seedvr" in up_spec.lower() else "upscaled"))
            )
            ts = next_output_prefix(OUTPUT_DIR)
            clean_stem = re.sub(r"_(?:relayvsr|seedvr2|taomate2k|up\dx).*", "", src_path.stem)
            tail_stem = re.sub(r"^(?:\d{6}_\d{4,}|\d{4}-\d{2}-\d{2}_\d{6})_?", "", clean_stem)[:36]
            mid_part = f"_{tail_stem}" if tail_stem else ""
            target_out = OUTPUT_DIR / f"{ts}{mid_part}_{up_tag}_{up_factor}x{out_ext}"

            # Inherit existing embedded metadata from source media if available
            prev_meta_res = metadata_bridge.extract_metadata_from_file(src_path, OUTPUT_DIR, UPLOAD_DIR)
            render_meta = dict(prev_meta_res.get("meta") or {}) if prev_meta_res.get("ok") else {}

            cli_in = ensure_ascii_path_for_tela(str(src_path))
            if is_taomate:
                if not is_vid:
                    return {"ok": False, "error": "ตัวอัพสเกล TaoMate-RefVSR 2K รองรับเฉพาะไฟล์วิดีโอ (.mp4) ครับ สำหรับภาพนิ่งแนะนำเลือก RelayVSR ×2 หรือ SeedVR2 ครับ"}
                tm_up, tm_ad = find_taomate_upsampler_and_adapter()
                if not tm_up:
                    return {"ok": False, "error": "ยังไม่ได้ดาวน์โหลดโมเดล 'TaoMate-RefVSR 2K' — กดดาวน์โหลดฟรีได้ที่ ⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล ครับ"}
                tm_ckpt = (payload.get("checkpoint") or render_meta.get("checkpoint") or "").strip()
                all_info = discover_all()
                ckpt_fmt_map = {
                    c_item["name"]: str(c_item.get("format") or "").upper()
                    for c_item in all_info.get("checkpoints", [])
                }
                if not tm_ckpt or "ideogram" in tm_ckpt.lower() or "image" in tm_ckpt.lower():
                    for c_item in all_info.get("checkpoints", []):
                        cn_low = c_item["name"].lower()
                        if c_item.get("family") != "ideogram" and "image" not in cn_low and "ref2va" in cn_low:
                            tm_ckpt = c_item["name"]
                            break
                if not tm_ckpt:
                    return {"ok": False, "error": "ไม่พบโมเดลหลัก MiniMax-H3 Ref2VA สำหรับรัน TaoMate-RefVSR 2K ครับ"}
                tm_fmt = ckpt_fmt_map.get(tm_ckpt, "")
                tm_is_4bit = tm_fmt in {"NVFP4", "INT4", "W4A4"} or any(
                    tok in tm_ckpt.lower() for tok in ("nvfp4", "int4", "w4a4")
                )
                tm_prompt = (payload.get("prompt") or render_meta.get("prompt") or "High-definition sharp natural video.").strip()
                p_file = RUNTIME_DIR / "_last_prompt.txt"
                p_file.write_text(tm_prompt, encoding="utf-8")
                cmd = [
                    str(TELA_EXE),
                    "render",
                    "--checkpoint",
                    tm_ckpt,
                    "--latent-upscaler",
                    f"{ensure_ascii_path_for_tela(tm_up)}:x2",
                    "--spark",
                    "on",
                    "--canvas",
                    cli_in,
                ]
                if tm_ad:
                    tm_ad_mode = "branch" if tm_is_4bit else "fold"
                    cmd += ["--lora", "none", "--lora", f"{ensure_ascii_path_for_tela(tm_ad)}:1.0:{tm_ad_mode}"]
                cmd += ["--prompt", f"@{p_file}"]
            else:
                cmd = [str(TELA_EXE), "render", "-i", cli_in, "--upscaler", up_spec]
            vram_budget = resolve_effective_vram_budget(payload.get("vram_budget"))
            auto_2k_cap = resolve_auto_2k_upscale_vram_cap(vram_budget, up_spec)
            if auto_2k_cap:
                vram_budget = auto_2k_cap
            if vram_budget and vram_budget != "auto" and re.match(r"^\d+(?:gb|mb)$", vram_budget):
                cmd += ["--vram-budget", vram_budget]
            ram_budget = (payload.get("ram_budget") or "auto").strip().lower()
            if ram_budget and ram_budget != "auto" and re.match(r"^\d+(?:gb|mb)$", ram_budget):
                cmd += ["--ram-budget", ram_budget]
            if is_vid:
                try:
                    crf_val = max(0, min(51, int(payload.get("crf") if payload.get("crf") is not None else 16)))
                except Exception:
                    crf_val = 16
                pix_fmt = (payload.get("pix_fmt") or "yuv420p").strip().lower()
                if pix_fmt not in {"yuv420p", "yuv444p"}:
                    pix_fmt = "yuv420p"
                cmd += ["--crf", str(crf_val), "--pix-fmt", pix_fmt]
            cmd += ["-o", str(target_out)]
            cmd_display = " ".join(f'"{a}"' if " " in a else a for a in cmd)

            render_meta["native_upscaler"] = up_spec
            render_meta["upscaler_model"] = up_spec

            self.running = True
            self.using_warm_engine = False
            self.batch_index = 1
            self.batch_total = 1
            self.phase = "load"
            self.phase_text = f"⚡ กำลังอัพสเกลความละเอียด ×{up_factor} ด้วย {up_spec}..."
            self.step = 0
            self.total_steps = 1
            self.percent = 8
            self.start_ts = time.monotonic()
            self.elapsed_s = 0.0
            self.eta_s = None
            self.sec_per_step = None
            self.command_str = cmd_display
            self.logs = [f"> {cmd_display}", f"⚡ โหมดอัพสเกลความเร็วสูง (Standalone Native C++ Upscaler: {up_spec})"]
            self.live_hud_summary = ""
            self._detected_saved_path = ""
            self.output_kind = out_kind
            self.output_size_label = f"Upscaled ×{up_factor} ({up_tag})"
            self.error_msg = ""
            if render_meta:
                metadata_bridge.save_sidecar_metadata(target_out, render_meta)

            if WARM_MGR._is_alive_unlocked():
                try:
                    WARM_MGR.free_vram()
                except Exception:
                    pass

            t = threading.Thread(target=self._run_worker, args=(cmd, target_out, out_kind, render_meta), daemon=True)
            t.start()
            return {"ok": True, "command": cmd_display}

    def _cleanup_scratch_files(self) -> None:
        for scratch_name in ("_last_2stage_job.json", "_last_prompt.txt", "_last_prompt_neg.txt", "_last_storyboard.json"):
            try:
                (RUNTIME_DIR / scratch_name).unlink(missing_ok=True)
            except Exception:
                pass

    def _run_batch_orchestrator(
        self,
        batch_count: int,
        use_warm: bool,
        base_serve_req: dict,
        base_cmd: list[str],
        base_out: Path,
        base_seed: int,
        out_kind: str,
        base_meta: dict,
        render_stages: int,
        two_stage_job_template: dict | None,
        batch_prompts: list[str] | None = None,
        compile_ctx_template: dict | None = None,
        prompt_file_path: Path | None = None,
        auto_ephemeral_warm: bool = False,
    ) -> None:
        tot = len(batch_prompts) if batch_prompts else max(1, int(batch_count or 1))
        eff_prompt_file = prompt_file_path or (RUNTIME_DIR / "_last_prompt.txt")
        last_gemini_compile_ts = 0.0
        try:
            for round_idx in range(1, tot + 1):
                with self.lock:
                    if self.phase == "stopped":
                        self.running = False
                        self.using_warm_engine = False
                        return

                is_final = round_idx == tot
                if round_idx == 1:
                    round_seed = base_seed
                    round_out = base_out
                else:
                    round_seed = secrets.randbelow(9000000000) + 1000000000
                    next_pref = next_output_prefix(OUTPUT_DIR)
                    new_name = re.sub(r"^\d{6}_\d{4,}", next_pref, base_out.name)
                    new_name = re.sub(rf"_s{base_seed}(?=[_.])", f"_s{round_seed}", new_name)
                    round_out = base_out.with_name(new_name)
                    if round_out.exists():
                        round_out = round_out.with_name(f"{round_out.stem}_b{round_idx}{round_out.suffix}")

                round_meta = dict(base_meta)
                round_meta["seed"] = round_seed
                round_meta["actual_seed"] = round_seed

                round_final_prompt = str(base_serve_req.get("prompt") or "")
                if batch_prompts and (round_idx - 1) < len(batch_prompts):
                    raw_rp = h3_compiler.strip_leading_item_number(batch_prompts[round_idx - 1])
                    round_final_prompt = raw_rp
                    if h3_compiler.needs_thai_to_h3_compile(raw_rp) and compile_ctx_template is not None:
                        with self.lock:
                            if self.phase == "stopped":
                                self.running = False
                                self.using_warm_engine = False
                                return
                            self.batch_index = round_idx
                            self.phase_text = f"✨ กำลังแปลงพร้อมต์คลิปที่ {round_idx}/{tot} เป็น H3 Prompt..."
                        cur_cfg = load_settings()
                        ai_cfg = resolve_active_ai_config(cur_cfg)
                        eff_key = ai_cfg["api_key"]
                        eff_model = ai_cfg["model"]
                        if ai_cfg["provider"] == "gemini" and eff_key and last_gemini_compile_ts > 0:
                            gap_s = time.monotonic() - last_gemini_compile_ts
                            if gap_s < 3.1:
                                time.sleep(3.1 - gap_s)
                        beat_segs = [s.strip() for s in re.split(r"\s*\|\|\s*", raw_rp) if s.strip()]
                        compiled_beats: list[str] = []
                        eng_lbl = "Offline H3 Builder"
                        for b_seg in beat_segs:
                            c_req = dict(compile_ctx_template)
                            c_req["prompt"] = b_seg
                            c_res = h3_compiler.compile_thai_to_h3_with_gemini(
                                c_req,
                                api_key=eff_key,
                                model=eff_model,
                                provider=ai_cfg["provider"],
                                base_url=ai_cfg["base_url"],
                            )
                            if ai_cfg["provider"] == "gemini" and eff_key:
                                last_gemini_compile_ts = time.monotonic()
                            if c_res.get("ok") and c_res.get("prompt"):
                                compiled_beats.append(str(c_res["prompt"]))
                                if c_res.get("engine"):
                                    eng_lbl = str(c_res["engine"])
                            else:
                                compiled_beats.append(b_seg)
                        round_final_prompt = "\n || \n".join(compiled_beats) if compiled_beats else raw_rp
                        round_meta["thai_draft"] = raw_rp
                        snippet = raw_rp[:70] + ("…" if len(raw_rp) > 70 else "")
                        self._append_log(f"✨ [คลิปที่ {round_idx}/{tot}] แปลงพร้อมต์ ({eng_lbl}): {snippet}")
                    else:
                        snippet = raw_rp.replace("\n", " ")[:70] + ("…" if len(raw_rp) > 70 else "")
                        self._append_log(f"📋 [คลิปที่ {round_idx}/{tot}] ใช้พร้อมต์ลำดับที่ {round_idx}: {snippet}")

                    num_auds_ctx = int((compile_ctx_template or {}).get("num_auds") or 0)
                    if (
                        out_kind == "video"
                        and num_auds_ctx > 0
                        and round_meta.get("audio_mode") == "generate"
                        and not round_meta.get("storyboard_enabled")
                    ):
                        round_final_prompt, _ = h3_compiler.ensure_audio_ref_bindings(round_final_prompt, num_auds_ctx)

                    eff_prompt_file.write_text(round_final_prompt, encoding="utf-8")
                    round_meta["prompt"] = round_final_prompt

                metadata_bridge.save_sidecar_metadata(round_out, round_meta)

                round_cmd = list(base_cmd)
                if render_stages == 2 and two_stage_job_template is not None:
                    job_round = dict(two_stage_job_template)
                    job_round["seed"] = round_seed
                    job_round["target_out"] = str(round_out)
                    if batch_prompts:
                        job_round["prompt"] = round_final_prompt
                    (RUNTIME_DIR / "_last_2stage_job.json").write_text(
                        json.dumps(job_round, ensure_ascii=False, indent=2), encoding="utf-8"
                    )
                else:
                    for i_arg in range(len(round_cmd) - 1):
                        if round_cmd[i_arg] == "--seed":
                            round_cmd[i_arg + 1] = str(round_seed)
                        elif round_cmd[i_arg] == "-o":
                            round_cmd[i_arg + 1] = str(round_out)

                round_serve_req = dict(base_serve_req)
                round_serve_req["seed"] = round_seed
                round_serve_req["out"] = str(round_out)
                if batch_prompts:
                    round_serve_req["prompt"] = round_final_prompt

                if round_idx > 1:
                    with self.lock:
                        if self.phase == "stopped":
                            self.running = False
                            self.using_warm_engine = False
                            return
                        self.batch_index = round_idx
                        self.phase = "load"
                        self.step = 0
                        self.percent = 4
                        self.eta_s = None
                        self._detected_saved_path = ""
                        self._live_preview_png = b""
                        self._live_preview_seq = 0
                        self._kitty_b64_chunks = []
                        self._kitty_meta = {}
                        self.phase_text = (
                            "กำลังเริ่มเรนเดอร์ผ่าน Warm Engine..."
                            if self.using_warm_engine
                            else "กำลังเตรียมเรนเดอร์รอบถัดไป..."
                        )
                        self._append_log(f"🎲 [Batch รอบที่ {round_idx}/{tot}] สุ่ม Seed ใหม่: {round_seed} → {round_out.name}")

                if use_warm and self.using_warm_engine:
                    ok_round = self._run_warm_worker(
                        round_serve_req,
                        round_cmd,
                        round_out,
                        out_kind,
                        round_meta,
                        is_final_batch_round=is_final,
                        cleanup_scratch=is_final,
                    )
                else:
                    ok_round = self._run_worker(
                        round_cmd,
                        round_out,
                        out_kind,
                        round_meta,
                        is_final_batch_round=is_final,
                        cleanup_scratch=is_final,
                    )
                if not ok_round:
                    return
        finally:
            self._cleanup_scratch_files()
            if auto_ephemeral_warm and WARM_MGR.mode == "auto":
                try:
                    WARM_MGR.stop()
                    self._append_log(
                        "🧹 [Warm อัตโนมัติ] ปั่นครบแล้ว — ปิด Warm Engine และคืนพื้นที่แรมการ์ดจอ (VRAM) ให้อัตโนมัติเรียบร้อยครับ"
                    )
                except Exception:
                    pass

    def _run_warm_worker(
        self,
        serve_req: dict,
        fallback_cmd: list[str],
        expected_out: Path,
        out_kind: str,
        render_meta: dict,
        is_final_batch_round: bool = True,
        cleanup_scratch: bool = True,
    ) -> bool:
        self._preflight_comfy_vram()
        WARM_MGR.forward_line_cb = self._process_line
        try:
            ok_ready, msg_ready = WARM_MGR.ensure_started_and_ready(
                serve_req["checkpoint"],
                log_fn=lambda m: self._append_log(m),
            )
            if not ok_ready:
                with self.lock:
                    if self.phase == "stopped":
                        return False
                    self._append_log(f"⚠ Warm Engine ไม่พร้อม ({msg_ready}) — สลับไปรันโหมด CLI มาตรฐานให้อัตโนมัติ")
                    self.using_warm_engine = False
                return self._run_worker(
                    fallback_cmd,
                    expected_out,
                    out_kind,
                    render_meta,
                    is_final_batch_round=is_final_batch_round,
                    cleanup_scratch=cleanup_scratch,
                )

            with self.lock:
                if self.phase == "stopped":
                    return False
                self.phase = "sample"
                self.percent = max(self.percent, 16)
                self.phase_text = "กำลังเรนเดอร์ผ่าน Warm Engine (ข้ามการโหลดโมเดลซ้ำ)..."

            # POST /render with --allow-legacy-render uses SpecPolicy::local_fs so full Windows paths,
            # custom LoRA folders, DWD adapters, RefMods, and canvas/mask work identically to CLI!
            payload_obj: dict = {
                "model": serve_req["checkpoint"],
                "prompt": serve_req["prompt"],
                "size": serve_req["size"],
                "frames": serve_req["frames"],
                "seed": serve_req["seed"],
                "cfg": serve_req["cfg"],
                "out": serve_req["out"],
                "options": serve_req["options"],
            }
            if serve_req.get("prompt_neg"):
                payload_obj["prompt_neg"] = serve_req["prompt_neg"]
            if serve_req.get("refs"):
                payload_obj["refs"] = serve_req["refs"]
            if out_kind == "video":
                payload_obj["crf"] = serve_req["crf"]
                payload_obj["pix_fmt"] = serve_req["pix_fmt"]

            body_bytes = json.dumps(payload_obj, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                f"{WARM_MGR.base_url}/render",
                data=body_bytes,
                headers={
                    "Content-Type": "application/json; charset=utf-8",
                    "Content-Length": str(len(body_bytes)),
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=3600.0) as resp:
                    res_data = json.loads(resp.read().decode("utf-8", errors="replace"))
            except urllib.error.HTTPError as http_err:
                err_body = http_err.read().decode("utf-8", errors="replace")
                try:
                    j_err = json.loads(err_body)
                    err_msg = j_err.get("error", {}).get("message") if isinstance(j_err.get("error"), dict) else j_err.get("error")
                except Exception:
                    err_msg = err_body
                raise RuntimeError(err_msg or f"HTTP {http_err.code}")

            with self.lock:
                self.elapsed_s = time.monotonic() - self.start_ts
                if self.phase == "stopped":
                    self.running = False
                    self.using_warm_engine = False
                    return False

                if not res_data.get("ok"):
                    self.running = False
                    self.using_warm_engine = False
                    self.phase = "error"
                    self.error_msg = str(res_data.get("error") or "Warm Engine render failed")
                    self.phase_text = f"เกิดข้อผิดพลาด: {self.error_msg[:60]}"
                    self._append_log(f"✖ Warm Engine Error: {self.error_msg}")
                    return False

                final_file = Path(res_data.get("out") or str(expected_out))
                round_lbl = f"[{self.batch_index}/{self.batch_total}] " if self.batch_total > 1 else ""
                if final_file.is_file():
                    ok_meta, msg_meta = metadata_bridge.embed_dual_metadata(final_file, render_meta)
                    self.output_path = str(final_file)
                    self.output_url = f"/media/{urllib.parse.quote(final_file.name)}?t={int(time.time() * 1000)}"
                    self.output_kind = "video" if final_file.suffix.lower() == ".mp4" else "image"
                    cache_hit = bool(res_data.get("cache_hit"))
                    enc_s = float(res_data.get("encode_ms") or 0) / 1000.0
                    dit_s = float(res_data.get("dit_ms") or 0) / 1000.0
                    dec_s = float(res_data.get("decode_ms") or 0) / 1000.0
                    cache_txt = "⚡ Cache Hit ข้าม Qwen Encode!" if cache_hit else f"enc {enc_s:.1f}s"
                    self._append_log(
                        f"🔥 {round_lbl}Warm Engine เรนเดอร์เสร็จ ({cache_txt} · dit {dit_s:.1f}s · dec {dec_s:.1f}s)"
                    )
                    self._append_log(f"✓ {round_lbl}บันทึกผลลัพธ์เรียบร้อย: {final_file}")
                    if ok_meta:
                        self._append_log(
                            f"✓ ฝัง Metadata (Tela Studio + ComfyUI Canvas) ลงในไฟล์เรียบร้อย (Seed: {render_meta.get('actual_seed')})"
                        )
                    else:
                        self._append_log(f"⚠ ไม่สามารถฝัง Metadata: {msg_meta}")

                if is_final_batch_round:
                    self.running = False
                    self.using_warm_engine = False
                    self.phase = "done"
                    self.step = self.total_steps
                    self.percent = 100
                    self.eta_s = 0.0
                    if self.batch_total > 1:
                        self.phase_text = f"เรนเดอร์ครบ {self.batch_total} รอบเสร็จสมบูรณ์ ({self.elapsed_s:.1f} วินาที · Warm)"
                    else:
                        self.phase_text = f"เรนเดอร์เสร็จสมบูรณ์ ({self.elapsed_s:.1f} วินาที · Warm)"
                return True
        except Exception as exc:
            with self.lock:
                if self.phase == "stopped":
                    self.running = False
                    self.using_warm_engine = False
                    return False
                self.running = False
                self.using_warm_engine = False
                self.phase = "error"
                self.error_msg = str(exc)
                self.phase_text = "เกิดข้อผิดพลาดใน Warm Engine"
                self._append_log(f"✖ Warm Engine Exception: {exc}")
                return False
        finally:
            WARM_MGR.forward_line_cb = None
            if cleanup_scratch:
                self._cleanup_scratch_files()

    def _process_line(self, raw_line: str) -> None:
        if "\x1b_G" in raw_line:
            self._ingest_kitty_graphics(raw_line)
        clean = ANSI_RE.sub("", raw_line)
        clean_no_art = re.sub(r"[▀▄█▌▐░▒▓]+", " ", clean).strip()
        clean_no_art = re.sub(r"\s{2,}", " ", clean_no_art).strip()
        if not clean_no_art:
            return

        with self.lock:
            if clean_no_art == "[T2S_ENCODE]":
                self.phase = "encode"
                self.eta_s = None
                self.phase_text = "เตรียมข้อมูล · เข้ารหัส Qwen3-VL 32B & ไฟล์อ้างอิง..."
                self.percent = max(self.percent, 8)
                return
            if clean_no_art == "[T2S_LOAD_DIT]":
                self.phase = "load"
                self.eta_s = None
                self.phase_text = "โหลดโมเดลหลัก · UNET + LoRA + SigmaShift + Kitchen Attention..."
                self.percent = max(self.percent, 15)
                return
            if clean_no_art.startswith("[T2S_S1_START] "):
                try:
                    self.total_steps = max(1, int(clean_no_art.split()[1]))
                except Exception:
                    pass
                self.step = 0
                self.phase = "sample"
                self.phase_text = f"Stage 1/2 · เริ่มเรนเดอร์ต้นแบบ (0 / {self.total_steps})..."
                self.percent = max(self.percent, 18)
                return
            if clean_no_art.startswith("[T2S_S1_STEP] "):
                toks = clean_no_art.split()
                if len(toks) >= 3 and "/" in toks[1]:
                    st_s, tot_s = toks[1].split("/", 1)
                    st_cur, st_tot = int(st_s), max(1, int(tot_s))
                    self.phase = "sample"
                    self.step = st_cur
                    self.total_steps = st_tot
                    try:
                        self.sec_per_step = float(toks[2])
                    except Exception:
                        pass
                    self.phase_text = f"Stage 1/2 · เรนเดอร์ต้นแบบ : สเต็ป {st_cur} / {st_tot}"
                    self.percent = min(52, max(19, round(18 + (st_cur / st_tot) * 34)))
                return
            if clean_no_art.startswith("[T2S_UPSCALE]"):
                self.phase = "decode"
                self.eta_s = None
                self.phase_text = "ขยาย Latent · MinimaxH3LatentUpscaler3D (bf16)..."
                self.percent = max(self.percent, 56)
                return
            if clean_no_art.startswith("[T2S_S2_START] "):
                try:
                    self.total_steps = max(1, int(clean_no_art.split()[1]))
                except Exception:
                    pass
                self.step = 0
                self.phase = "sample"
                self.phase_text = f"Stage 2/2 · เริ่มรีไฟน์ DiT ความละเอียดสูง (0 / {self.total_steps})..."
                self.percent = max(self.percent, 60)
                return
            if clean_no_art.startswith("[T2S_S2_STEP] "):
                toks = clean_no_art.split()
                if len(toks) >= 3 and "/" in toks[1]:
                    st_s, tot_s = toks[1].split("/", 1)
                    st_cur, st_tot = int(st_s), max(1, int(tot_s))
                    self.phase = "sample"
                    self.step = st_cur
                    self.total_steps = st_tot
                    try:
                        self.sec_per_step = float(toks[2])
                    except Exception:
                        pass
                    self.phase_text = f"Stage 2/2 · รีไฟน์ความละเอียดสูง : สเต็ป {st_cur} / {st_tot}"
                    self.percent = min(89, max(62, round(60 + (st_cur / st_tot) * 29)))
                return
            if clean_no_art.startswith("[T2S_DECODE]"):
                self.phase = "decode"
                self.eta_s = None
                self.phase_text = "ถอดรหัสภาพ & เสียงความละเอียดสูง (VAEDecode + VAEDecodeAudio)..."
                self.percent = max(self.percent, 92)
                return

            if ("(enc " in clean_no_art and "dit " in clean_no_art) or clean_no_art.startswith(("→ ", "✓ ")):
                idx = clean_no_art.find("→ ")
                if idx < 0:
                    idx = clean_no_art.find("✓ ")
                self.live_hud_summary = clean_no_art[idx:] if idx >= 0 else clean_no_art
                return

            m_sec = SEC_STEP_RE.search(clean_no_art)
            if m_sec:
                try:
                    self.sec_per_step = float(m_sec.group(1))
                except Exception:
                    pass

            m_cal = CAL_RE.search(clean_no_art)
            if m_cal and "step" not in clean_no_art.lower():
                b_done, b_tot = int(m_cal.group(1)), max(1, int(m_cal.group(2)))
                if b_tot >= 10:
                    self.phase = "load"
                    self.phase_text = f"กำลังโหลดบล็อกโมเดล : {b_done} / {b_tot}"
                    self.percent = max(2, min(15, round((b_done / b_tot) * 15)))
                    return

            if re.search(r"\bencode\b", clean_no_art) and ("█" in clean or "s" in clean_no_art):
                if self.phase in {"load", "encode"}:
                    self.phase = "encode"
                    self.phase_text = "กำลังเข้ารหัสคำสั่ง (Qwen3-VL 32B)..."
                    self.percent = max(self.percent, 16)
                return

            m_step = STEP_RE.search(clean_no_art)
            if m_step:
                st_cur, st_tot = int(m_step.group(1)), max(1, int(m_step.group(2)))
                self.phase = "sample"
                self.step = st_cur
                self.total_steps = st_tot
                self.phase_text = f"กำลังเรนเดอร์ DiT : สเต็ป {st_cur} / {st_tot}"
                self.percent = min(92, max(18, round(15 + (st_cur / st_tot) * 77)))
                return

            if re.search(r"\bdecode\b", clean_no_art):
                self.phase = "decode"
                self.phase_text = "กำลังถอดรหัสภาพ/เสียง (VAE Decode)..."
                self.percent = max(self.percent, 94)
                return

            m_done = DONE_STEP_RE.search(clean_no_art)
            if m_done:
                st_tot = int(m_done.group(2))
                self.step = st_tot
                self.total_steps = st_tot
                self.percent = 98
                return

            if any(
                tok in clean_no_art
                for tok in ("ring idle", "ring active", " res · ", "TOPS", "-- s/step", "sfumato - tela")
            ):
                return
            if re.match(r"^[^\wก-๙]*tela\s+\d+\.\d+\s*MP", clean_no_art):
                return

            m_saved = SAVED_RE.search(clean_no_art)
            if m_saved:
                p = Path(m_saved.group(1).strip())
                if p.exists():
                    self._detected_saved_path = str(p)

            m_clip = CLIP_OUT_RE.search(clean_no_art)
            if m_clip:
                p = Path(m_clip.group(1).strip())
                if p.exists():
                    self._detected_saved_path = str(p)

            self._append_log(clean_no_art)

    def _preflight_comfy_vram(self) -> None:
        comfy_url = (load_settings().get("comfy_api_url") or DEFAULT_COMFY_API_URL).rstrip("/")
        try:
            req = urllib.request.Request(f"{comfy_url}/queue", method="GET")
            with urllib.request.urlopen(req, timeout=1.2) as resp:
                q_data = json.loads(resp.read().decode("utf-8", errors="replace"))
        except Exception:
            return

        running = q_data.get("queue_running") or []
        pending = q_data.get("queue_pending") or []
        if running or pending:
            with self.lock:
                self._append_log(
                    "⚠ คำเตือนสำคัญ: พบว่า ComfyUI กำลังเรนเดอร์งานอื่นอยู่พร้อมกันบนการ์ดจอใบเดียวกัน! "
                    "การแย่ง VRAM พร้อมกัน 2 โปรแกรมจะทำให้ความเร็วตก (แนะนำให้รอ ComfyUI เสร็จก่อนครับ)"
                )
            return

        try:
            body = json.dumps({"unload_models": True, "free_memory": True}).encode("utf-8")
            free_req = urllib.request.Request(
                f"{comfy_url}/free",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(free_req, timeout=2.5):
                pass
            time.sleep(0.35)
            with self.lock:
                self._append_log("ℹ คืนพื้นที่ VRAM ที่ค้างอยู่ใน ComfyUI (สถานะว่าง) ให้อัตโนมัติแล้ว เพื่อให้เรนเดอร์เต็มความเร็ว")
        except Exception:
            pass

    def _run_worker(
        self,
        cmd: list[str],
        expected_out: Path,
        out_kind: str,
        render_meta: dict,
        is_final_batch_round: bool = True,
        cleanup_scratch: bool = True,
    ) -> bool:
        before_mtime = expected_out.stat().st_mtime if expected_out.exists() else 0.0
        # Always park Warm Engine VRAM before running standalone CLI render or 2-Stage ComfyUI Upscale
        WARM_MGR.free_vram()
        if int(render_meta.get("render_stages") or 1) == 1:
            self._preflight_comfy_vram()
        try:
            want_kitty = bool(render_meta.get("live_preview", True)) and int(render_meta.get("render_stages") or 1) == 1
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=base_tela_env(preview_proto="kitty" if want_kitty else "ansi"),
                cwd=str(TELA_ROOT),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            with self.lock:
                self.proc = proc

            buf = bytearray()
            assert proc.stdout is not None
            fd = proc.stdout.fileno()
            while True:
                chunk = os.read(fd, 65536)
                if not chunk:
                    if buf:
                        while True:
                            m_kp = KITTY_GFX_BYTES_RE.search(buf)
                            if not m_kp:
                                break
                            self._ingest_kitty_graphics(
                                buf[m_kp.start() : m_kp.end()].decode("ascii", errors="ignore")
                            )
                            del buf[m_kp.start() : m_kp.end()]
                        if buf:
                            self._process_line(buf.decode("utf-8", errors="replace"))
                            buf.clear()
                    break
                buf.extend(chunk)
                # Extract completed Kitty TAEH3 frames immediately when `\x1b\\` arrives (without waiting for `\r`/`\n`)
                while True:
                    m_kp = KITTY_GFX_BYTES_RE.search(buf)
                    if not m_kp:
                        break
                    self._ingest_kitty_graphics(buf[m_kp.start() : m_kp.end()].decode("ascii", errors="ignore"))
                    del buf[m_kp.start() : m_kp.end()]
                # Process complete text lines up to `\r` or `\n`, pausing before any partial `\x1b_G` packet
                while True:
                    g_pos = buf.find(b"\x1b_G")
                    nl_r = buf.find(b"\r")
                    nl_n = buf.find(b"\n")
                    nl_cands = [x for x in (nl_r, nl_n) if x >= 0]
                    if not nl_cands:
                        break
                    nl = min(nl_cands)
                    if 0 <= g_pos < nl:
                        break
                    line_bytes = bytes(buf[:nl])
                    del buf[: nl + 1]
                    if line_bytes:
                        self._process_line(line_bytes.decode("utf-8", errors="replace"))

            rc = proc.wait()
            with self.lock:
                self.elapsed_s = time.monotonic() - self.start_ts
                self.proc = None
                if self.phase == "stopped":
                    self.running = False
                    return False
                if rc == 0:
                    final_file = None
                    if expected_out.exists() and expected_out.stat().st_mtime >= before_mtime:
                        final_file = expected_out
                    elif getattr(self, "_detected_saved_path", "") and Path(self._detected_saved_path).exists():
                        final_file = Path(self._detected_saved_path)
                    else:
                        candidates = [
                            f
                            for f in OUTPUT_DIR.iterdir()
                            if f.is_file() and f.suffix.lower() in {".mp4", ".png", ".jpg", ".jpeg", ".webp"}
                        ]
                        if candidates:
                            newest = max(candidates, key=lambda p: p.stat().st_mtime)
                            if newest.stat().st_mtime >= time.time() - (self.elapsed_s + 15):
                                final_file = newest

                    round_lbl = f"[{self.batch_index}/{self.batch_total}] " if self.batch_total > 1 else ""
                    if final_file:
                        ok_meta, msg_meta = metadata_bridge.embed_dual_metadata(final_file, render_meta)
                        self.output_path = str(final_file)
                        self.output_url = f"/media/{urllib.parse.quote(final_file.name)}?t={int(time.time() * 1000)}"
                        self.output_kind = "video" if final_file.suffix.lower() == ".mp4" else "image"
                        self._append_log(f"✓ {round_lbl}บันทึกผลลัพธ์เรียบร้อย: {final_file}")
                        if ok_meta:
                            self._append_log(
                                f"✓ ฝัง Metadata (Tela Studio + ComfyUI Canvas) ลงในไฟล์เรียบร้อย (Seed: {render_meta.get('actual_seed')})"
                            )
                        else:
                            self._append_log(f"⚠ ไม่สามารถฝัง Metadata: {msg_meta}")

                    if is_final_batch_round:
                        self.running = False
                        self.phase = "done"
                        self.step = self.total_steps
                        self.percent = 100
                        self.eta_s = 0.0
                        if self.batch_total > 1:
                            self.phase_text = f"เรนเดอร์ครบ {self.batch_total} รอบเสร็จสมบูรณ์ ({self.elapsed_s:.1f} วินาที)"
                        else:
                            self.phase_text = f"เรนเดอร์เสร็จสมบูรณ์ ({self.elapsed_s:.1f} วินาที)"
                    return True
                else:
                    self.running = False
                    self.phase = "error"
                    self.error_msg = f"tela.exe exited with code {rc}"
                    joined_tail = "\n".join(self.logs[-25:])
                    m_oom = re.search(r"out of memory:\s*([0-9.]+\s*/\s*[0-9.]+\s*GiB)\s*free", joined_tail, flags=re.IGNORECASE)
                    if m_oom:
                        free_str = m_oom.group(1).replace("GiB", "GB")
                        self.phase_text = f"VRAM การ์ดจอไม่พอ (เหลือว่าง {free_str} — ปิด/คืนแรมโปรแกรมอื่นก่อน)"
                    elif re.search(r"failed with status 13\b|cublas.*status 13\b", joined_tail, flags=re.IGNORECASE):
                        self.phase_text = "VRAM การ์ดจอชนเพดานขณะคำนวณ (Error 13) — แนะนำตั้งเพดาน VRAM = 12 GB ใน ⚙ ตั้งค่าระบบ"
                    else:
                        tela_lines = [m.group(1).strip() for m in re.finditer(r"(?:^|\n)tela:\s*(.+)", joined_tail)]
                        fatal_lines = [
                            ln
                            for ln in tela_lines
                            if not ln.lower().startswith(("warning:", "note:", "hint:", "info:"))
                        ]
                        chosen_err = fatal_lines[-1] if fatal_lines else (tela_lines[-1] if tela_lines else "")
                        low_err = chosen_err.lower()
                        is_missing_err = any(
                            m in low_err
                            for m in (
                                "not found",
                                "no such file",
                                "cannot open",
                                "can't open",
                                "failed to open",
                                "could not find",
                                "unable to find",
                                "does not exist",
                                "missing",
                            )
                        )
                        if chosen_err and is_missing_err and any(
                            k in low_err
                            for k in ("text encoder", "text_encoder", "qwen", "video vae", "audio vae", "flux2-vae", "vae")
                        ):
                            self.phase_text = "ไม่พบไฟล์ Text Encoder / VAE — ดาวน์โหลดได้ที่เมนู ⚙ → ตั้งค่าระบบ/โมเดล"
                        elif chosen_err:
                            self.phase_text = f"เกิดข้อผิดพลาด: {chosen_err[:92]}"
                        else:
                            self.phase_text = f"เกิดข้อผิดพลาด (Exit {rc})"
                    self._append_log(f"✖ ข้อผิดพลาด: tela.exe จบการทำงานด้วยรหัส {rc}")
                    return False
        except Exception as exc:
            with self.lock:
                self.running = False
                self.proc = None
                self.phase = "error"
                self.error_msg = str(exc)
                self.phase_text = "เกิดข้อผิดพลาดในการเรียกใช้ tela.exe"
                self._append_log(f"✖ Exception: {exc}")
                return False
        finally:
            if cleanup_scratch:
                self._cleanup_scratch_files()


RENDER_MGR = RenderManager()


# ---------------------------------------------------------------------------
# RefMod Creation Helper
# ---------------------------------------------------------------------------
def build_refmod(payload: dict) -> dict:
    ref_path = (payload.get("ref_path") or "").strip()
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", (payload.get("name") or "").strip()).strip("_")
    if not ref_path or not Path(ref_path).exists():
        return {"ok": False, "error": "กรุณาอัปโหลดไฟล์อ้างอิงสำหรับสร้าง RefMod ก่อนครับ"}
    if not name:
        return {"ok": False, "error": "กรุณาตั้งชื่อ RefMod (ภาษาอังกฤษ/ตัวเลข เช่น Hero_Char)"}

    WARM_MGR.free_vram()
    concept = (payload.get("concept") or "character").strip()
    retention = (payload.get("retention") or "fully_preserved").strip()
    dtype = (payload.get("dtype") or "f32").strip()
    desc = (payload.get("description") or "").strip()

    rm_out_dir = COMFY_MODELS / "refmods"
    rm_out_dir.mkdir(parents=True, exist_ok=True)
    rm_out_path = rm_out_dir / f"{name}.safetensors"

    cmd = [
        str(TELA_EXE),
        "refmod",
        "--ref",
        ensure_ascii_path_for_tela(ref_path),
        "--concept",
        concept,
        "--retention",
        retention,
        "--dtype",
        dtype,
        "-o",
        str(rm_out_path),
    ]
    if desc:
        cmd += ["--description", desc]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=base_tela_env(),
            timeout=300.0,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        out_txt = ANSI_RE.sub("", (proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        if proc.returncode != 0:
            return {"ok": False, "error": out_txt or f"tela refmod failed ({proc.returncode})"}
        return {"ok": True, "name": name, "log": out_txt}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


# ---------------------------------------------------------------------------
# Official sfumato-ai/tela Update Checker & Safe In-Place Engine Updater
# ---------------------------------------------------------------------------
GITHUB_LATEST_RELEASE_API = "https://api.github.com/repos/sfumato-ai/tela/releases/latest"


def _parse_semver(ver_str: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", (ver_str or "").strip())
    return tuple(int(n) for n in nums[:4]) if nums else (0, 0, 0)


def _detect_local_tela_version_and_cuda() -> tuple[str, str]:
    cur_ver = "0.0.0"
    cuda_var = "cu134"
    if TELA_EXE.is_file():
        try:
            vp = subprocess.run(
                [str(TELA_EXE), "--version"],
                capture_output=True,
                text=True,
                timeout=4.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            m = re.search(r"tela\s+([0-9]+\.[0-9]+\.[0-9]+)", vp.stdout or "")
            if m:
                cur_ver = m.group(1)
        except Exception:
            pass
        try:
            dp = subprocess.run(
                [str(TELA_EXE), "doctor", "--json"],
                capture_output=True,
                text=True,
                env=base_tela_env(),
                timeout=6.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if dp.returncode == 0 and dp.stdout.strip():
                doc = json.loads(dp.stdout)
                tk = str((doc.get("build") or {}).get("cuda_toolkit") or "13.4")
                major = int(tk.split(".")[0]) if tk.split(".")[0].isdigit() else 13
                cuda_var = "cu134" if major >= 13 else "cu128"
        except Exception:
            pass
    return cur_ver, cuda_var


def _summarize_release_highlights(ver_str: str, raw_body: str) -> tuple[list[str], list[str]]:
    """
    Produces short, beginner-friendly, jargon-free release summaries (max 4 bullets)
    in plain Thai and English from upstream sfumato-ai/tela GitHub release notes.
    Never exposes raw developer commit prefixes, CUDA archive names, or technical flags.
    """
    body = (raw_body or "").strip()
    low = body.lower()
    clean_ver = str(ver_str or "").strip().lstrip("vV")

    v0525_friendly = [
        (
            "⚡ เรนเดอร์วิดีโอเร็วขึ้นเกือบเท่าตัว พร้อมภาพและผิวตัวละครคมชัดขึ้น",
            "⚡ Nearly 2× faster video rendering with sharper character detail",
        ),
        (
            "🎨 สร้างภาพนิ่งและตัวหนังสือบนภาพได้สวยคมชัด (รองรับ Ideogram 4.6)",
            "🎨 Crisp still images & accurate text on images (Ideogram 4.6)",
        ),
        (
            "🎬 ขยายวิดีโอชัดระดับ 2K ในตัว พร้อมโหมดต่อความยาวคลิปและพากย์เสียงทับ",
            "🎬 Built-in 2K video upscaling, seamless clip extension, and dubbing",
        ),
        (
            "🔊 แก้ปัญหาเสียงซ่า/เสียงรบกวน และใช้แรมการ์ดจอน้อยลง เสถียรขึ้น",
            "🔊 Cleaner audio without buzzing, lower GPU memory use, and better stability",
        ),
    ]

    if clean_ver in {"0.5.21", "0.5.22", "0.5.23", "0.5.24", "0.5.25"}:
        return [x[0] for x in v0525_friendly], [x[1] for x in v0525_friendly]

    # Strip archive/CUDA asset download lines so keywords only match real feature notes
    filtered_lines: list[str] = []
    for raw_ln in body.splitlines():
        ln_low = raw_ln.strip().lower()
        if any(skip in ln_low for skip in (".tar.gz", "tela-linux", "tela-windows", "sha256", "backwards compatibility")):
            continue
        filtered_lines.append(ln_low)
    clean_low = "\n".join(filtered_lines)

    plain_topic_rules = [
        (
            ("liteca", "step-cache", "faster", "speed", "perf(", "throughput", "nvenc", "accelerate"),
            "⚡ เพิ่มความเร็วในการเรนเดอร์ให้ทำงานไวและลื่นไหลยิ่งขึ้น",
            "⚡ Faster rendering speed and smoother overall performance",
        ),
        (
            ("ideogram", "typography", "snapback"),
            "🎨 สร้างภาพนิ่งและตัวหนังสือบนภาพได้สวยคมชัดยิ่งขึ้น",
            "🎨 Improved still image generation and text rendering clarity",
        ),
        (
            ("upscal", "taomate", "seedvr", "relayvsr", "2k", "4k", "sharp", "bt.709", "spectral"),
            "🎬 ภาพและวิดีโอคมชัดขึ้น สีสันแม่นยำ และขยายความละเอียดได้สวยงาม",
            "🎬 Sharper video & image quality with accurate colors and upscaling",
        ),
        (
            ("extend", "inpaint", "facefix", "remake", "storyboard", "shots", "loop"),
            "✨ ปรับปรุงโหมดต่อความยาวคลิป สลับตัวละคร และแก้ไขภาพเฉพาะจุดให้เนียนขึ้น",
            "✨ Smoother clip continuation, character swap, and regional editing",
        ),
        (
            ("audio", "buzz", "sound", "voice", "dub", "speech"),
            "🔊 ปรับปรุงคุณภาพเสียงพูดและเสียงประกอบให้ใสคมชัด ไม่เพี้ยน",
            "🔊 Clearer, cleaner voice and sound effects without audio glitches",
        ),
        (
            ("vram", "memory", "int4", "nvfp4", "oom", "offload", "spill"),
            "💾 ประหยัดแรมการ์ดจอมากขึ้น ลดอาการค้างหรือแรมเต็ม",
            "💾 Lower GPU memory usage for better stability on all cards",
        ),
        (
            ("lora", "comfy", "huggingface", "checkpoint", "preset", "feat(models)"),
            "📦 รองรับโมเดล LoRA และ Preset รุ่นใหม่ๆ ได้ครบและเสถียรยิ่งขึ้น",
            "📦 Better support for new models, LoRAs, and presets",
        ),
        (
            ("fix(", "bug", "crash", "hang", "stability", "guards"),
            "🛠️ แก้ไขบั๊กทั่วไป เพิ่มความเสถียรให้ใช้งานต่อเนื่องได้ราบรื่น",
            "🛠️ General bug fixes and improved stability",
        ),
    ]

    th_list: list[str] = []
    en_list: list[str] = []
    for keywords, th_item, en_item in plain_topic_rules:
        if any(k in clean_low for k in keywords):
            th_list.append(th_item)
            en_list.append(en_item)
            if len(th_list) >= 4:
                break

    if not th_list:
        th_list = [
            f"⚡ อัปเกรดระบบเรนเดอร์เป็นเวอร์ชัน v{clean_ver or ver_str} ให้ทำงานไวและเสถียรขึ้น",
            "🛠️ แก้ไขบั๊กและปรับปรุงคุณภาพภาพ/เสียงให้ดียิ่งขึ้น",
            "🛡️ อัปเดตเฉพาะตัวประมวลผล ไม่กระทบหน้าจอ โมเดล หรือคีย์ที่ตั้งไว้",
        ]
        en_list = [
            f"⚡ Upgraded rendering engine to v{clean_ver or ver_str} for better speed and stability",
            "🛠️ Bug fixes and improved video/audio output quality",
            "🛡️ Safe update — keeps your UI, models, presets, and API keys intact",
        ]

    return th_list[:4], en_list[:4]


def _extract_pure_engine_license_text(raw_text: str) -> str:
    txt = (raw_text or "").strip()
    if not txt:
        return "Sfumato AI — Tela (Business Source License 1.1)"
    m = re.search(r"={20,}\s*PART 2:[^\n]*\n(?:[^\n]*\n)*?={20,}\s*", txt)
    if m:
        return txt[m.end() :].strip()
    idx = txt.rfind("Sfumato AI — Tela")
    if idx < 0:
        idx = txt.rfind("Sfumato AI - Tela")
    if idx > 0 and "PART 1:" in txt[:idx]:
        return txt[idx:].strip()
    return txt


def _build_gpt2_unicode_to_byte() -> dict[str, int]:
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = list(bs)
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return {chr(c): b for b, c in zip(bs, cs)}


def _is_dead_qwen2_combining_mark_merge(a: str, b: str, u2b: dict[str, int]) -> bool:
    """Return True if merging BPE pieces (a, b) produces a dead combining-mark-crossing token
    that official Qwen2Tokenizer (\\p{L}+ without \\p{M}) can never emit — which has an
    untrained random-init embedding in Qwen3-VL 32B and scrambles Thai speech in tela.exe."""
    try:
        raw = bytes(u2b[ch] for ch in (a + b))
        s = raw.decode("utf-8")
    except (KeyError, UnicodeDecodeError):
        return False
    cats = [unicodedata.category(ch) for ch in s]
    if not any(cat.startswith("M") for cat in cats):
        return False
    if not any(cat.startswith("L") for cat in cats):
        return False
    # Official Qwen2 regex [^\r\n\p{L}\p{N}]?\p{L}+ only allows a single leading M followed purely by L+
    if len(cats) >= 2 and cats[0].startswith("M") and all(cat.startswith("L") for cat in cats[1:]):
        return False
    return True


def _purge_stale_tela_prompt_blobs() -> int:
    removed = 0
    cache_roots: list[Path] = []
    env_cache = (os.environ.get("TELA_CACHE") or "").strip()
    if env_cache:
        cache_roots.append(Path(env_cache))
    cache_roots.append(Path.home() / ".cache" / "tela")
    seen: set[str] = set()
    for root in cache_roots:
        pdir = root / "prompts"
        key = str(pdir).lower()
        if key in seen or not pdir.is_dir():
            continue
        seen.add(key)
        for bf in pdir.glob("*.blob"):
            try:
                bf.unlink()
                removed += 1
            except Exception:
                pass
    return removed


def ensure_qwen2_thai_safe_merges() -> tuple[bool, int]:
    """Filter dead combining-mark BPE merges from assets/qwen2-tokenizer/merges.txt so tela.exe
    matches official Qwen2Tokenizer/ComfyUI Thai embeddings, and clear stale prompt cache blobs."""
    merges_path = TELA_ROOT / "assets" / "qwen2-tokenizer" / "merges.txt"
    if not merges_path.is_file():
        return False, 0
    raw_text = merges_path.read_text(encoding="utf-8")
    lines = raw_text.splitlines()
    if not lines:
        return False, 0
    u2b = _build_gpt2_unicode_to_byte()
    kept: list[str] = []
    removed_cnt = 0
    for line in lines:
        if not line or line.startswith("#version:"):
            kept.append(line)
            continue
        parts = line.split(" ")
        if len(parts) == 2 and _is_dead_qwen2_combining_mark_merge(parts[0], parts[1], u2b):
            removed_cnt += 1
            continue
        kept.append(line)
    if removed_cnt == 0:
        return False, 0
    backup_path = merges_path.with_name("merges.txt.orig")
    if not backup_path.exists():
        try:
            shutil.copy2(merges_path, backup_path)
        except Exception:
            pass
    tmp_path = merges_path.with_name("merges.txt.tmp")
    tmp_path.write_text("\n".join(kept) + "\n", encoding="utf-8", newline="\n")
    tmp_path.replace(merges_path)
    _purge_stale_tela_prompt_blobs()
    return True, removed_cnt


def _sync_combined_root_license_file() -> None:
    root_lic = TELA_ROOT / "LICENSE"
    ui_lic = STUDIO_DIR / "LICENSE"
    raw_eng = root_lic.read_text(encoding="utf-8", errors="replace") if root_lic.is_file() else ""
    pure_eng = _extract_pure_engine_license_text(raw_eng)
    if not ui_lic.is_file():
        return
    ui_txt = ui_lic.read_text(encoding="utf-8", errors="replace").strip()
    bar = "=" * 80
    combined_doc = (
        f"{bar}\n"
        f"TELA STUDIO PRO — MULTI-COMPONENT SOFTWARE LICENSE & ATTRIBUTION NOTICE\n"
        f"{bar}\n\n"
        f"This distribution consists of two distinct software layers governed by their\n"
        f"respective licenses below:\n\n"
        f"  PART 1: Tela Studio Pro Web UI, Compiled Studio Core & Portable Tools (`studio/`, `*.bat`)\n"
        f"          -> Proprietary Freeware License (All Rights Reserved — Free to Use, No Copy/Modify/Rebrand)\n"
        f"          -> Copyright (c) 2026 Khumsub Reel (@khumsubreel)\n\n"
        f"  PART 2: Core C++/CUDA Inference Engine (`bin/tela.exe` & `presets/`)\n"
        f"          -> Sfumato AI — Tela (Business Source License 1.1)\n"
        f"          -> Copyright (c) 2026 ScrapeGraphAI Inc. (d/b/a Sfumato AI)\n\n\n"
        f"{bar}\n"
        f"PART 1: TELA STUDIO PRO WEB UI & PORTABLE STUDIO LAYER\n"
        f"{bar}\n\n"
        f"{ui_txt}\n\n\n"
        f"{bar}\n"
        f"PART 2: CORE INFERENCE ENGINE — SFUMATO AI TELA (UNMODIFIED UPSTREAM LICENSE)\n"
        f"Source: https://github.com/sfumato-ai/tela\n"
        f"{bar}\n\n"
        f"{pure_eng}\n"
    )
    root_lic.write_text(combined_doc, encoding="utf-8", newline="\n")


class UpdateManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.phase = "idle"
        self.percent = 0
        self.message = ""
        self.target_version = ""
        self.new_version = ""
        self.added_presets: list[str] = []
        self.error = ""
        self.last_checked_info: dict = {}

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "running": self.running,
                "phase": self.phase,
                "percent": self.percent,
                "message": self.message,
                "target_version": self.target_version,
                "new_version": self.new_version,
                "added_presets": list(self.added_presets),
                "error": self.error,
            }

    def check_latest(self) -> dict:
        cur_ver, cuda_var = _detect_local_tela_version_and_cuda()
        req = urllib.request.Request(
            GITHUB_LATEST_RELEASE_API,
            headers={
                "User-Agent": "TelaStudioPro-Updater/1.0",
                "Accept": "application/vnd.github+json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=12.0) as resp:
                rel = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            return {"ok": False, "error": f"เชื่อมต่อ GitHub ไม่สำเร็จ: {exc}"}

        tag_name = str(rel.get("tag_name") or "").strip()
        latest_ver = tag_name.lstrip("vV") or cur_ver
        has_update = _parse_semver(latest_ver) > _parse_semver(cur_ver)

        if IS_WINDOWS:
            preferred_name = f"tela-windows-x86_64-{cuda_var}.zip"
            fallback_name = "tela-windows-x86_64.zip"
        else:
            preferred_name = f"tela-linux-x86_64-{cuda_var}.tar.gz"
            fallback_name = "tela-linux-x86_64.tar.gz"
        assets = rel.get("assets") or []
        chosen = next((a for a in assets if a.get("name") == preferred_name), None)
        if not chosen:
            chosen = next((a for a in assets if a.get("name") == fallback_name), None)

        asset_name = chosen.get("name", preferred_name) if chosen else preferred_name
        dl_url = (
            chosen.get("browser_download_url")
            if chosen
            else f"https://github.com/sfumato-ai/tela/releases/download/{tag_name}/{preferred_name}"
        )
        size_mb = round((chosen.get("size") or 0) / (1024 * 1024), 1) if chosen else 0.0

        highlights_th, highlights_en = _summarize_release_highlights(latest_ver, str(rel.get("body") or ""))
        info = {
            "ok": True,
            "ui_version": get_current_ui_version(),
            "current_version": cur_ver,
            "latest_version": latest_ver,
            "tag_name": tag_name or f"v{latest_ver}",
            "cuda_variant": cuda_var,
            "has_update": has_update,
            "asset_name": asset_name,
            "asset_size_mb": size_mb,
            "download_url": dl_url,
            "release_url": rel.get("html_url") or "https://github.com/sfumato-ai/tela/releases",
            "published_at": rel.get("published_at") or "",
            "highlights_th": highlights_th,
            "highlights_en": highlights_en,
        }
        with self.lock:
            self.last_checked_info = info
        return info

    def start_update(self) -> dict:
        if RENDER_MGR.running or QUANT_MGR.running:
            return {"ok": False, "error": "กรุณารอให้งานเรนเดอร์หรือการแปลงโมเดลเสร็จสิ้นก่อนอัปเดตเอ็นจินครับ"}

        WARM_MGR.stop()

        with self.lock:
            if self.running:
                return {"ok": False, "error": "กำลังดำเนินการอัปเดตอยู่ครับ"}
            info = dict(self.last_checked_info)

        if not info.get("download_url"):
            info = self.check_latest()
            if not info.get("ok"):
                return info

        dl_url = str(info.get("download_url") or "")
        if not dl_url.startswith("https://github.com/sfumato-ai/tela/releases/"):
            return {"ok": False, "error": "URL ดาวน์โหลดไม่อยู่ในคลังทางการของ sfumato-ai/tela"}

        target_ver = info.get("latest_version") or ""
        with self.lock:
            self.running = True
            self.phase = "downloading"
            self.percent = 1
            self.target_version = target_ver
            self.new_version = ""
            self.added_presets = []
            self.error = ""
            self.message = f"กำลังเชื่อมต่อดาวน์โหลด Tela v{target_ver} ({info.get('cuda_variant', 'cu134')})..."

        t = threading.Thread(target=self._update_worker, args=(dl_url, target_ver), daemon=True)
        t.start()
        return {"ok": True, "target_version": target_ver}

    def _update_worker(self, dl_url: str, target_ver: str) -> None:
        tmp_dir = Path(tempfile.mkdtemp(prefix="tela_update_"))
        is_tar_gz = dl_url.lower().endswith((".tar.gz", ".tgz"))
        pkg_path = tmp_dir / ("tela_update.tar.gz" if is_tar_gz else "tela_update.zip")
        bak_bin = tmp_dir / "bin_backup"
        bin_dir = TELA_ROOT / "bin"
        protected_top_dirs = {"studio", "models", "outputs", "skills"}
        preserve_bins = {"ffmpeg.exe", "ffprobe.exe", "ffmpeg", "ffprobe"}

        try:
            req = urllib.request.Request(dl_url, headers={"User-Agent": "TelaStudioPro-Updater/1.0"})
            with urllib.request.urlopen(req, timeout=60.0) as resp:
                total = int(resp.headers.get("Content-Length") or 0)
                downloaded = 0
                with pkg_path.open("wb") as out_f:
                    while True:
                        chunk = resp.read(524288)
                        if not chunk:
                            break
                        out_f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            pct = min(88, max(2, int(downloaded * 88 / total)))
                            dl_mb = downloaded / (1024 * 1024)
                            tot_mb = total / (1024 * 1024)
                            with self.lock:
                                self.percent = pct
                                self.message = f"⬇ ดาวน์โหลด v{target_ver}: {dl_mb:.0f}/{tot_mb:.0f} MB ({pct}%)"

            with self.lock:
                self.phase = "extracting"
                self.percent = 91
                self.message = f"📦 กำลังแตกไฟล์ติดตั้ง Tela v{target_ver}..."

            if bin_dir.is_dir():
                shutil.copytree(bin_dir, bak_bin)
                for old_bin in bin_dir.glob("*"):
                    if old_bin.is_file() and old_bin.name.lower() not in preserve_bins:
                        old_bin.unlink(missing_ok=True)

            root_resolved = str(TELA_ROOT.resolve())
            if is_tar_gz:
                with tarfile.open(pkg_path, "r:gz") as tf:
                    for member in tf.getmembers():
                        norm_rel = member.name.replace("\\", "/").lstrip("/")
                        if not norm_rel or norm_rel in (".", "./"):
                            continue
                        if norm_rel.startswith("./"):
                            norm_rel = norm_rel[2:]
                        top_seg = norm_rel.split("/", 1)[0].lower()
                        if top_seg in protected_top_dirs:
                            continue
                        if member.issym() or member.islnk():
                            continue
                        dest = (TELA_ROOT / norm_rel).resolve()
                        if not str(dest).startswith(root_resolved):
                            raise RuntimeError(f"Unsafe archive entry blocked: {member.name}")
                        if member.isdir():
                            dest.mkdir(parents=True, exist_ok=True)
                        elif member.isfile():
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            src_f = tf.extractfile(member)
                            if src_f is not None:
                                with src_f, dest.open("wb") as dst_f:
                                    shutil.copyfileobj(src_f, dst_f)
                            if not IS_WINDOWS and (top_seg == "bin" or dest.suffix in (".so", ".sh") or ".so." in dest.name):
                                dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            else:
                with zipfile.ZipFile(pkg_path, "r") as zf:
                    for member in zf.infolist():
                        norm_rel = member.filename.replace("\\", "/").lstrip("/")
                        if not norm_rel:
                            continue
                        top_seg = norm_rel.split("/", 1)[0].lower()
                        if top_seg in protected_top_dirs:
                            continue
                        dest = (TELA_ROOT / norm_rel).resolve()
                        if not str(dest).startswith(root_resolved):
                            raise RuntimeError(f"Unsafe archive entry blocked: {member.filename}")
                        if member.is_dir():
                            dest.mkdir(parents=True, exist_ok=True)
                        else:
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            with zf.open(member, "r") as src_f, dest.open("wb") as dst_f:
                                shutil.copyfileobj(src_f, dst_f)

            if not IS_WINDOWS and TELA_EXE.is_file():
                TELA_EXE.chmod(TELA_EXE.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            # Re-wrap root LICENSE so Khumsub Reel's Part 1 Web UI license is never erased by upstream engine extraction
            try:
                _sync_combined_root_license_file()
            except Exception:
                pass
            try:
                ensure_qwen2_thai_safe_merges()
            except Exception:
                pass

            with self.lock:
                self.phase = "verifying"
                self.percent = 97
                self.message = f"🔍 กำลังตรวจสอบความสมบูรณ์ของ {TELA_EXE.name}..."

            chk = subprocess.run(
                [str(TELA_EXE), "--help"],
                capture_output=True,
                text=True,
                env=base_tela_env(),
                timeout=10.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if chk.returncode != 0:
                raise RuntimeError(f"{TELA_EXE.name} ใหม่ไม่ผ่านการทดสอบ --help ระบบกำลังกู้คืนเวอร์ชันเดิมอัตโนมัติ")

            verified_ver, _ = _detect_local_tela_version_and_cuda()
            try:
                _, newly_imported_presets = sync_presets_catalog()
            except Exception:
                newly_imported_presets = []
            preset_sfx = f" (เพิ่ม Preset ใหม่ {len(newly_imported_presets)} รายการ)" if newly_imported_presets else ""
            with self.lock:
                self.running = False
                self.phase = "done"
                self.percent = 100
                self.new_version = verified_ver
                self.added_presets = list(newly_imported_presets)
                self.message = f"✓ อัปเดตเป็น Tela v{verified_ver} สำเร็จ!{preset_sfx}"
        except Exception as exc:
            if bak_bin.is_dir():
                try:
                    bin_dir.mkdir(parents=True, exist_ok=True)
                    for bf in bak_bin.glob("*"):
                        if bf.is_file():
                            shutil.copy2(bf, bin_dir / bf.name)
                except Exception:
                    pass
            with self.lock:
                self.running = False
                self.phase = "error"
                self.error = str(exc)
                self.message = f"✖ อัปเดตไม่สำเร็จ: {exc}"
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)


UPDATE_MGR = UpdateManager()
MODEL_DL_MGR = model_downloader.ModelDownloadManager()


# ---------------------------------------------------------------------------
# Tela Studio Pro Lightweight UI Patch Updater (ui_manifest.json on GitHub)
# ---------------------------------------------------------------------------
UI_GITHUB_REPO = "pong159/Tela-Studio-Pro-Portable"
UI_GITHUB_BRANCH = "main"
UI_RAW_BASE_URL = f"https://raw.githubusercontent.com/{UI_GITHUB_REPO}/{UI_GITHUB_BRANCH}"
UI_MIRROR_BASE_URLS: tuple[str, ...] = (
    UI_RAW_BASE_URL,
    f"https://github.com/{UI_GITHUB_REPO}/raw/refs/heads/{UI_GITHUB_BRANCH}",
    f"https://cdn.jsdelivr.net/gh/{UI_GITHUB_REPO}@{UI_GITHUB_BRANCH}",
)
UI_MANIFEST_URL = f"{UI_RAW_BASE_URL}/ui_manifest.json"

UI_PATCH_ALLOWED_EXTS = {
    ".py",
    ".js",
    ".html",
    ".css",
    ".json",
    ".ps1",
    ".md",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".svg",
    ".ico",
}

UI_PATCH_PROTECTED_FILES = {
    "studio/settings.json",
    "studio/presets.json",
    "studio/thai_draft.txt",
    "studio/agent_prompt.txt",
    "studio/python_path.txt",
    "studio/ui_version.json",
}

UI_BARE_FILENAME_MAP = {
    "app.js": "studio/static/app.js",
    "index.html": "studio/static/index.html",
    "styles.css": "studio/static/styles.css",
    "i18n.js": "studio/static/i18n.js",
    "favicon.png": "studio/static/favicon.png",
    "server.py": "studio/server.py",
    "h3_compiler.py": "studio/h3_compiler.py",
    "metadata_bridge.py": "studio/metadata_bridge.py",
    "model_downloader.py": "studio/model_downloader.py",
    "two_stage_runner.py": "studio/two_stage_runner.py",
    "manual_th.html": "studio/manual_th.html",
    "portable_setup.ps1": "studio/portable_setup.ps1",
    "presets.json": "studio/presets.json",
}


def _normalize_ui_patch_entry(entry: object) -> dict | None:
    if isinstance(entry, str):
        raw_path = entry.strip()
        raw_remote = ""
        sha256_hex = ""
        size_bytes = 0
    elif isinstance(entry, dict):
        raw_path = str(entry.get("path") or entry.get("local") or entry.get("file") or "").strip()
        raw_remote = str(entry.get("remote") or "").strip()
        sha256_hex = str(entry.get("sha256") or "").strip().lower()
        try:
            size_bytes = int(entry.get("size") or 0)
        except Exception:
            size_bytes = 0
    else:
        return None

    if not raw_path:
        return None
    norm = raw_path.replace("\\", "/").lstrip("/")
    if ".." in norm.split("/"):
        return None
    if "/" not in norm and norm.lower() in UI_BARE_FILENAME_MAP:
        norm = UI_BARE_FILENAME_MAP[norm.lower()]
    elif norm.startswith("static/"):
        norm = f"studio/{norm}"
    if not norm.startswith("studio/") or norm.startswith("studio/_runtime/"):
        return None
    if norm.lower() in UI_PATCH_PROTECTED_FILES:
        return None
    if Path(norm).suffix.lower() not in UI_PATCH_ALLOWED_EXTS:
        return None

    dest = (TELA_ROOT / norm).resolve()
    studio_resolved = str(STUDIO_DIR.resolve())
    if not str(dest).startswith(studio_resolved):
        return None

    remote_rel = (raw_remote.replace("\\", "/").lstrip("/") if raw_remote else norm)
    if ".." in remote_rel.split("/"):
        return None

    return {
        "path": norm,
        "remote": remote_rel,
        "sha256": sha256_hex if re.match(r"^[0-9a-f]{64}$", sha256_hex) else "",
        "size": max(0, size_bytes),
    }


def _file_sha256(p: Path) -> str:
    if not p.is_file():
        return ""
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            chunk = f.read(131072)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def request_graceful_server_restart(delay_s: float = 0.9) -> None:
    def _worker():
        global SERVER_RESTART_REQUESTED
        time.sleep(max(0.2, delay_s))
        SERVER_RESTART_REQUESTED = True
        try:
            WARM_MGR.stop()
        except Exception:
            pass
        if HTTP_SERVER is not None:
            try:
                HTTP_SERVER.shutdown()
            except Exception:
                pass

    threading.Thread(target=_worker, daemon=True).start()


def is_admin_dev_workspace() -> bool:
    return (
        (STUDIO_DIR / ".admin_dev_lock").is_file()
        or (STUDIO_DIR / "build_ui_manifest.py").is_file()
        or (TELA_ROOT / "Build_All_For_GitHub.bat").is_file()
    )


class UIUpdateManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self.phase = "idle"
        self.percent = 0
        self.message = ""
        self.target_version = ""
        self.new_version = ""
        self.needs_restart = False
        self.updated_files: list[str] = []
        self.error = ""
        self.last_checked_info: dict = {}
        self.last_checked_ts: float = 0.0

    @staticmethod
    def _fetch_remote_with_retry(
        rel_paths: list[str],
        expected_sha256: str = "",
        timeout_s: float = 16.0,
    ) -> tuple[bytes | None, int, Exception | None]:
        """
        Fetches a UI file across primary GitHub Raw + backup mirrors (`github.com/raw` & `jsDelivr`),
        automatically retrying transient HTTP 429/500/502/503/504 and network timeouts.
        Returns `(data_bytes, last_http_code, last_exception)`.
        """
        transient_codes = {429, 500, 502, 503, 504}
        last_code = 0
        last_err: Exception | None = None
        saw_only_404 = True

        for round_idx in range(2):
            if round_idx > 0:
                time.sleep(0.95 * round_idx)
            ts = int(time.time()) + round_idx
            for base_url in UI_MIRROR_BASE_URLS:
                for rel_p in rel_paths:
                    clean_rel = rel_p.lstrip("/")
                    url = f"{base_url}/{clean_rel}?t={ts}"
                    req = urllib.request.Request(
                        url,
                        headers={
                            "User-Agent": "TelaStudioPro-UIUpdater/1.2",
                            "Cache-Control": "no-cache, no-store, must-revalidate",
                            "Pragma": "no-cache",
                        },
                    )
                    try:
                        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                            data = resp.read()
                        if not data:
                            saw_only_404 = False
                            last_err = RuntimeError("ขนาดไฟล์ที่ตอบกลับมาเป็น 0 ไบต์")
                            continue
                        if expected_sha256:
                            got_sha = hashlib.sha256(data).hexdigest().lower()
                            if got_sha != expected_sha256.lower():
                                saw_only_404 = False
                                last_err = RuntimeError(
                                    f"รหัสตรวจสอบความถูกต้อง (SHA-256) ของ {clean_rel} ยังไม่อัปเดตบน CDN นี้"
                                )
                                continue
                        return data, 200, None
                    except urllib.error.HTTPError as he:
                        last_code = he.code
                        last_err = he
                        if he.code == 404:
                            continue
                        saw_only_404 = False
                        if he.code in transient_codes:
                            continue
                        return None, he.code, he
                    except Exception as exc:
                        saw_only_404 = False
                        last_err = exc
                        continue

        if saw_only_404 and last_code == 404:
            return None, 404, last_err
        return None, last_code, last_err

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "running": self.running,
                "phase": self.phase,
                "percent": self.percent,
                "message": self.message,
                "target_version": self.target_version,
                "new_version": self.new_version,
                "needs_restart": self.needs_restart,
                "updated_files": list(self.updated_files),
                "error": self.error,
                "ui_version": get_current_ui_version(),
            }

    def check_latest(self) -> dict:
        cur_ver = get_current_ui_version()
        raw_bytes, http_code, fetch_err = self._fetch_remote_with_retry(["ui_manifest.json"], timeout_s=12.0)
        if raw_bytes is None:
            if http_code == 404:
                info = {
                    "ok": True,
                    "current_version": cur_ver,
                    "latest_version": cur_ver,
                    "has_update": False,
                    "no_manifest_yet": True,
                    "notes_th": [],
                    "notes_en": [],
                    "files": [],
                    "changed_files": [],
                    "needs_restart": False,
                    "repo_url": f"https://github.com/{UI_GITHUB_REPO}",
                }
                with self.lock:
                    self.last_checked_info = info
                    self.last_checked_ts = time.monotonic()
                return info
            if http_code:
                return {"ok": False, "error": f"โหลด ui_manifest.json ไม่สำเร็จ (HTTP {http_code})"}
            return {"ok": False, "error": f"เชื่อมต่อ GitHub ไม่สำเร็จ: {fetch_err}"}

        try:
            manifest = json.loads(raw_bytes.decode("utf-8-sig"))
        except Exception as exc:
            return {"ok": False, "error": f"อ่านไฟล์ ui_manifest.json ไม่สำเร็จ: {exc}"}

        if not isinstance(manifest, dict):
            return {"ok": False, "error": "รูปแบบไฟล์ ui_manifest.json บน GitHub ไม่ถูกต้อง"}

        latest_ver = str(manifest.get("version") or manifest.get("ui_version") or "").strip().lstrip("vV") or cur_ver
        raw_notes_th = manifest.get("notes_th") if isinstance(manifest.get("notes_th"), list) else manifest.get("notes")
        raw_notes_en = manifest.get("notes_en") if isinstance(manifest.get("notes_en"), list) else raw_notes_th
        notes_th = [str(x).strip() for x in (raw_notes_th or []) if str(x).strip()][:12]
        notes_en = [str(x).strip() for x in (raw_notes_en or []) if str(x).strip()][:12]

        parsed_files: list[dict] = []
        seen_paths: set[str] = set()
        for raw_f in manifest.get("files") or []:
            item = _normalize_ui_patch_entry(raw_f)
            if item and item["path"] not in seen_paths:
                seen_paths.add(item["path"])
                parsed_files.append(item)

        ver_newer = _parse_semver(latest_ver) > _parse_semver(cur_ver)
        changed_files: list[dict] = []
        for item in parsed_files:
            local_p = TELA_ROOT / item["path"]
            if item["sha256"]:
                if _file_sha256(local_p) != item["sha256"]:
                    changed_files.append(item)
            elif ver_newer or not local_p.is_file():
                changed_files.append(item)

        admin_locked = is_admin_dev_workspace()
        remote_pub = str(manifest.get("published_at") or manifest.get("updated_at") or "").strip()
        # Admin / Developer workspace lock: never offer or pull GitHub UI patches over the author's master source
        local_staged_manifest = TELA_ROOT / "github_upload" / "ui_manifest.json"
        if admin_locked:
            changed_files = []
        elif not ver_newer and changed_files and local_staged_manifest.is_file():
            try:
                local_doc = json.loads(local_staged_manifest.read_text(encoding="utf-8"))
                local_pub = str(local_doc.get("published_at") or "").strip()
                if local_pub and (not remote_pub or local_pub > remote_pub):
                    changed_files = []
            except Exception:
                pass

        has_update = (not admin_locked) and bool(changed_files) and (_parse_semver(latest_ver) >= _parse_semver(cur_ver))
        if (not admin_locked) and ver_newer and parsed_files and not changed_files and all(not f["sha256"] for f in parsed_files):
            changed_files = list(parsed_files)
            has_update = True

        needs_restart = any(f["path"].lower().endswith(".py") for f in changed_files)
        total_kb = round(sum(f.get("size", 0) for f in changed_files) / 1024.0, 1)

        if _parse_semver(cur_ver) > _parse_semver(latest_ver):
            latest_ver = cur_ver

        info = {
            "ok": True,
            "current_version": cur_ver,
            "latest_version": latest_ver,
            "has_update": has_update,
            "admin_dev_locked": admin_locked,
            "no_manifest_yet": False,
            "published_at": str(manifest.get("published_at") or manifest.get("updated_at") or ""),
            "notes_th": notes_th,
            "notes_en": notes_en,
            "files": [f["path"] for f in parsed_files],
            "changed_files": [f["path"] for f in changed_files],
            "_resolved_entries": changed_files,
            "total_kb": total_kb,
            "needs_restart": needs_restart,
            "repo_url": f"https://github.com/{UI_GITHUB_REPO}",
        }
        with self.lock:
            self.last_checked_info = info
            self.last_checked_ts = time.monotonic()
        return info

    def start_update(self) -> dict:
        if is_admin_dev_workspace():
            return {
                "ok": False,
                "error": "🛡️ ล็อกป้องกันแอดมิน: เครื่องนี้เป็นเครื่องต้นฉบับของผู้พัฒนา ระบบปิดปุ่มอัปเดต UI จาก GitHub เพื่อป้องกันโค้ดย้อนกลับอัตโนมัติครับ",
            }
        if RENDER_MGR.running or QUANT_MGR.running or UPDATE_MGR.running:
            return {"ok": False, "error": "กรุณารอให้งานเรนเดอร์หรือการอัปเดตเอ็นจินเสร็จสิ้นก่อนอัปเดต UI ครับ"}

        with self.lock:
            if self.running:
                return {"ok": False, "error": "กำลังดำเนินการอัปเดต UI อยู่ครับ"}
            cached_info = dict(self.last_checked_info) if self.last_checked_info else {}
            cached_age_s = (time.monotonic() - self.last_checked_ts) if self.last_checked_ts > 0 else 999999.0

        info = self.check_latest()
        if not info.get("ok"):
            if cached_info.get("ok") and cached_info.get("_resolved_entries") and cached_age_s <= 600.0:
                info = cached_info
            else:
                return info
        entries = list(info.get("_resolved_entries") or [])
        target_ver = str(info.get("latest_version") or get_current_ui_version())
        if not entries:
            return {"ok": False, "error": f"UI เป็นเวอร์ชันล่าสุดแล้ว (v{target_ver}) ไม่มีไฟล์ที่ต้องอัปเดตครับ"}

        with self.lock:
            self.running = True
            self.phase = "downloading"
            self.percent = 5
            self.target_version = target_ver
            self.new_version = ""
            self.needs_restart = any(e["path"].lower().endswith(".py") for e in entries)
            self.updated_files = []
            self.error = ""
            self.message = f"กำลังดาวน์โหลดไฟล์อัปเดต UI v{target_ver} ({len(entries)} ไฟล์)..."

        t = threading.Thread(target=self._update_worker, args=(entries, target_ver), daemon=True)
        t.start()
        return {
            "ok": True,
            "target_version": target_ver,
            "file_count": len(entries),
            "needs_restart": any(e["path"].lower().endswith(".py") for e in entries),
        }

    def _download_patch_bytes(self, entry: dict) -> bytes:
        rel_candidates = [entry["remote"]]
        bare_name = Path(entry["path"]).name
        if bare_name not in rel_candidates:
            rel_candidates.append(bare_name)

        data, http_code, last_err = self._fetch_remote_with_retry(
            rel_candidates,
            expected_sha256=entry.get("sha256") or "",
            timeout_s=25.0,
        )
        if data is not None:
            return data
        if http_code == 404:
            raise RuntimeError(f"ไม่พบไฟล์ {entry['remote']} บนหน้าแรก GitHub")
        if http_code:
            raise RuntimeError(f"ดาวน์โหลด {entry['path']} ไม่สำเร็จ (HTTP {http_code})")
        raise RuntimeError(f"ดาวน์โหลด {entry['path']} ไม่สำเร็จ: {last_err}")

    def _update_worker(self, entries: list[dict], target_ver: str) -> None:
        tmp_dir = Path(tempfile.mkdtemp(prefix="tela_ui_patch_"))
        stage_dir = tmp_dir / "staged"
        bak_dir = tmp_dir / "backup"
        stage_dir.mkdir(parents=True, exist_ok=True)
        bak_dir.mkdir(parents=True, exist_ok=True)
        applied_paths: list[str] = []

        try:
            total_n = len(entries)
            staged_pairs: list[tuple[dict, Path, Path]] = []
            for idx, entry in enumerate(entries, start=1):
                pct = min(80, max(8, int(idx * 75 / max(1, total_n))))
                with self.lock:
                    self.percent = pct
                    self.message = f"⬇ ดาวน์โหลด ({idx}/{total_n}): {entry['path']}"

                data = self._download_patch_bytes(entry)
                if not data:
                    raise RuntimeError(f"ไฟล์ {entry['path']} ที่ดาวน์โหลดมามีขนาด 0 ไบต์")

                if entry["sha256"]:
                    got_hash = hashlib.sha256(data).hexdigest().lower()
                    if got_hash != entry["sha256"]:
                        raise RuntimeError(
                            f"รหัสตรวจสอบความถูกต้อง (SHA-256) ของ {entry['path']} ไม่ตรงกับ ui_manifest.json (ลองรอ CDN GitHub อัปเดต 1-2 นาทีแล้วกดใหม่)"
                        )

                if entry["path"].lower().endswith(".py"):
                    try:
                        src_txt = data.decode("utf-8-sig")
                        compile(src_txt, entry["path"], "exec")
                    except Exception as syn_exc:
                        raise RuntimeError(f"ไฟล์ Python {entry['path']} ไม่ผ่านการตรวจสอบไวยากรณ์: {syn_exc}") from syn_exc

                st_file = stage_dir / entry["path"]
                st_file.parent.mkdir(parents=True, exist_ok=True)
                st_file.write_bytes(data)
                staged_pairs.append((entry, st_file, TELA_ROOT / entry["path"]))

            with self.lock:
                self.phase = "applying"
                self.percent = 88
                self.message = f"📦 กำลังเขียนทับไฟล์อัปเดต UI v{target_ver}..."

            last_bak_root = RUNTIME_DIR / "ui_patch_backup"
            shutil.rmtree(last_bak_root, ignore_errors=True)
            last_bak_root.mkdir(parents=True, exist_ok=True)

            for entry, st_file, dest_file in staged_pairs:
                if dest_file.is_file():
                    b_file = bak_dir / entry["path"]
                    b_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dest_file, b_file)
                    lb_file = last_bak_root / entry["path"]
                    lb_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(dest_file, lb_file)

                dest_file.parent.mkdir(parents=True, exist_ok=True)
                tmp_dest = dest_file.with_name(dest_file.name + ".upd_tmp")
                shutil.copy2(st_file, tmp_dest)
                os.replace(tmp_dest, dest_file)
                applied_paths.append(entry["path"])

            UI_VERSION_FILE.write_text(
                json.dumps(
                    {
                        "version": target_ver,
                        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
                        "files": applied_paths,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            needs_restart = any(p.lower().endswith(".py") for p in applied_paths)
            with self.lock:
                self.running = False
                self.phase = "done"
                self.percent = 100
                self.new_version = target_ver
                self.needs_restart = needs_restart
                self.updated_files = list(applied_paths)
                self.message = (
                    f"✓ อัปเดต UI v{target_ver} สำเร็จ! กำลังรีสตาร์ทเซิร์ฟเวอร์อัตโนมัติ..."
                    if needs_restart
                    else f"✓ อัปเดต UI เป็น v{target_ver} สำเร็จ! กำลังรีเฟรชหน้าเว็บ..."
                )

            if needs_restart:
                request_graceful_server_restart(1.1)

        except Exception as exc:
            for rel_p in applied_paths:
                b_file = bak_dir / rel_p
                dest_file = TELA_ROOT / rel_p
                if b_file.is_file():
                    try:
                        shutil.copy2(b_file, dest_file)
                    except Exception:
                        pass
            with self.lock:
                self.running = False
                self.phase = "error"
                self.error = str(exc)
                self.message = f"✖ อัปเดต UI ไม่สำเร็จ: {exc}"
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)


UI_UPDATE_MGR = UIUpdateManager()


# ---------------------------------------------------------------------------
# YouTube Tutorial Playlist Monitor (Auto-Detects New Tutorials Without API Key)
# ---------------------------------------------------------------------------
YT_TUTORIAL_PLAYLIST_ID = "PLOtXxqWwc7Tk"
YT_TUTORIAL_STARTER_VID = "oe8kB1FmEo0"
YT_TUTORIAL_PLAYLIST_URL = "https://youtube.com/playlist?list=PLOtXxqWwc7Tk&si=LstnubrocQrHhU01"
YT_BASELINE_VIDEO_IDS: tuple[str, ...] = (
    "aFeDRvqkFdI",
    "xCh7n4cGbe0",
    "Ge-m_W9346Q",
    "1wPV4j_beX8",
    "33xw6D6Q6dk",
    "ag38vPhRStI",
    "14KzBUHpY3U",
    "ZCDgBkgW0iI",
    "JdVDJqZFyGs",
    "CJtZiQTO9L4",
    "YaLLgAQXEXM",
    "x7VhTplXx3Q",
    "RnyPTUgVgZ8",
    "Ss-GQdrw04g",
    "bCwxtdVFinA",
    "S0OBW2kCH3o",
    "Zslwck72jGc",
    "1JACRZJnVNs",
    "IBo6WGLsft4",
    "Bi86XGGJ6PA",
    "6euZEceRSXo",
    "fEYQEcdrJH0",
    "HbejJy9ORLs",
    "oe8kB1FmEo0",
)


class YouTubeTutorialMonitor:
    CACHE_TTL_S = 900.0

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self._cached_videos: list[dict] = []
        self._last_fetch_ts: float = 0.0

    def _seen_file(self) -> Path:
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        return RUNTIME_DIR / "yt_tutorials_seen.json"

    def _load_seen_ids(self) -> set[str]:
        seen = set(YT_BASELINE_VIDEO_IDS)
        p = self._seen_file()
        if p.is_file():
            try:
                raw = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(raw, dict) and isinstance(raw.get("seen_ids"), list):
                    for v in raw["seen_ids"]:
                        if isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", v):
                            seen.add(v)
            except Exception:
                pass
        return seen

    def _save_seen_ids(self, seen: set[str]) -> None:
        p = self._seen_file()
        payload = {"playlist_id": YT_TUTORIAL_PLAYLIST_ID, "seen_ids": sorted(seen)}
        try:
            p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    @staticmethod
    def _extract_yt_initial_videos(html_text: str) -> list[dict]:
        m = re.search(r"var\s+ytInitialData\s*=\s*(\{.*?\});</script>", html_text, re.S)
        if not m:
            return []
        try:
            data = json.loads(m.group(1))
        except Exception:
            return []

        found: list[dict] = []
        seen_vids: set[str] = set()

        def _add_vid(vid: str, title: str) -> None:
            vid = (vid or "").strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid) or vid in seen_vids:
                return
            seen_vids.add(vid)
            found.append(
                {
                    "video_id": vid,
                    "title": (title or "").strip(),
                    "url": f"https://www.youtube.com/watch?v={vid}&list={YT_TUTORIAL_PLAYLIST_ID}",
                }
            )

        def _walk(node) -> None:
            if isinstance(node, dict):
                lvm = node.get("lockupViewModel")
                if isinstance(lvm, dict):
                    cid = lvm.get("contentId", "")
                    meta = (lvm.get("metadata") or {}).get("lockupMetadataViewModel") or {}
                    title = ((meta.get("title") or {}).get("content")) or ""
                    _add_vid(cid, title)
                for r_key in ("playlistVideoRenderer", "playlistPanelVideoRenderer"):
                    ren = node.get(r_key)
                    if isinstance(ren, dict):
                        vid = ren.get("videoId", "")
                        t_obj = ren.get("title") or {}
                        title = t_obj.get("simpleText") or "".join(
                            (r.get("text") or "") for r in (t_obj.get("runs") or []) if isinstance(r, dict)
                        )
                        _add_vid(vid, title)
                for val in node.values():
                    _walk(val)
            elif isinstance(node, list):
                for item in node:
                    _walk(item)

        _walk(data)
        return found

    def _fetch_playlist_videos(self) -> list[dict]:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "th,en-US;q=0.9,en;q=0.8",
        }
        urls = (
            f"https://www.youtube.com/playlist?list={YT_TUTORIAL_PLAYLIST_ID}",
            f"https://www.youtube.com/watch?v={YT_TUTORIAL_STARTER_VID}&list={YT_TUTORIAL_PLAYLIST_ID}",
        )
        for url in urls:
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=6.0) as resp:
                    html_text = resp.read().decode("utf-8", "ignore")
                videos = self._extract_yt_initial_videos(html_text)
                if videos:
                    return videos
            except Exception:
                continue
        return []

    def check(self, force: bool = False) -> dict:
        now = time.time()
        with self.lock:
            use_cache = (
                not force
                and bool(self._cached_videos)
                and (now - self._last_fetch_ts) < self.CACHE_TTL_S
            )
            videos = list(self._cached_videos) if use_cache else []

        if not use_cache:
            fetched = self._fetch_playlist_videos()
            with self.lock:
                if fetched:
                    self._cached_videos = fetched
                    self._last_fetch_ts = now
                videos = list(self._cached_videos)

        with self.lock:
            seen_ids = self._load_seen_ids()

        unseen = [v for v in videos if v["video_id"] not in seen_ids]
        starter_url = YT_TUTORIAL_PLAYLIST_URL
        return {
            "ok": bool(videos),
            "playlist_id": YT_TUTORIAL_PLAYLIST_ID,
            "starter_url": starter_url,
            "total_count": len(videos),
            "videos": videos,
            "unseen_count": len(unseen),
            "unseen_videos": unseen,
        }

    def mark_seen(self, extra_ids: list[str] | None = None) -> dict:
        with self.lock:
            seen_ids = self._load_seen_ids()
            for v in self._cached_videos:
                seen_ids.add(v["video_id"])
            if isinstance(extra_ids, list):
                for vid in extra_ids:
                    if isinstance(vid, str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", vid.strip()):
                        seen_ids.add(vid.strip())
            self._save_seen_ids(seen_ids)
            total = len(self._cached_videos)
        return {
            "ok": True,
            "playlist_id": YT_TUTORIAL_PLAYLIST_ID,
            "total_count": total,
            "unseen_count": 0,
            "unseen_videos": [],
        }


YT_TUTORIAL_MON = YouTubeTutorialMonitor()


# ---------------------------------------------------------------------------
# HTTP Request Handler (Static UI + REST API + Byte-Range Video Streaming)
# ---------------------------------------------------------------------------
class StudioHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        return

    def _send_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def _serve_file(self, file_path: Path, cache_no_store: bool = False) -> None:
        if not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        ctype, _ = mimetypes.guess_type(str(file_path))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith(("text/", "application/javascript", "application/json")):
            ctype += "; charset=utf-8"

        file_size = file_path.stat().st_size
        range_hdr = self.headers.get("Range")
        if range_hdr and range_hdr.startswith("bytes="):
            m = re.match(r"bytes=(\d*)-(\d*)", range_hdr)
            if m:
                start = int(m.group(1)) if m.group(1) else 0
                end = int(m.group(2)) if m.group(2) else file_size - 1
                end = min(end, file_size - 1)
                if start <= end and start < file_size:
                    chunk_len = end - start + 1
                    try:
                        self.send_response(HTTPStatus.PARTIAL_CONTENT)
                        self.send_header("Content-Type", ctype)
                        self.send_header("Accept-Ranges", "bytes")
                        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                        self.send_header("Content-Length", str(chunk_len))
                        self.end_headers()
                        with file_path.open("rb") as f:
                            f.seek(start)
                            remaining = chunk_len
                            while remaining > 0:
                                data = f.read(min(65536, remaining))
                                if not data:
                                    break
                                self.wfile.write(data)
                                remaining -= len(data)
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                        pass
                    return

        try:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(file_size))
            if cache_no_store:
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.end_headers()
            with file_path.open("rb") as f:
                shutil.copyfileobj(f, self.wfile, length=65536)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return

    def do_GET(self):
        try:
            self._do_get_impl()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except Exception as exc:
            traceback.print_exc()
            if self.path.startswith("/api/"):
                self._send_json({"ok": False, "error": f"เกิดข้อผิดพลาดภายในเซิร์ฟเวอร์: {exc}"}, status=500)

    def _do_get_impl(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/models":
            self._send_json(discover_all())
            return
        if path == "/api/presets":
            self._send_json({"presets": load_presets()})
            return
        if path == "/api/ui-prefs":
            cur = load_settings()
            self._send_json(
                {
                    "ok": True,
                    "ui_language": normalize_ui_language(cur.get("ui_language"), "en"),
                    "ui_layout_mode": "pro" if str(cur.get("ui_layout_mode") or "").strip().lower() == "pro" else "simple",
                    "ui_theme": cur.get("ui_theme", ""),
                    "ui_font_scale": normalize_font_scale(cur.get("ui_font_scale", 1.0)),
                    "show_hover_tips": bool(cur.get("show_hover_tips", True)),
                    "comfy_setup_mode": cur.get("comfy_setup_mode", ""),
                    "hide_welcome_splash": bool(cur.get("hide_welcome_splash", False)),
                    "download_profile": cur.get("download_profile", ""),
                    "pro_unlocked": is_pro_unlocked(cur),
                }
            )
            return

        if path == "/api/preview/live":
            png_data = RENDER_MGR.get_live_preview_png()
            if not png_data:
                self.send_error(HTTPStatus.NO_CONTENT, "No live preview yet")
                return
            try:
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(png_data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(png_data)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass
            return

        if path == "/api/downloads/catalog":
            qs = urllib.parse.parse_qs(parsed.query)
            cfg = apply_runtime_settings(load_settings())
            hw = HW_MON.snapshot()
            gpu_cc = 120 if "50" in str(hw.get("gpu_name") or "") and any(k in str(hw.get("gpu_name") or "") for k in ("5060", "5070", "5080", "5090", "PRO 6000")) else 0
            if gpu_cc == 0 and TELA_EXE.is_file():
                try:
                    dp = subprocess.run(
                        [str(TELA_EXE), "doctor", "--json"],
                        capture_output=True,
                        text=True,
                        timeout=3.0,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    gpu_cc = int((json.loads(dp.stdout or "{}").get("gpu") or {}).get("cc") or 0)
                except Exception:
                    pass
            req_prof = (qs.get("profile", [""])[0] or cfg.get("download_profile") or "").strip().lower()
            use_cm_q = (qs.get("use_comfy", [""])[0] or "").strip().lower()
            if use_cm_q in {"0", "false", "no", "standalone"}:
                use_comfy = False
            elif use_cm_q in {"1", "true", "yes", "comfy"}:
                use_comfy = True
            else:
                use_comfy = str(cfg.get("comfy_setup_mode") or "").lower() != "standalone"
            cm_override = (qs.get("comfy_dir", [""])[0] or "").strip().strip('"')
            eff_cm = _normalize_comfy_models_dir(cm_override) if cm_override else COMFY_MODELS
            cat = model_downloader.build_model_catalog(
                tela_models_dir=TELA_MODELS,
                comfy_models_dir=eff_cm,
                use_comfy=use_comfy,
                profile=req_prof,
                gpu_cc=gpu_cc,
            )
            cat["ok"] = True
            cat["gpu_name"] = hw.get("gpu_name", "")
            cat["gpu_cc"] = gpu_cc
            cat["vram_total_gb"] = hw.get("vram_total_gb", 0.0)
            cat["ram_total_gb"] = hw.get("ram_total_gb", 0.0)
            cat["has_hf_token"] = bool(resolve_effective_hf_token(cfg))
            cat["hf_token_masked"] = h3_compiler.mask_api_key(resolve_effective_hf_token(cfg))
            cat["download_status"] = MODEL_DL_MGR.snapshot()
            self._send_json(cat)
            return

        if path == "/api/downloads/status":
            self._send_json(MODEL_DL_MGR.snapshot())
            return

        if path == "/api/doctor":
            self._send_json(run_system_health_doctor())
            return

        if path == "/api/settings":
            cfg = apply_runtime_settings(load_settings())
            info = discover_all()
            self._send_json(
                {
                    "ok": True,
                    "gpu": info["gpu"],
                    "system_settings": public_system_settings(cfg),
                    "defaults": public_system_settings(get_default_system_settings()),
                    "path_stats": inspect_system_paths(cfg),
                    "quantize_sources": info["quantize_sources"],
                    "lora_dirs": info["lora_dirs"],
                    "lora_dir_stats": info["lora_dir_stats"],
                    "default_lora_dirs": list(DEFAULT_LORA_DIRS),
                    "total_loras": len(info["loras"]),
                }
            )
            return
        if path == "/api/status":
            self._send_json(RENDER_MGR.snapshot())
            return
        if path == "/api/warm/status":
            self._send_json(WARM_MGR.snapshot())
            return
        if path == "/api/quantize/status":
            self._send_json(QUANT_MGR.snapshot())
            return
        if path == "/api/hardware":
            self._send_json(HW_MON.snapshot())
            return
        if path == "/api/update/status":
            self._send_json(UPDATE_MGR.snapshot())
            return
        if path == "/api/ui-update/status":
            self._send_json(UI_UPDATE_MGR.snapshot())
            return
        if path == "/api/yt-tutorials":
            force_q = urllib.parse.parse_qs(parsed.query).get("force", ["0"])[0] == "1"
            self._send_json(YT_TUTORIAL_MON.check(force=force_q))
            return
        if path == "/api/donation-info":
            channels: list[dict] = []
            qr_specs = [
                (
                    "truemoney",
                    ("truemoney_qr", "truemoney"),
                    "🟠 TrueMoney Wallet",
                    "🟠 TrueMoney Wallet",
                    "สแกนด้วยแอป TrueMoney หรือแอปธนาคารทุกธนาคาร (ตามอัธยาศัย)",
                    "Scan with TrueMoney or any Thai mobile banking app",
                ),
                (
                    "promptpay",
                    ("promptpay_qr", "promptpay"),
                    "🟦 PromptPay (พร้อมเพย์)",
                    "🟦 PromptPay QR",
                    "สแกนด้วยแอปธนาคารทุกธนาคาร (ตามอัธยาศัย)",
                    "Scan with any Thai mobile banking app",
                ),
            ]
            if DONATION_ASSETS_DIR.is_dir():
                for ch_id, stems, lbl_th, lbl_en, hint_th, hint_en in qr_specs:
                    matched_file: Path | None = None
                    for st_name in stems:
                        for ext in (".png", ".jpg", ".jpeg", ".webp"):
                            cand = DONATION_ASSETS_DIR / f"{st_name}{ext}"
                            if cand.is_file() and cand.stat().st_size > 128:
                                matched_file = cand
                                break
                        if matched_file:
                            break
                    if matched_file:
                        mt = int(matched_file.stat().st_mtime)
                        channels.append(
                            {
                                "id": ch_id,
                                "label_th": lbl_th,
                                "label_en": lbl_en,
                                "hint_th": hint_th,
                                "hint_en": hint_en,
                                "url": f"/donation/{urllib.parse.quote(matched_file.name)}?t={mt}",
                            }
                        )
            elif _EMBEDDED_UI is not None:
                emb_ver = getattr(_EMBEDDED_UI, "BUILD_STAMP", "1")
                for ch_id, stems, lbl_th, lbl_en, hint_th, hint_en in qr_specs:
                    matched_name = ""
                    for st_name in stems:
                        for ext in (".png", ".jpg", ".jpeg", ".webp"):
                            rel_k = f"donation/{st_name}{ext}"
                            if _EMBEDDED_UI.has_asset(rel_k):
                                matched_name = f"{st_name}{ext}"
                                break
                        if matched_name:
                            break
                    if matched_name:
                        channels.append(
                            {
                                "id": ch_id,
                                "label_th": lbl_th,
                                "label_en": lbl_en,
                                "hint_th": hint_th,
                                "hint_en": hint_en,
                                "url": f"/donation/{urllib.parse.quote(matched_name)}?t={emb_ver}",
                            }
                        )
            self._send_json(
                {
                    "ok": True,
                    "has_any_qr": bool(channels),
                    "channels": channels,
                }
            )
            return
        if path == "/api/license":
            ui_lic_path = STUDIO_DIR / "LICENSE"
            eng_lic_path = TELA_ROOT / "LICENSE"
            default_ui_lic = (
                "Tela Studio Pro — Proprietary Freeware License (All Rights Reserved)\n"
                "(Web UI, Compiled Studio Core, Presets, Translations, Skills & Portable Tools)\n\n"
                "Copyright (c) 2026 Khumsub Reel (@khumsubreel). All Rights Reserved.\n"
                "  - Official Facebook Page : https://www.facebook.com/KhumsubReel\n"
                "  - Official YouTube       : https://www.youtube.com/@khumsubreel\n"
                "  - Official GitHub Repo   : https://github.com/pong159/Tela-Studio-Pro-Portable\n\n"
                "Free to download and use in unmodified official releases. Copying, modifying,\n"
                "reverse engineering, decompiling, unpacking, rebranding, or redistributing the\n"
                "Studio Layer without prior written permission from Khumsub Reel is prohibited.\n\n"
                "Core Inference Engine (`../bin/tela.exe`) is Copyright (c) 2026 ScrapeGraphAI Inc.\n"
                "(d/b/a Sfumato AI) and governed independently by Business Source License 1.1\n"
                "located at `../LICENSE` (https://github.com/sfumato-ai/tela)."
            )
            if not ui_lic_path.is_file():
                try:
                    ui_lic_path.write_text(default_ui_lic + "\n", encoding="utf-8")
                except Exception:
                    pass
            ui_txt = (
                ui_lic_path.read_text(encoding="utf-8", errors="replace").strip()
                if ui_lic_path.is_file()
                else default_ui_lic
            )
            raw_eng_txt = (
                eng_lic_path.read_text(encoding="utf-8", errors="replace").strip()
                if eng_lic_path.is_file()
                else "Sfumato AI — Tela (Business Source License 1.1)"
            )
            eng_txt = _extract_pure_engine_license_text(raw_eng_txt)
            sep = "=" * 76
            combined = (
                f"{sep}\n"
                f"PART 1: TELA STUDIO PRO WEB UI & PORTABLE STUDIO LAYER\n"
                f"{sep}\n\n{ui_txt}\n\n\n"
                f"{sep}\n"
                f"PART 2: CORE INFERENCE ENGINE — SFUMATO AI TELA\n"
                f"{sep}\n\n{eng_txt}"
            )
            self._send_json(
                {
                    "ok": True,
                    "ui_license": ui_txt,
                    "engine_license": eng_txt,
                    "combined_license": combined,
                }
            )
            return
        if path == "/api/agent-prompt":
            if AGENT_PROMPT_FILE.is_file():
                st = AGENT_PROMPT_FILE.stat()
                txt = AGENT_PROMPT_FILE.read_text(encoding="utf-8", errors="replace").strip()
                self._send_json({"has_prompt": bool(txt), "mtime_ns": st.st_mtime_ns, "prompt": txt})
            else:
                self._send_json({"has_prompt": False, "mtime_ns": 0, "prompt": ""})
            return
        if path.startswith("/media/_uploads/"):
            rel_up = urllib.parse.unquote(path[len("/media/_uploads/") :]).lstrip("/\\")
            target_up = (UPLOAD_DIR / rel_up).resolve()
            if not str(target_up).startswith(str(UPLOAD_DIR.resolve())):
                self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                return
            self._serve_file(target_up)
            return
        if path.startswith("/media/"):
            rel = urllib.parse.unquote(path[len("/media/") :]).lstrip("/\\")
            target = (OUTPUT_DIR / rel).resolve()
            if not str(target).startswith(str(OUTPUT_DIR.resolve())):
                self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
                return
            self._serve_file(target)
            return

        def _serve_themed_html(rel_name: str):
            raw_bytes = _read_ui_asset_bytes(rel_name)
            if raw_bytes is None:
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            try:
                cur_cfg = load_settings()
                saved_theme = str(cur_cfg.get("ui_theme") or "").strip().lower()
                if saved_theme == "comfort":
                    saved_theme = "dark"
                saved_lang = normalize_ui_language(cur_cfg.get("ui_language"), "en")
                saved_fscale = normalize_font_scale(cur_cfg.get("ui_font_scale", 1.0))
                html_txt = raw_bytes.decode("utf-8", errors="replace")
                theme_attr = f' data-theme="{saved_theme}"' if saved_theme in VALID_UI_THEMES else ""
                style_attr = f' style="--ui-font-scale: {saved_fscale:g};"' if abs(saved_fscale - 1.0) > 1e-3 else ""
                html_txt = re.sub(
                    r"<html\b[^>]*>",
                    f'<html lang="{saved_lang}"{theme_attr}{style_attr}>',
                    html_txt,
                    count=1,
                )
                body = html_txt.encode("utf-8")
            except Exception:
                body = raw_bytes
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        if path in ("/", "/index.html", "/simple", "/simple.html"):
            _serve_themed_html("index.html")
            return
        rel_static = urllib.parse.unquote(path.lstrip("/\\")).replace("\\", "/")
        if rel_static and not rel_static.startswith("_internal/"):
            emb_bytes = _EMBEDDED_UI.get_asset(rel_static) if _EMBEDDED_UI is not None else None
            if emb_bytes is not None:
                ctype, _ = mimetypes.guess_type(rel_static)
                if not ctype:
                    ext_low = Path(rel_static).suffix.lower()
                    ctype = {
                        ".js": "application/javascript; charset=utf-8",
                        ".css": "text/css; charset=utf-8",
                        ".html": "text/html; charset=utf-8",
                        ".webp": "image/webp",
                        ".png": "image/png",
                        ".jpg": "image/jpeg",
                        ".jpeg": "image/jpeg",
                        ".svg": "image/svg+xml",
                    }.get(ext_low, "application/octet-stream")
                elif ctype.startswith("text/") or ctype == "application/javascript":
                    ctype = f"{ctype}; charset=utf-8"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(emb_bytes)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(emb_bytes)
                return
            target_static = (STATIC_DIR / rel_static).resolve()
            if str(target_static).startswith(str(STATIC_DIR.resolve())) and target_static.is_file():
                self._serve_file(target_static, cache_no_store=True)
                return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self):
        try:
            self._do_post_impl()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except Exception as exc:
            traceback.print_exc()
            self._send_json({"ok": False, "error": f"เกิดข้อผิดพลาดภายในเซิร์ฟเวอร์: {exc}"}, status=500)

    def _do_post_impl(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/upload":
            raw_name = urllib.parse.unquote(self.headers.get("X-Filename", "upload.bin"))
            display_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", Path(raw_name).name)
            ascii_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(raw_name).stem).strip("._-") or "ref"
            ascii_ext = re.sub(r"[^A-Za-z0-9.]+", "", Path(raw_name).suffix) or ".bin"
            ts = int(time.time() * 1000)
            dst = UPLOAD_DIR / f"{ts}_{ascii_stem[:48]}{ascii_ext}"
            length = int(self.headers.get("Content-Length", "0"))
            remaining = length
            with dst.open("wb") as f:
                while remaining > 0:
                    chunk = self.rfile.read(min(131072, remaining))
                    if not chunk:
                        break
                    f.write(chunk)
                    remaining -= len(chunk)
            self._send_json(
                {
                    "ok": True,
                    "name": display_name,
                    "path": str(dst),
                    "url": "/media/_uploads/" + urllib.parse.quote(dst.name),
                }
            )
            return

        if path == "/api/pro-unlock":
            payload = self._read_json()
            code = str(payload.get("code") or "").strip()
            if not verify_pro_unlock_code(code):
                time.sleep(0.35)
                self._send_json(
                    {
                        "ok": False,
                        "error": f"รหัสปลดล็อกไม่ถูกต้องหรือไม่ตรงกับรหัสเครื่อง {get_pro_machine_id()} กรุณาตรวจสอบอีกครั้งครับ",
                    },
                    status=400,
                )
                return
            cur = load_settings()
            cur["pro_unlock_token"] = _expected_local_pro_token()
            save_settings(cur)
            self._send_json({"ok": True, "pro_unlocked": True})
            return

        if path == "/api/render":
            payload = self._read_json()
            info = discover_all()
            fmt_map = {c["name"]: c["format"] for c in info.get("checkpoints", [])}
            res = RENDER_MGR.start_render(payload, fmt_map)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/stop":
            self._send_json(RENDER_MGR.stop())
            return

        if path == "/api/warm/toggle":
            payload = self._read_json()
            raw_mode = payload.get("mode") if isinstance(payload, dict) else None
            res = WARM_MGR.toggle(
                bool(payload.get("enabled")),
                str(payload.get("checkpoint") or "").strip(),
                mode=str(raw_mode) if raw_mode is not None else None,
            )
            self._send_json(res)
            return

        if path == "/api/warm/free":
            res = WARM_MGR.free_vram()
            self._send_json(res, status=200 if res.get("ok") else 500)
            return

        if path == "/api/quantize/start":
            payload = self._read_json()
            res = QUANT_MGR.start_quantize(payload)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/quantize/stop":
            self._send_json(QUANT_MGR.stop())
            return

        if path == "/api/extract-frame":
            payload = self._read_json()
            res = extract_first_frame_for_mask(str(payload.get("path") or ""))
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/presets":
            payload = self._read_json()
            name = (payload.get("name") or "").strip()
            data = payload.get("data")
            if not name or not isinstance(data, dict):
                self._send_json({"ok": False, "error": "กรุณาระบุชื่อ Preset"}, status=400)
                return
            unmark_deleted_preset(name)
            with PRESETS_LOCK:
                presets = load_presets()
                presets[name] = data
                save_presets(presets)
            self._send_json({"ok": True, "presets": presets})
            return

        if path == "/api/presets/rename":
            payload = self._read_json()
            old_name = (payload.get("old_name") or "").strip()
            new_name = (payload.get("new_name") or "").strip()
            if not old_name or not new_name:
                self._send_json({"ok": False, "error": "กรุณาระบุชื่อ Preset ใหม่"}, status=400)
                return
            renamed_from_entry = None
            matched_key = ""
            with PRESETS_LOCK:
                presets = load_presets()
                matched_key = next((k for k in presets if k == old_name or k.lower() == old_name.lower()), "")
                if not matched_key:
                    self._send_json({"ok": False, "error": f"ไม่พบ Preset '{old_name}'"}, status=404)
                    return
                conflict_key = next(
                    (k for k in presets if k.lower() == new_name.lower() and k != matched_key),
                    "",
                )
                if conflict_key:
                    self._send_json({"ok": False, "error": f"มี Preset ชื่อ '{conflict_key}' อยู่แล้วครับ"}, status=400)
                    return
                renamed_from_entry = dict(presets[matched_key]) if isinstance(presets[matched_key], dict) else {}
                clean_entry = dict(renamed_from_entry)
                if matched_key.lower() != new_name.lower():
                    clean_entry.pop("_upstream_file", None)
                    clean_entry.pop("_builtin", None)
                rebuilt: dict = {}
                for k, v in presets.items():
                    if k == matched_key:
                        rebuilt[new_name] = clean_entry
                    else:
                        rebuilt[k] = v
                save_presets(rebuilt)
                presets = rebuilt
            if matched_key.lower() != new_name.lower():
                record_deleted_preset(matched_key, renamed_from_entry)
            unmark_deleted_preset(new_name)
            presets = load_presets()
            self._send_json({"ok": True, "presets": presets, "new_name": new_name})
            return

        if path == "/api/presets/delete":
            payload = self._read_json()
            name = (payload.get("name") or "").strip()
            deleted_entry = None
            with PRESETS_LOCK:
                presets = load_presets()
                matched_key = next((k for k in presets if k == name or k.lower() == name.lower()), "")
                if matched_key:
                    deleted_entry = presets.pop(matched_key, None)
                    save_presets(presets)
            if matched_key or name:
                record_deleted_preset(matched_key or name, deleted_entry)
                presets = load_presets()
            self._send_json({"ok": True, "presets": presets})
            return

        if path == "/api/refmod":
            payload = self._read_json()
            res = build_refmod(payload)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/expand-concept-batch":
            payload = self._read_json()
            cfg = load_settings()
            ai_cfg = resolve_active_ai_config(cfg)
            res = h3_compiler.expand_concept_to_batch_prompts(
                payload,
                api_key=ai_cfg["api_key"],
                model=ai_cfg["model"],
                provider=ai_cfg["provider"],
                base_url=ai_cfg["base_url"],
            )
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/director/pitch":
            payload = self._read_json()
            cfg = load_settings()
            ai_cfg = resolve_active_ai_config(cfg)
            res = h3_compiler.director_pitch_treatments(
                payload,
                api_key=ai_cfg["api_key"],
                model=ai_cfg["model"],
                provider=ai_cfg["provider"],
                base_url=ai_cfg["base_url"],
            )
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/director/xray":
            payload = self._read_json()
            cfg = load_settings()
            ai_cfg = resolve_active_ai_config(cfg)
            res = h3_compiler.xray_translate_prompt(
                payload,
                api_key=ai_cfg["api_key"],
                model=ai_cfg["model"],
                provider=ai_cfg["provider"],
                base_url=ai_cfg["base_url"],
            )
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/director/publish-kit":
            payload = self._read_json()
            cfg = load_settings()
            ai_cfg = resolve_active_ai_config(cfg)
            res = h3_compiler.generate_publish_kit(
                payload,
                api_key=ai_cfg["api_key"],
                model=ai_cfg["model"],
                provider=ai_cfg["provider"],
                base_url=ai_cfg["base_url"],
            )
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/convert-prompt":
            payload = self._read_json()
            raw_p = (payload.get("prompt") or "").strip()
            if raw_p:
                THAI_DRAFT_FILE.write_text(raw_p, encoding="utf-8")
            cfg = load_settings()
            ai_cfg = resolve_active_ai_config(cfg)
            beat_segs = [s.strip() for s in re.split(r"\s*\|\|\s*", raw_p) if s.strip()] if "||" in raw_p else []
            if len(beat_segs) >= 2:
                try:
                    total_dur = max(6, int(round(float(payload.get("duration_s") or 30))))
                except Exception:
                    total_dur = 30
                per_beat_dur = max(4, min(15, round(total_dur / len(beat_segs))))
                compiled_beats: list[str] = []
                last_engine = "Offline H3 Builder"
                last_skill_dir = ""
                notes_seen: list[str] = []
                last_gem_ts = 0.0
                for b_seg in beat_segs:
                    if ai_cfg["provider"] == "gemini" and ai_cfg["api_key"] and last_gem_ts > 0:
                        gap_s = time.monotonic() - last_gem_ts
                        if gap_s < 3.1:
                            time.sleep(3.1 - gap_s)
                    sub_payload = dict(payload)
                    sub_payload["prompt"] = b_seg
                    sub_payload["duration_s"] = per_beat_dur
                    sub_res = h3_compiler.compile_thai_to_h3_with_gemini(
                        sub_payload,
                        api_key=ai_cfg["api_key"],
                        model=ai_cfg["model"],
                        provider=ai_cfg["provider"],
                        base_url=ai_cfg["base_url"],
                    )
                    if ai_cfg["provider"] == "gemini" and ai_cfg["api_key"]:
                        last_gem_ts = time.monotonic()
                    if not sub_res.get("ok"):
                        self._send_json(sub_res, status=400)
                        return
                    compiled_beats.append(str(sub_res.get("prompt") or b_seg).strip())
                    if sub_res.get("engine"):
                        last_engine = str(sub_res["engine"])
                    if sub_res.get("skill_dir"):
                        last_skill_dir = str(sub_res["skill_dir"])
                    dn = str(sub_res.get("director_note") or "").strip()
                    if dn and dn not in notes_seen:
                        notes_seen.append(dn)
                res = {
                    "ok": True,
                    "prompt": "\n || \n".join(compiled_beats),
                    "beat_count": len(compiled_beats),
                    "per_beat_s": per_beat_dur,
                    "director_note": " · ".join(notes_seen),
                    "skill_dir": last_skill_dir,
                    "engine": last_engine,
                }
            else:
                res = h3_compiler.compile_thai_to_h3_with_gemini(
                    payload,
                    api_key=ai_cfg["api_key"],
                    model=ai_cfg["model"],
                    provider=ai_cfg["provider"],
                    base_url=ai_cfg["base_url"],
                )
            if ai_cfg["provider"] == "gemini" and res.get("ok") and res.get("engine"):
                m_used = re.search(r"Gemini \(([^)]+)\)", str(res.get("engine")))
                if m_used and m_used.group(1) != cfg.get("gemini_model"):
                    cfg["gemini_model"] = m_used.group(1)
                    save_settings(cfg)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/split-longtake-prompt":
            payload = self._read_json()
            cfg = load_settings()
            ai_cfg = resolve_active_ai_config(cfg)
            res = h3_compiler.split_prompt_into_longtake_beats(
                payload,
                api_key=ai_cfg["api_key"],
                model=ai_cfg["model"],
                provider=ai_cfg["provider"],
                base_url=ai_cfg["base_url"],
            )
            if ai_cfg["provider"] == "gemini" and res.get("ok") and res.get("engine"):
                m_used = re.search(r"Gemini \(([^)]+)\)", str(res.get("engine")))
                if m_used and m_used.group(1) != cfg.get("gemini_model"):
                    cfg["gemini_model"] = m_used.group(1)
                    save_settings(cfg)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/gemini/test":
            payload = self._read_json()
            cfg = load_settings()
            req_prov = str(payload.get("provider") or cfg.get("ai_provider") or "gemini").strip().lower()
            if req_prov in {"nvidia", "openrouter", "ollama"}:
                raw_oa = h3_compiler.sanitize_api_key(str(payload.get("api_key") or ""))
                is_fresh_oa = bool(raw_oa and "•" not in raw_oa)
                cand_oa_key = raw_oa if is_fresh_oa else str(cfg.get("openai_api_key") or "").strip()
                preset_oa = h3_compiler.AI_PROVIDER_PRESETS[req_prov]
                cand_base = str(payload.get("base_url") or cfg.get("openai_base_url") or preset_oa["base_url"]).strip().rstrip("/")
                cand_oa_model = str(payload.get("model") or cfg.get("openai_model") or preset_oa["default_model"]).strip()
                res = h3_compiler.test_openai_compat_connection(req_prov, cand_base, cand_oa_key, cand_oa_model)
                if res.get("ok") and payload.get("auto_save", True):
                    cfg["ai_provider"] = req_prov
                    cfg["openai_base_url"] = res.get("base_url") or cand_base
                    cfg["openai_model"] = res.get("model") or cand_oa_model
                    if is_fresh_oa:
                        cfg["openai_api_key"] = raw_oa
                    save_settings(cfg)
                    res["saved"] = True
                    res["system_settings"] = public_system_settings(cfg)
                self._send_json(res, status=200 if res.get("ok") else 400)
                return

            raw_cand = h3_compiler.sanitize_api_key(str(payload.get("api_key") or ""))
            is_fresh_key = bool(raw_cand and "•" not in raw_cand)
            cand_key = raw_cand if is_fresh_key else resolve_effective_gemini_key(cfg)
            cand_model = str(payload.get("model") or cfg.get("gemini_model") or h3_compiler.DEFAULT_GEMINI_MODEL).strip()
            res = h3_compiler.test_gemini_api_key(cand_key, cand_model)
            effective_model = str(res.get("model") or cand_model).strip()
            if res.get("ok") and payload.get("auto_save", True):
                changed = False
                if cfg.get("ai_provider") != "gemini":
                    cfg["ai_provider"] = "gemini"
                    changed = True
                if is_fresh_key and cfg.get("gemini_api_key") != raw_cand:
                    cfg["gemini_api_key"] = raw_cand
                    changed = True
                if effective_model and cfg.get("gemini_model") != effective_model:
                    cfg["gemini_model"] = effective_model
                    changed = True
                if changed:
                    save_settings(cfg)
                res["saved"] = True
                res["system_settings"] = public_system_settings(cfg)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/gemini/models":
            payload = self._read_json()
            cfg = load_settings()
            req_prov = str(payload.get("provider") or cfg.get("ai_provider") or "gemini").strip().lower()
            if req_prov in {"nvidia", "openrouter", "ollama"}:
                raw_oa = h3_compiler.sanitize_api_key(str(payload.get("api_key") or ""))
                is_fresh_oa = bool(raw_oa and "•" not in raw_oa)
                cand_oa_key = raw_oa if is_fresh_oa else str(cfg.get("openai_api_key") or "").strip()
                preset_oa = h3_compiler.AI_PROVIDER_PRESETS[req_prov]
                cand_base = str(payload.get("base_url") or cfg.get("openai_base_url") or preset_oa["base_url"]).strip().rstrip("/")
                res = h3_compiler.list_openai_compat_models(req_prov, cand_base, cand_oa_key)
                self._send_json(res, status=200 if res.get("ok") else 400)
                return

            raw_cand = h3_compiler.sanitize_api_key(str(payload.get("api_key") or ""))
            is_fresh_key = bool(raw_cand and "•" not in raw_cand)
            cand_key = raw_cand if is_fresh_key else resolve_effective_gemini_key(cfg)
            res = h3_compiler.list_available_gemini_models(cand_key)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/upscale-standalone":
            payload = self._read_json()
            res = RENDER_MGR.start_standalone_upscale(payload)
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/master-template":
            payload = self._read_json()
            tpl = h3_compiler.build_master_template(
                tab=(payload.get("tab") or "ref2va").strip(),
                num_pics=int(payload.get("num_pics") or 0),
                num_vids=int(payload.get("num_vids") or 0),
                num_auds=int(payload.get("num_auds") or 0),
                has_first=bool(payload.get("has_first")),
                has_last=bool(payload.get("has_last")),
            )
            self._send_json({"ok": True, "prompt": tpl})
            return

        if path == "/api/downloads/start":
            payload = self._read_json()
            cfg = load_settings()
            changed_cfg = False
            if "comfy_setup_mode" in payload:
                cm_m = str(payload.get("comfy_setup_mode") or "").strip().lower()
                if cm_m in {"comfy", "standalone"} and cfg.get("comfy_setup_mode") != cm_m:
                    cfg["comfy_setup_mode"] = cm_m
                    changed_cfg = True
            if "comfy_models_dir" in payload:
                raw_cm = str(payload.get("comfy_models_dir") or "").strip().strip('"')
                if raw_cm:
                    norm_cm = str(_normalize_comfy_models_dir(raw_cm))
                    if cfg.get("comfy_models_dir") != norm_cm:
                        cfg["comfy_models_dir"] = norm_cm
                        changed_cfg = True
            if "hide_welcome_splash" in payload:
                hw_val = bool(payload.get("hide_welcome_splash"))
                if bool(cfg.get("hide_welcome_splash")) != hw_val:
                    cfg["hide_welcome_splash"] = hw_val
                    changed_cfg = True
            req_prof = str(payload.get("profile") or cfg.get("download_profile") or "").strip().lower()
            if req_prof in {"int4_plato", "int4", "nvfp4", "int8"} and cfg.get("download_profile") != req_prof:
                cfg["download_profile"] = req_prof
                changed_cfg = True
            raw_hft = str(payload.get("hf_token") or "").strip()
            if raw_hft and "•" not in raw_hft and cfg.get("hf_token") != raw_hft:
                cfg["hf_token"] = raw_hft
                changed_cfg = True
            if changed_cfg:
                save_settings(cfg)
                apply_runtime_settings(cfg)

            use_comfy = str(cfg.get("comfy_setup_mode") or "").lower() != "standalone"
            if "use_comfy" in payload:
                use_comfy = bool(payload.get("use_comfy"))
            hw_st = HW_MON.snapshot()
            gpu_cc_st = 120 if any(k in str(hw_st.get("gpu_name") or "") for k in ("5060", "5070", "5080", "5090", "PRO 6000")) else 0
            item_ids = [str(x).strip() for x in (payload.get("item_ids") or []) if str(x).strip()]
            res = MODEL_DL_MGR.start_download(
                item_ids=item_ids,
                tela_models_dir=TELA_MODELS,
                comfy_models_dir=COMFY_MODELS,
                use_comfy=use_comfy,
                profile=req_prof,
                gpu_cc=gpu_cc_st,
                hf_token=resolve_effective_hf_token(cfg),
                force_redownload=bool(payload.get("force", False)),
            )
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/downloads/stop":
            self._send_json(MODEL_DL_MGR.stop())
            return

        if path == "/api/ui-prefs":
            payload = self._read_json()
            with SETTINGS_LOCK:
                cur = load_settings()
                changed = False
                if "ui_language" in payload:
                    nl = normalize_ui_language(payload.get("ui_language"), "en")
                    if cur.get("ui_language") != nl:
                        cur["ui_language"] = nl
                        changed = True
                if "ui_layout_mode" in payload:
                    nlm = "pro" if str(payload.get("ui_layout_mode") or "").strip().lower() == "pro" else "simple"
                    if cur.get("ui_layout_mode") != nlm:
                        cur["ui_layout_mode"] = nlm
                        changed = True
                if "ui_theme" in payload:
                    nt_raw = str(payload.get("ui_theme") or "").strip().lower()
                    if nt_raw == "comfort":
                        nt_raw = "dark"
                    nt = nt_raw if nt_raw in {"dark", "light"} else ""
                    if cur.get("ui_theme") != nt:
                        cur["ui_theme"] = nt
                        changed = True
                if "ui_font_scale" in payload:
                    nfs = normalize_font_scale(payload.get("ui_font_scale"))
                    if cur.get("ui_font_scale") != nfs:
                        cur["ui_font_scale"] = nfs
                        changed = True
                if "show_hover_tips" in payload:
                    nsht = bool(payload.get("show_hover_tips"))
                    if bool(cur.get("show_hover_tips", True)) != nsht:
                        cur["show_hover_tips"] = nsht
                        changed = True
                if "comfy_setup_mode" in payload:
                    ncm = str(payload.get("comfy_setup_mode") or "").strip().lower()
                    if ncm in {"comfy", "standalone", ""} and cur.get("comfy_setup_mode") != ncm:
                        cur["comfy_setup_mode"] = ncm
                        changed = True
                if "comfy_models_dir" in payload:
                    raw_cm = str(payload.get("comfy_models_dir") or "").strip().strip('"')
                    if raw_cm:
                        old_cm_loras = str(Path(cur["comfy_models_dir"]) / "loras")
                        norm_cm = str(_normalize_comfy_models_dir(raw_cm))
                        if cur.get("comfy_models_dir") != norm_cm:
                            cur["comfy_models_dir"] = norm_cm
                            new_cm_loras = str(Path(norm_cm) / "loras")
                            updated_l_dirs: list[str] = []
                            replaced_l = False
                            for ld in (cur.get("lora_dirs") or []):
                                if ld.lower() == old_cm_loras.lower():
                                    if all(x.lower() != new_cm_loras.lower() for x in updated_l_dirs):
                                        updated_l_dirs.append(new_cm_loras)
                                    replaced_l = True
                                else:
                                    if all(x.lower() != ld.lower() for x in updated_l_dirs):
                                        updated_l_dirs.append(ld)
                            if not replaced_l and all(x.lower() != new_cm_loras.lower() for x in updated_l_dirs):
                                updated_l_dirs.insert(0, new_cm_loras)
                            cur["lora_dirs"] = updated_l_dirs
                            changed = True
                if "hide_welcome_splash" in payload:
                    nhw = bool(payload.get("hide_welcome_splash"))
                    if bool(cur.get("hide_welcome_splash")) != nhw:
                        cur["hide_welcome_splash"] = nhw
                        changed = True
                if "download_profile" in payload:
                    ndp = str(payload.get("download_profile") or "").strip().lower()
                    if ndp in {"int4_plato", "int4", "nvfp4", "int8", ""} and cur.get("download_profile") != ndp:
                        cur["download_profile"] = ndp
                        changed = True
                if "selected_optional_downloads" in payload:
                    nopt = _normalize_optional_dl_ids(payload.get("selected_optional_downloads"))
                    if cur.get("selected_optional_downloads") != nopt:
                        cur["selected_optional_downloads"] = nopt
                        changed = True
                if "vram_limit" in payload:
                    nvl = normalize_vram_budget_spec(payload.get("vram_limit"))
                    if cur.get("vram_limit") != nvl:
                        cur["vram_limit"] = nvl
                        changed = True
                if "workspace_prefs" in payload and isinstance(payload.get("workspace_prefs"), dict):
                    merged_ws = {
                        **_sanitize_workspace_prefs(cur.get("workspace_prefs")),
                        **_sanitize_workspace_prefs(payload.get("workspace_prefs")),
                    }
                    if cur.get("workspace_prefs") != merged_ws:
                        cur["workspace_prefs"] = merged_ws
                        changed = True
                if changed:
                    save_settings(cur)
                    apply_runtime_settings(cur)
            self._send_json(
                {
                    "ok": True,
                    "ui_language": normalize_ui_language(cur.get("ui_language"), "en"),
                    "ui_layout_mode": "pro" if str(cur.get("ui_layout_mode") or "").strip().lower() == "pro" else "simple",
                    "ui_theme": cur.get("ui_theme", ""),
                    "ui_font_scale": normalize_font_scale(cur.get("ui_font_scale", 1.0)),
                    "show_hover_tips": bool(cur.get("show_hover_tips", True)),
                    "comfy_setup_mode": cur.get("comfy_setup_mode", ""),
                    "hide_welcome_splash": bool(cur.get("hide_welcome_splash", False)),
                    "download_profile": cur.get("download_profile", ""),
                    "selected_optional_downloads": cur.get("selected_optional_downloads", []),
                }
            )
            return

        if path == "/api/doctor":
            self._send_json(run_system_health_doctor())
            return

        if path == "/api/settings":
            payload = self._read_json()
            cur = load_settings()
            old_comfy_loras = str(Path(cur["comfy_models_dir"]) / "loras")

            if "comfy_models_dir" in payload:
                raw_cm = str(payload.get("comfy_models_dir") or "").strip().strip('"')
                if not raw_cm:
                    self._send_json({"ok": False, "error": "กรุณาระบุโฟลเดอร์ models ของ ComfyUI"}, status=400)
                    return
                cur["comfy_models_dir"] = str(_normalize_comfy_models_dir(raw_cm))

            if "tela_models_dir" in payload:
                raw_tm = str(payload.get("tela_models_dir") or "").strip().strip('"')
                if not raw_tm:
                    self._send_json({"ok": False, "error": "กรุณาระบุโฟลเดอร์ models ของ Tela"}, status=400)
                    return
                cur["tela_models_dir"] = str(Path(raw_tm))

            if "output_dir" in payload:
                raw_od = str(payload.get("output_dir") or "").strip().strip('"')
                if not raw_od:
                    self._send_json({"ok": False, "error": "กรุณาระบุโฟลเดอร์เก็บผลลัพธ์ (Outputs)"}, status=400)
                    return
                cur["output_dir"] = str(Path(raw_od))

            if "skills_dir" in payload:
                raw_sd = str(payload.get("skills_dir") or "").strip().strip('"')
                if not raw_sd:
                    self._send_json({"ok": False, "error": "กรุณาระบุโฟลเดอร์สกิล (Skills)"}, status=400)
                    return
                cur["skills_dir"] = str(Path(raw_sd))

            if "comfy_api_url" in payload:
                raw_url = str(payload.get("comfy_api_url") or "").strip()
                cur["comfy_api_url"] = raw_url or DEFAULT_COMFY_API_URL

            if "auto_free_comfy_vram" in payload:
                cur["auto_free_comfy_vram"] = bool(payload.get("auto_free_comfy_vram"))

            if "warm_engine_mode" in payload or "warm_engine_default" in payload:
                next_wm = normalize_warm_engine_mode(
                    payload.get("warm_engine_mode"),
                    payload.get("warm_engine_default", cur.get("warm_engine_default", False)),
                )
                cur["warm_engine_mode"] = next_wm
                cur["warm_engine_default"] = next_wm == "on"
                with WARM_MGR.lock:
                    WARM_MGR.mode = next_wm
                    WARM_MGR.enabled = next_wm == "on"
                if next_wm != "on" and not RENDER_MGR.running:
                    WARM_MGR.stop()

            prev_vram_eff = resolve_effective_vram_budget("auto", cur)
            if "vram_limit" in payload:
                cur["vram_limit"] = normalize_vram_budget_spec(payload.get("vram_limit"))
            next_vram_eff = resolve_effective_vram_budget("auto", cur)

            if "aspect_buttons" in payload:
                cur["aspect_buttons"] = normalize_aspect_buttons_list(payload.get("aspect_buttons"))

            if "gemini_model" in payload:
                gm = str(payload.get("gemini_model") or "").strip()
                cur["gemini_model"] = gm or h3_compiler.DEFAULT_GEMINI_MODEL

            if "ui_language" in payload:
                cur["ui_language"] = normalize_ui_language(payload.get("ui_language"), "en")

            if "ui_layout_mode" in payload:
                cur["ui_layout_mode"] = "pro" if str(payload.get("ui_layout_mode") or "").strip().lower() == "pro" else "simple"

            if "ui_theme" in payload:
                raw_ut = str(payload.get("ui_theme") or "").strip().lower()
                if raw_ut == "comfort":
                    raw_ut = "dark"
                cur["ui_theme"] = raw_ut if raw_ut in {"dark", "light"} else ""

            if "ui_font_scale" in payload:
                cur["ui_font_scale"] = normalize_font_scale(payload.get("ui_font_scale"))

            if "comfy_setup_mode" in payload:
                raw_cm_m = str(payload.get("comfy_setup_mode") or "").strip().lower()
                if raw_cm_m in {"comfy", "standalone", ""}:
                    cur["comfy_setup_mode"] = raw_cm_m

            if "hide_welcome_splash" in payload:
                cur["hide_welcome_splash"] = bool(payload.get("hide_welcome_splash"))
            if "show_hover_tips" in payload:
                cur["show_hover_tips"] = bool(payload.get("show_hover_tips"))

            if "download_profile" in payload:
                raw_dlp = str(payload.get("download_profile") or "").strip().lower()
                if raw_dlp in {"int4_plato", "int4", "nvfp4", "int8", ""}:
                    cur["download_profile"] = raw_dlp

            explicit_clear_hf = bool(payload.get("clear_hf_token"))
            if explicit_clear_hf:
                cur["hf_token"] = ""
            elif "hf_token" in payload:
                raw_hf = str(payload.get("hf_token") or "").strip()
                if raw_hf and "•" not in raw_hf:
                    cur["hf_token"] = raw_hf

            explicit_clear = bool(payload.get("clear_gemini_api_key"))
            if explicit_clear:
                cur["gemini_api_key"] = ""
            elif "gemini_api_key" in payload:
                raw_gk = h3_compiler.sanitize_api_key(str(payload.get("gemini_api_key") or ""))
                if raw_gk and "•" not in raw_gk:
                    cur["gemini_api_key"] = raw_gk

            if "ai_provider" in payload:
                raw_prov = str(payload.get("ai_provider") or "gemini").strip().lower()
                if raw_prov in h3_compiler.AI_PROVIDER_PRESETS:
                    cur["ai_provider"] = raw_prov
            if "openai_base_url" in payload:
                cur["openai_base_url"] = str(payload.get("openai_base_url") or "").strip().rstrip("/")
            if "openai_model" in payload:
                cur["openai_model"] = str(payload.get("openai_model") or "").strip()
            if bool(payload.get("clear_openai_api_key")):
                cur["openai_api_key"] = ""
            elif "openai_api_key" in payload:
                raw_oak = h3_compiler.sanitize_api_key(str(payload.get("openai_api_key") or ""))
                if raw_oak and "•" not in raw_oak:
                    cur["openai_api_key"] = raw_oak

            new_comfy_loras = str(Path(cur["comfy_models_dir"]) / "loras")

            if "lora_dirs" in payload:
                raw_dirs = payload.get("lora_dirs") or []
                if isinstance(raw_dirs, str):
                    raw_dirs = [line.strip() for line in raw_dirs.splitlines()]
                cleaned = []
                seen_d = set()
                for d in raw_dirs:
                    s = str(d or "").strip().strip('"')
                    if not s:
                        continue
                    norm = str(Path(s))
                    if norm.lower() not in seen_d:
                        seen_d.add(norm.lower())
                        cleaned.append(norm)
                cur["lora_dirs"] = cleaned or [new_comfy_loras]
            elif old_comfy_loras.lower() != new_comfy_loras.lower():
                updated_dirs = []
                seen_d = set()
                replaced = False
                for d in cur.get("lora_dirs") or []:
                    cand = new_comfy_loras if d.lower() == old_comfy_loras.lower() else d
                    if cand.lower() == new_comfy_loras.lower():
                        replaced = True
                    if cand.lower() not in seen_d:
                        seen_d.add(cand.lower())
                        updated_dirs.append(cand)
                if not replaced:
                    updated_dirs.insert(0, new_comfy_loras)
                cur["lora_dirs"] = updated_dirs

            save_settings(cur, explicit_clear_key=explicit_clear, explicit_clear_hf=explicit_clear_hf)
            apply_runtime_settings(cur)
            if prev_vram_eff != next_vram_eff and not RENDER_MGR.running:
                with WARM_MGR.lock:
                    warm_alive = WARM_MGR._is_alive_unlocked()
                    warm_old_budget = WARM_MGR.vram_budget
                if warm_alive and warm_old_budget != next_vram_eff:
                    WARM_MGR.stop()
            info = discover_all()
            self._send_json(
                {
                    "ok": True,
                    "system_settings": public_system_settings(cur),
                    "defaults": public_system_settings(get_default_system_settings()),
                    "path_stats": inspect_system_paths(cur),
                    "quantize_sources": info["quantize_sources"],
                    "lora_dirs": info["lora_dirs"],
                    "lora_dir_stats": info["lora_dir_stats"],
                    "default_lora_dirs": list(DEFAULT_LORA_DIRS),
                    "loras": info["loras"],
                    "dwd_adapters": info["dwd_adapters"],
                    "checkpoints": info["checkpoints"],
                    "upscalers": info["upscalers"],
                    "refmods": info["refmods"],
                    "skills": info["skills"],
                    "output_dir": info["output_dir"],
                }
            )
            return

        if path == "/api/pick-folder":
            payload = self._read_json()
            init_dir = (payload.get("initial_dir") or str(COMFY_MODELS)).strip()
            desc_txt = re.sub(r"[\r\n']+", " ", (payload.get("description") or "เลือกโฟลเดอร์ (Select Folder)")).strip()
            if IS_WINDOWS:
                ps_cmd = (
                    "Add-Type -AssemblyName System.Windows.Forms; "
                    "$f = New-Object System.Windows.Forms.FolderBrowserDialog; "
                    f"$f.Description = '{desc_txt}'; "
                    f"if (Test-Path -LiteralPath '{init_dir.replace(chr(39), chr(39)*2)}') {{ $f.SelectedPath = '{init_dir.replace(chr(39), chr(39)*2)}' }}; "
                    "$top = New-Object System.Windows.Forms.Form; $top.TopMost = $true; "
                    "if ($f.ShowDialog($top) -eq [System.Windows.Forms.DialogResult]::OK) { [Console]::Out.Write($f.SelectedPath) }"
                )
                try:
                    proc = subprocess.run(
                        ["powershell.exe", "-NoProfile", "-Sta", "-Command", ps_cmd],
                        capture_output=True,
                        text=True,
                        timeout=120.0,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    picked = (proc.stdout or "").strip()
                    self._send_json({"ok": True, "picked": picked})
                except Exception as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=500)
                return
            # Linux Desktop (X11/Wayland) vs Headless Cloud (RunPod/Vast.ai/SSH)
            has_gui = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
            if has_gui:
                try:
                    if shutil.which("zenity"):
                        proc = subprocess.run(
                            ["zenity", "--file-selection", "--directory", f"--title={desc_txt}", f"--filename={init_dir}/"],
                            capture_output=True,
                            text=True,
                            timeout=120.0,
                        )
                        picked = (proc.stdout or "").strip() if proc.returncode == 0 else ""
                        self._send_json({"ok": True, "picked": picked})
                        return
                    if shutil.which("kdialog"):
                        proc = subprocess.run(
                            ["kdialog", "--getexistingdirectory", init_dir, "--title", desc_txt],
                            capture_output=True,
                            text=True,
                            timeout=120.0,
                        )
                        picked = (proc.stdout or "").strip() if proc.returncode == 0 else ""
                        self._send_json({"ok": True, "picked": picked})
                        return
                except Exception as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=500)
                    return
            self._send_json(
                {
                    "ok": False,
                    "error": "บน Linux Server / Cloud แบบไร้หน้าจอ (หรือไม่ได้ลง zenity) กรุณาพิมพ์พาธโฟลเดอร์ลงในช่องโดยตรง เช่น /workspace/ComfyUI/models",
                },
                status=400,
            )
            return

        if path == "/api/pick-meta-file":
            payload = self._read_json()
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            init_dir = (payload.get("initial_dir") or str(OUTPUT_DIR)).strip()
            if not Path(init_dir).is_dir():
                init_dir = str(OUTPUT_DIR)
            title_txt = re.sub(r"[\r\n']+", " ", (payload.get("title") or "เลือกภาพหรือวิดีโอเพื่อดึงค่าการตั้งค่า")).strip()
            if IS_WINDOWS:
                safe_init = init_dir.replace("'", "''")
                safe_title = title_txt.replace("'", "''")
                ps_script = (
                    "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8\n"
                    "Add-Type -AssemblyName System.Windows.Forms\n"
                    "[System.Windows.Forms.Application]::EnableVisualStyles()\n"
                    "$owner = New-Object System.Windows.Forms.Form\n"
                    "$owner.Text = 'Tela Studio Pro'\n"
                    "$owner.Size = New-Object System.Drawing.Size(1, 1)\n"
                    "$owner.StartPosition = [System.Windows.Forms.FormStartPosition]::CenterScreen\n"
                    "$owner.FormBorderStyle = [System.Windows.Forms.FormBorderStyle]::FixedToolWindow\n"
                    "$owner.ShowInTaskbar = $true\n"
                    "$owner.Opacity = 0.01\n"
                    "$owner.TopMost = $true\n"
                    "$owner.Show()\n"
                    "$owner.Activate()\n"
                    "$owner.BringToFront()\n"
                    "$d = New-Object System.Windows.Forms.OpenFileDialog\n"
                    f"$d.Title = '{safe_title}'\n"
                    "$d.Filter = 'Video & Image (*.mp4;*.png;*.mov;*.mkv;*.webm)|*.mp4;*.png;*.mov;*.mkv;*.webm|All Files (*.*)|*.*'\n"
                    f"$d.InitialDirectory = '{safe_init}'\n"
                    "$d.RestoreDirectory = $true\n"
                    "$d.Multiselect = $false\n"
                    "try {\n"
                    "  if ($d.ShowDialog($owner) -eq [System.Windows.Forms.DialogResult]::OK) {\n"
                    "    [Console]::Out.Write($d.FileName)\n"
                    "  }\n"
                    "} finally {\n"
                    "  $d.Dispose()\n"
                    "  $owner.Close()\n"
                    "  $owner.Dispose()\n"
                    "}\n"
                )
                enc_cmd = base64.b64encode(ps_script.encode("utf-16le")).decode("ascii")
                try:
                    proc = subprocess.run(
                        ["powershell.exe", "-NoProfile", "-Sta", "-EncodedCommand", enc_cmd],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=120.0,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    picked = (proc.stdout or "").strip()
                    self._send_json({"ok": True, "picked": picked})
                except Exception as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=500)
                return
            has_gui = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
            if has_gui and shutil.which("zenity"):
                try:
                    proc = subprocess.run(
                        [
                            "zenity",
                            "--file-selection",
                            f"--title={title_txt}",
                            f"--filename={init_dir}/",
                        ],
                        capture_output=True,
                        text=True,
                        timeout=120.0,
                    )
                    picked = (proc.stdout or "").strip() if proc.returncode == 0 else ""
                    self._send_json({"ok": True, "picked": picked})
                except Exception as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=500)
                return
            self._send_json({"ok": False, "fallback": True})
            return

        if path == "/api/extract-metadata-path":
            payload = self._read_json()
            target_str = (payload.get("path") or "").strip()
            if not target_str:
                self._send_json({"ok": False, "error": "ไม่ได้ระบุพาธไฟล์"}, status=400)
                return
            res = metadata_bridge.extract_metadata_from_file(Path(target_str), OUTPUT_DIR, UPLOAD_DIR)
            self._send_json(res, status=200 if res.get("ok") else 404)
            return

        if path == "/api/extract-metadata-upload":
            raw_name = urllib.parse.unquote(self.headers.get("X-Filename", "dropped.mp4"))
            ext = Path(raw_name).suffix.lower() or ".mp4"
            length = int(self.headers.get("Content-Length", "0"))
            fd_tmp, tmp_path_str = tempfile.mkstemp(prefix="_dropmeta_", suffix=ext, dir=str(UPLOAD_DIR))
            os.close(fd_tmp)
            tmp_path = Path(tmp_path_str)
            try:
                remaining = length
                with tmp_path.open("wb") as f:
                    while remaining > 0:
                        chunk = self.rfile.read(min(262144, remaining))
                        if not chunk:
                            break
                        f.write(chunk)
                        remaining -= len(chunk)
                res = metadata_bridge.extract_metadata_from_file(
                    tmp_path, OUTPUT_DIR, UPLOAD_DIR, original_filename=Path(raw_name).name
                )
                if res.get("ok"):
                    res["filename"] = Path(raw_name).name
                else:
                    res["error"] = f"ไม่พบ Metadata การตั้งค่าในไฟล์ '{Path(raw_name).name}' (คลิปที่เรนเดอร์ก่อนเปิดระบบฝัง Metadata จะยังไม่มีข้อมูลฝังในไฟล์ครับ)"
                self._send_json(res, status=200 if res.get("ok") else 404)
            finally:
                tmp_path.unlink(missing_ok=True)
            return

        if path == "/api/update/check":
            res = UPDATE_MGR.check_latest()
            self._send_json(res, status=200 if res.get("ok") else 502)
            return

        if path == "/api/update/apply":
            res = UPDATE_MGR.start_update()
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/ui-update/check":
            res = UI_UPDATE_MGR.check_latest()
            self._send_json(res, status=200 if res.get("ok") else 502)
            return

        if path == "/api/ui-update/apply":
            res = UI_UPDATE_MGR.start_update()
            self._send_json(res, status=200 if res.get("ok") else 400)
            return

        if path == "/api/yt-tutorials/seen":
            extra_ids = payload.get("video_ids") if isinstance(payload, dict) else None
            self._send_json(YT_TUTORIAL_MON.mark_seen(extra_ids))
            return

        if path == "/api/server/shutdown":
            try:
                RENDER_MGR.stop()
            except Exception:
                pass
            try:
                QUANT_MGR.stop()
            except Exception:
                pass
            try:
                MODEL_DL_MGR.stop()
            except Exception:
                pass
            try:
                WARM_MGR.stop()
            except Exception:
                pass
            self._send_json({"ok": True, "message": "ปิดเซิร์ฟเวอร์เบื้องหลังและคืนพื้นที่ VRAM เรียบร้อยแล้ว"})

            def _do_shutdown():
                time.sleep(0.35)
                if HTTP_SERVER is not None:
                    try:
                        HTTP_SERVER.shutdown()
                    except Exception:
                        pass

            threading.Thread(target=_do_shutdown, daemon=True).start()
            return

        if path == "/api/open-folder":
            payload = self._read_json()
            target = (payload.get("path") or "").strip()
            try:
                OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
                open_dir = OUTPUT_DIR.resolve()
                if target and Path(target).exists():
                    p_t = Path(target).resolve()
                    open_dir = p_t if p_t.is_dir() else p_t.parent
                if IS_WINDOWS:
                    _open_folder_foreground_windows(open_dir)
                    self._send_json({"ok": True, "folder": str(open_dir)})
                    return
                # Linux Desktop vs Headless Cloud
                has_gui = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
                if has_gui and shutil.which("xdg-open"):
                    subprocess.Popen(["xdg-open", str(open_dir)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self._send_json({"ok": True, "folder": str(open_dir)})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=500)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Unknown endpoint")


def _open_folder_foreground_windows(open_dir: Path) -> None:
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.IsIconic.restype = wintypes.BOOL
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetClassNameW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.GetForegroundWindow.argtypes = []
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user32.AttachThreadInput.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.BringWindowToTop.argtypes = [wintypes.HWND]
    user32.BringWindowToTop.restype = wintypes.BOOL
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    kernel32.GetCurrentThreadId.argtypes = []
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD

    def _scan_explorer_windows() -> list[tuple[int, str]]:
        found: list[tuple[int, str]] = []
        cls_buf = ctypes.create_unicode_buffer(64)
        txt_buf = ctypes.create_unicode_buffer(512)

        def _cb(hwnd, _lparam):
            if hwnd and user32.IsWindowVisible(hwnd):
                user32.GetClassNameW(hwnd, cls_buf, 64)
                if cls_buf.value in ("CabinetWClass", "ExploreWClass"):
                    user32.GetWindowTextW(hwnd, txt_buf, 512)
                    found.append((int(hwnd), txt_buf.value or ""))
            return True

        cb_fn = WNDENUMPROC(_cb)
        user32.EnumWindows(cb_fn, 0)
        return found

    def _bring_hwnd_to_front(hwnd: int) -> None:
        SW_RESTORE = 9
        HWND_TOPMOST = wintypes.HWND(-1)
        HWND_NOTOPMOST = wintypes.HWND(-2)
        SWP_FLAGS = 0x0001 | 0x0002 | 0x0040  # SWP_NOSIZE | SWP_NOMOVE | SWP_SHOWWINDOW

        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, SW_RESTORE)

        fg_hwnd = user32.GetForegroundWindow()
        fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None) if fg_hwnd else 0
        cur_tid = kernel32.GetCurrentThreadId()
        attached = False
        if fg_tid and fg_tid != cur_tid:
            attached = bool(user32.AttachThreadInput(cur_tid, fg_tid, True))
        try:
            user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_FLAGS)
            user32.SetWindowPos(hwnd, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_FLAGS)
            user32.BringWindowToTop(hwnd)
            user32.SetForegroundWindow(hwnd)
        finally:
            if attached:
                user32.AttachThreadInput(cur_tid, fg_tid, False)

    before_hwnds = {h for h, _ in _scan_explorer_windows()}
    try:
        user32.AllowSetForegroundWindow(-1)
    except Exception:
        pass
    os.startfile(str(open_dir))

    folder_name_low = open_dir.name.lower()
    full_path_low = str(open_dir).lower()

    def _wait_and_raise() -> None:
        deadline = time.monotonic() + 1.6
        time.sleep(0.08)
        while time.monotonic() < deadline:
            wins = _scan_explorer_windows()
            target_hwnd = 0
            for h, title in wins:
                if h not in before_hwnds:
                    target_hwnd = h
                    break
            if not target_hwnd:
                for h, title in wins:
                    t_low = title.strip().lower()
                    if (
                        t_low == folder_name_low
                        or t_low.startswith(folder_name_low + " ")
                        or t_low.startswith(folder_name_low + " -")
                        or full_path_low in t_low
                    ):
                        target_hwnd = h
                        break
            if target_hwnd:
                try:
                    _bring_hwnd_to_front(target_hwnd)
                except Exception:
                    pass
                return
            time.sleep(0.06)

    threading.Thread(target=_wait_and_raise, daemon=True).start()


def main():
    global HTTP_SERVER
    if "--self-test" in sys.argv:
        report = {
            "ok": True,
            "version": get_current_ui_version(),
            "frozen": IS_FROZEN_BUILD,
            "embedded_ui": _EMBEDDED_UI is not None,
            "integrity_ok": bool(_EMBEDDED_UI.verify_integrity()) if _EMBEDDED_UI is not None else True,
            "embedded_asset_count": len(_EMBEDDED_UI.list_assets()) if _EMBEDDED_UI is not None else 0,
            "has_index_html": _has_ui_asset("index.html"),
            "has_promptpay_qr": _has_ui_asset("donation/promptpay_qr.png"),
            "tela_root": str(TELA_ROOT),
            "studio_dir": str(STUDIO_DIR),
        }
        print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
        return
    try:
        sync_presets_catalog()
    except Exception:
        pass
    try:
        ensure_qwen2_thai_safe_merges()
    except Exception:
        pass
    is_cloud_container = bool(os.environ.get("RUNPOD_POD_ID") or os.environ.get("VAST_CONTAINERLABEL"))
    default_host = "0.0.0.0" if (not IS_WINDOWS and is_cloud_container) else "127.0.0.1"
    port = int(os.environ.get("TELA_STUDIO_PORT", "7865"))
    host = os.environ.get("TELA_STUDIO_HOST", default_host)
    if is_cloud_container and "TELA_NO_BROWSER" not in os.environ:
        os.environ["TELA_NO_BROWSER"] = "1"
    mimetypes.add_type("video/mp4", ".mp4")
    mimetypes.add_type("image/webp", ".webp")
    server = ThreadingHTTPServer((host, port), StudioHandler)
    HTTP_SERVER = server
    url = f"http://{host}:{port}"
    print("============================================================")
    print(f"  Tela Studio Pro v{get_current_ui_version()} Ready!")
    print(f"  URL    : {url}")
    print(f"  Engine : {TELA_EXE}")
    print(f"  Models : {TELA_MODELS} (+ {COMFY_MODELS})")
    print(f"  Output : {OUTPUT_DIR}")
    print("============================================================", flush=True)
    if os.environ.get("TELA_NO_BROWSER") != "1":
        import webbrowser

        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        MODEL_DL_MGR.stop()
        WARM_MGR.stop()
        QUANT_MGR.stop()
        server.server_close()
        HTTP_SERVER = None

    if SERVER_RESTART_REQUESTED:
        if os.environ.get("TELA_SUPERVISOR") == "1":
            sys.exit(42)
        env = os.environ.copy()
        env["TELA_NO_BROWSER"] = "1"
        restart_cmd = (
            [sys.executable]
            if IS_FROZEN_BUILD
            else [sys.executable, "-u", str(Path(__file__).resolve())]
        )
        subprocess.Popen(
            restart_cmd,
            env=env,
            cwd=str(TELA_ROOT),
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        sys.exit(0)


if __name__ == "__main__":
    main()
