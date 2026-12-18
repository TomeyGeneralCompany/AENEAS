#!/usr/bin/env python3
"""Cross-platform self-contained AENEAS desktop launcher (Windows, macOS, Linux, ChromeOS)."""
from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import threading
import time
from urllib.request import urlopen
import webbrowser

# Ensure package root is importable from repo checkout, /opt/aeneas (.deb), .app/Resources, or PyInstaller bundle
if getattr(sys, "frozen", False):
    candidates = [Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))]
else:
    here = Path(__file__).resolve().parent
    candidates = [here, here.parent]
for cand in candidates:
    s = str(cand)
    if s not in sys.path:
        sys.path.insert(0, s)

from aeneas import __version__
from aeneas.server import DEFAULT_HOST, DEFAULT_PORT, AeneasApp, create_server

WINDOWS_MUTEX_NAME = "TomeyGeneralAeneasMutex"


def _detect_platform(requested: str = "auto") -> str:
    if requested and requested != "auto":
        return requested
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    if Path("/dev/.cros_milestone").exists() or shutil.which("garcon-url-handler"):
        return "chromeos"
    return "linux"


def _acquire_windows_mutex():
    """Register named Win32 mutex so Inno Setup detects a running AENEAS instance cleanly."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        return ctypes.windll.kernel32.CreateMutexW(None, False, WINDOWS_MUTEX_NAME)
    except Exception:
        return None


def _is_aeneas_running(port: int) -> bool:
    """Return True if an AENEAS desktop instance is already serving on localhost:port."""
    try:
        with urlopen(f"http://{DEFAULT_HOST}:{port}/api/health", timeout=0.6) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("app") == "aeneas"
    except Exception:
        return False
    return False


def _find_open_port(preferred: int = DEFAULT_PORT) -> int:
    for port in (preferred, *range(preferred + 1, preferred + 20)):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((DEFAULT_HOST, port))
                return port
            except OSError:
                continue
    return preferred


def _open_app_window(url: str, *, platform_name: str, prefer_app_window: bool = True) -> bool:
    """Open AENEAS in a native dedicated app window when available, else default system browser."""
    if prefer_app_window:
        if platform_name == "chromeos" and shutil.which("garcon-url-handler"):
            try:
                subprocess.Popen(
                    ["garcon-url-handler", url],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return True
            except Exception:
                pass

        if platform_name == "windows":
            win_browsers = [
                Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                Path(os.environ.get("PROGRAMFILES", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
                Path(os.environ.get("PROGRAMFILES", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
                Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
            ]
            for exe in win_browsers:
                if exe.is_file():
                    try:
                        subprocess.Popen(
                            [str(exe), f"--app={url}"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                        )
                        return True
                    except Exception:
                        pass

        if platform_name == "macos":
            mac_browsers = [
                Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
                Path("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"),
                Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
            ]
            for exe in mac_browsers:
                if exe.is_file():
                    try:
                        subprocess.Popen(
                            [str(exe), f"--app={url}"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                        )
                        return True
                    except Exception:
                        pass

        if platform_name in ("linux", "chromeos"):
            for cmd in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
                exe = shutil.which(cmd)
                if exe:
                    try:
                        subprocess.Popen(
                            [exe, f"--app={url}", "--class=AENEAS"],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                        )
                        return True
                    except Exception:
                        pass

    try:
        return bool(webbrowser.open(url))
    except Exception:
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="AENEAS Desktop Launcher")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--platform", choices=("auto", "windows", "macos", "linux", "chromeos"), default="auto")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--browser-tab", action="store_true", help="Open in a regular browser tab instead of app window")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    platform_name = _detect_platform(args.platform)
    prefer_app = not args.browser_tab

    # Single-instance guard: double-clicking the desktop icon again reopens your inbox immediately
    if _is_aeneas_running(args.port):
        url = f"http://{DEFAULT_HOST}:{args.port}/"
        if not args.no_browser:
            _open_app_window(url, platform_name=platform_name, prefer_app_window=prefer_app)
        print(f"AENEAS is already running at {url}", flush=True)
        return 0

    _mutex = _acquire_windows_mutex()
    port = _find_open_port(args.port)
    url = f"http://{DEFAULT_HOST}:{port}/"

    app = AeneasApp(data_dir=args.data_dir)
    app.start_background_poller()
    server = create_server(app, host=DEFAULT_HOST, port=port)

    if not args.no_browser:
        def _open():
            time.sleep(0.4)
            _open_app_window(url, platform_name=platform_name, prefer_app_window=prefer_app)
        threading.Thread(target=_open, daemon=True).start()

    print(f"AENEAS Desktop v{__version__} ({platform_name}) running at {url}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        app.stop_background_poller()
        server.server_close()
        del _mutex
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
