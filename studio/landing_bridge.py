"""
Tela Studio Pro v1.4.1 — Ultra-Lightweight Pre-Server Website Landing Bridge
Serves the full in-app Landing Page (#tela-landing-view from static/index.html, including
New Project Coming Soon spotlight + 11 Q&A items) WITHOUT starting server.py or touching GPU/VRAM.
Only spawns server.py (or TelaStudioCore.exe) on port 7865 when the user clicks
"🚀 เข้าสู่สตูดิโอ" on the Landing Page.
"""

from __future__ import annotations

import json
import mimetypes
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent
APP_ROOT = STUDIO_DIR.parent
STATIC_DIR = STUDIO_DIR / "static"
INDEX_HTML_PATH = STATIC_DIR / "index.html"
SETTINGS_PATH = STUDIO_DIR / "settings.json"

STUDIO_PORT = int(os.environ.get("TELA_STUDIO_PORT") or "7865")
LANDING_PORT = int(os.environ.get("TELA_LANDING_PORT") or str(STUDIO_PORT + 10))
CORE_EXE = STUDIO_DIR / "TelaStudioCore.exe"
SERVER_PY = STUDIO_DIR / "server.py"

_LAUNCH_LOCK = threading.Lock()
_HTTP_SERVER: ThreadingHTTPServer | None = None
_CLOSE_TIMER_LOCK = threading.Lock()
_CLOSE_TIMER: threading.Timer | None = None
_LAUNCHED_STUDIO = False


def _is_port_open(port: int, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def _pick_pythonw() -> str:
    exe = Path(sys.executable)
    pyw = exe.with_name("pythonw.exe")
    return str(pyw if pyw.is_file() else exe)


def _cancel_pending_close() -> None:
    global _CLOSE_TIMER
    with _CLOSE_TIMER_LOCK:
        if _CLOSE_TIMER is not None:
            _CLOSE_TIMER.cancel()
            _CLOSE_TIMER = None


def _schedule_bridge_exit(delay: float = 3.5) -> None:
    global _CLOSE_TIMER

    def _stop() -> None:
        if _HTTP_SERVER is not None:
            try:
                _HTTP_SERVER.shutdown()
            except Exception:
                pass

    with _CLOSE_TIMER_LOCK:
        if _CLOSE_TIMER is not None:
            _CLOSE_TIMER.cancel()
        t = threading.Timer(delay, _stop)
        t.daemon = True
        _CLOSE_TIMER = t
        t.start()


def _spawn_studio_server() -> tuple[bool, str]:
    global _LAUNCHED_STUDIO
    studio_enter_url = f"http://127.0.0.1:{STUDIO_PORT}/?open=studio"
    with _LAUNCH_LOCK:
        _LAUNCHED_STUDIO = True
        _cancel_pending_close()
        if _is_port_open(STUDIO_PORT):
            return True, studio_enter_url

        env = os.environ.copy()
        env["TELA_STUDIO_PORT"] = str(STUDIO_PORT)
        env["TELA_NO_BROWSER"] = "1"
        env["TELA_MODELS"] = str(APP_ROOT / "models")
        env["PATH"] = f"{APP_ROOT / 'bin'};{env.get('PATH', '')}"

        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)

        try:
            if CORE_EXE.is_file():
                subprocess.Popen([str(CORE_EXE)], cwd=str(APP_ROOT), env=env, creationflags=creation_flags)
            elif SERVER_PY.is_file():
                subprocess.Popen(
                    [_pick_pythonw(), str(SERVER_PY)],
                    cwd=str(APP_ROOT),
                    env=env,
                    creationflags=creation_flags,
                )
            else:
                return False, "ไม่พบไฟล์ server.py หรือ TelaStudioCore.exe"
        except Exception as exc:
            return False, f"ไม่สามารถเริ่มเซิร์ฟเวอร์ได้: {exc}"

        deadline = time.monotonic() + 25.0
        while time.monotonic() < deadline:
            if _is_port_open(STUDIO_PORT, timeout=0.35):
                return True, studio_enter_url
            time.sleep(0.25)

        return False, f"เซิร์ฟเวอร์ใช้เวลาเริ่มนานเกินกำหนด (Port {STUDIO_PORT})"


def _read_initial_theme() -> str:
    if SETTINGS_PATH.is_file():
        try:
            cfg = json.loads(SETTINGS_PATH.read_text(encoding="utf-8", errors="replace"))
            th = str(cfg.get("ui_theme") or "").strip().lower()
            if th in ("light", "dark"):
                return th
        except Exception:
            pass
    return "light"


def _build_live_landing_html() -> bytes | None:
    """Extract the live #tela-landing-view section from static/index.html so the pre-server
    landing page always matches the full in-app Landing Page (New Project banner + 11 Q&A)."""
    if not INDEX_HTML_PATH.is_file():
        return None
    raw = INDEX_HTML_PATH.read_text(encoding="utf-8", errors="replace")
    start_marker = '<div id="tela-landing-view"'
    end_marker = "<!-- ================= TOP HEADER BAR ================= -->"
    s_idx = raw.find(start_marker)
    e_idx = raw.find(end_marker)
    if s_idx < 0 or e_idx <= s_idx:
        return None

    landing_markup = raw[s_idx:e_idx].rstrip()
    m_css = re.search(r'href="(/styles\.css[^"]*)"', raw)
    styles_href = m_css.group(1) if m_css else "/styles.css"
    m_title = re.search(r"<title>([^<]+)</title>", raw)
    page_title = m_title.group(1) if m_title else "Tela Studio Pro v1.4.1 | Khumsub Reel"
    init_theme = _read_initial_theme()

    html = f"""<!doctype html>
<html lang="th" data-theme="{init_theme}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <script>
    try {{
      const raw = localStorage.getItem("color-scheme") || "{init_theme}";
      const t = raw === "dark" ? "dark" : "light";
      document.documentElement.dataset.theme = t;
      document.querySelector('meta[name="color-scheme"]').content = t;
    }} catch {{}}
  </script>
  <title>{page_title}</title>
  <link rel="icon" type="image/png" href="/favicon.png?v=2">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{styles_href}">
</head>
<body class="widescreen-fit">
{landing_markup}
  <script>
    (() => {{
      let launching = false;
      const overlay = document.getElementById("tela-landing-view");
      const enterSelectors = ["#tlp-enter-top-btn", "#tlp-enter-hero-btn", "#tlp-enter-foot-btn"];
      const enterBtns = enterSelectors.map((s) => document.querySelector(s)).filter(Boolean);
      const origLabels = new Map(enterBtns.map((b) => [b, b.textContent]));

      const syncThemeIcon = () => {{
        const tb = document.getElementById("tlp-theme-btn");
        if (!tb) return;
        tb.textContent = document.documentElement.dataset.theme === "light" ? "🌙" : "☀️";
      }};
      syncThemeIcon();

      document.getElementById("tlp-theme-btn")?.addEventListener("click", () => {{
        const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
        document.documentElement.dataset.theme = next;
        const meta = document.querySelector('meta[name="color-scheme"]');
        if (meta) meta.content = next;
        try {{ localStorage.setItem("color-scheme", next); }} catch {{}}
        syncThemeIcon();
      }});

      // Interactive UI theme showcase switcher (Dark / Light)
      const uiTabs = [...document.querySelectorAll(".tlp-ui-tab")];
      const uiImg = document.getElementById("tlp-ui-showcase-img");
      uiTabs.forEach((tabBtn) => {{
        tabBtn.addEventListener("click", () => {{
          const mode = tabBtn.dataset.tlpPreview === "light" ? "light" : "dark";
          uiTabs.forEach((b) => {{
            const on = b === tabBtn;
            b.classList.toggle("is-active", on);
            b.setAttribute("aria-selected", on ? "true" : "false");
          }});
          if (uiImg) uiImg.src = mode === "light" ? "/landing/ui-light.webp" : "/landing/ui-dark.webp";
        }});
      }});

      // Q&A category filter pills (All / General / Technical)
      const qaPills = [...document.querySelectorAll(".tlp-qa-pill")];
      const qaItems = [...document.querySelectorAll("#tlp-qa-list .tlp-qa-item")];
      qaPills.forEach((pill) => {{
        pill.addEventListener("click", () => {{
          const cat = pill.dataset.tlpQa || "all";
          qaPills.forEach((p) => {{
            const on = p === pill;
            p.classList.toggle("is-active", on);
            p.setAttribute("aria-pressed", on ? "true" : "false");
          }});
          qaItems.forEach((it) => {{
            it.hidden = cat !== "all" && it.dataset.cat !== cat;
          }});
        }});
      }});

      // Smooth anchor scrolling inside #tela-landing-view scroll container
      document.querySelectorAll('a[href^="#tlp-"]').forEach((link) => {{
        link.addEventListener("click", (ev) => {{
          const id = (link.getAttribute("href") || "").slice(1);
          const target = id ? document.getElementById(id) : null;
          if (!target) return;
          ev.preventDefault();
          target.scrollIntoView({{ behavior: "smooth", block: "start" }});
        }});
      }});

      const launchStudio = async () => {{
        if (launching) return;
        launching = true;
        enterBtns.forEach((b) => {{
          b.disabled = true;
          b.textContent = "⏳ กำลังเริ่มเซิร์ฟเวอร์สตูดิโอ...";
        }});
        try {{
          const res = await fetch("/api/launch-studio", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: "{{}}",
          }});
          const data = await res.json();
          if (data && data.ok && data.url) {{
            window.location.replace(data.url);
            return;
          }}
          throw new Error((data && data.error) || "เริ่มเซิร์ฟเวอร์ไม่สำเร็จ");
        }} catch (err) {{
          launching = false;
          enterBtns.forEach((b) => {{
            b.disabled = false;
            b.textContent = origLabels.get(b) || "🚀 เข้าสู่สตูดิโอ →";
          }});
          alert("ไม่สามารถเริ่มเซิร์ฟเวอร์สตูดิโอได้: " + (err?.message || err));
        }}
      }};

      enterBtns.forEach((b) => b.addEventListener("click", launchStudio));

      window.addEventListener("pagehide", () => {{
        if (!launching && navigator.sendBeacon) {{
          try {{ navigator.sendBeacon("/api/landing-closing", "{{}}"); }} catch {{}}
        }}
      }});
    }})();
  </script>
</body>
</html>
"""
    return html.encode("utf-8")


class LandingHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        return

    def _send_bytes(self, body: bytes, ctype: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._send_bytes(body, "application/json; charset=utf-8", status=status)

    def _serve_file(self, path: Path) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = path.read_bytes()
        ctype, _ = mimetypes.guess_type(str(path))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype == "application/javascript":
            ctype += "; charset=utf-8"
        self._send_bytes(body, ctype)

    def do_GET(self) -> None:
        _cancel_pending_close()
        req_path = self.path.split("?", 1)[0]
        if req_path in ("/", "/landing", "/landing.html", "/index.html"):
            live_html = _build_live_landing_html()
            if live_html is not None:
                self._send_bytes(live_html, "text/html; charset=utf-8")
            else:
                self._serve_file(STATIC_DIR / "landing.html")
            return
        if req_path == "/api/landing-status":
            running = _is_port_open(STUDIO_PORT)
            self._send_json(
                {
                    "ok": True,
                    "studio_running": running,
                    "studio_port": STUDIO_PORT,
                    "studio_url": f"http://127.0.0.1:{STUDIO_PORT}/?open=studio",
                }
            )
            return

        rel = req_path.lstrip("/").replace("\\", "/")
        if rel and ".." not in rel:
            cand = (STATIC_DIR / rel).resolve()
            if str(cand).startswith(str(STATIC_DIR.resolve())) and cand.is_file():
                self._serve_file(cand)
                return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        req_path = self.path.split("?", 1)[0]
        if req_path == "/api/launch-studio":
            ok, result = _spawn_studio_server()
            if ok:
                self._send_json({"ok": True, "url": result})
                _schedule_bridge_exit(3.5)
            else:
                self._send_json({"ok": False, "error": result}, status=500)
            return
        if req_path == "/api/landing-closing":
            if not _LAUNCHED_STUDIO:
                _schedule_bridge_exit(4.0)
            self._send_json({"ok": True})
            return
        if req_path == "/api/stop-studio":
            try:
                req = urllib.request.Request(
                    f"http://127.0.0.1:{STUDIO_PORT}/api/server/shutdown",
                    data=b"{}",
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                urllib.request.urlopen(req, timeout=3).read()
            except Exception:
                pass
            time.sleep(0.4)
            self._send_json({"ok": True, "studio_running": _is_port_open(STUDIO_PORT)})
            return
        self.send_error(HTTPStatus.NOT_FOUND)


def main() -> None:
    global _HTTP_SERVER
    mimetypes.add_type("image/webp", ".webp")
    url = f"http://127.0.0.1:{LANDING_PORT}/"
    if _is_port_open(LANDING_PORT):
        webbrowser.open(url)
        return

    server = ThreadingHTTPServer(("127.0.0.1", LANDING_PORT), LandingHandler)
    _HTTP_SERVER = server
    if os.environ.get("TELA_NO_BROWSER") != "1":
        threading.Timer(0.2, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
