#!/usr/bin/env python3
"""Cross-platform self-contained WALT Mail desktop launcher (Windows, macOS, Linux, ChromeOS)."""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
import socket
import sys
import threading
import time
from urllib.request import urlopen
import webbrowser

# Ensure package root is importable from repo checkout, /opt/walt-mail (.deb), or PyInstaller bundle
if getattr(sys, "frozen", False):
    candidates = [Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))]
else:
    here = Path(__file__).resolve().parent
    candidates = [here, here.parent]

for cand in candidates:
    s = str(cand)
    if s not in sys.path:
        sys.path.insert(0, s)

from walt_mail import __version__
from walt_mail.server import DEFAULT_HOST, DEFAULT_PORT, WaltMailApp, create_server


def _is_walt_mail_running(port: int) -> bool:
    """Return True if a WALT Mail desktop instance is already serving on localhost:port."""
    try:
        with urlopen(f"http://{DEFAULT_HOST}:{port}/api/health", timeout=0.6) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("app") == "walt_mail"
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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="WALT Mail Desktop Launcher")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    # Single-instance guard: double-clicking the desktop icon again simply reopens the inbox
    if _is_walt_mail_running(args.port):
        url = f"http://{DEFAULT_HOST}:{args.port}/"
        if not args.no_browser:
            try:
                webbrowser.open(url)
            except Exception:
                pass
        print(f"WALT Mail is already running at {url}", flush=True)
        return 0

    port = _find_open_port(args.port)
    url = f"http://{DEFAULT_HOST}:{port}/"

    app = WaltMailApp(data_dir=args.data_dir)
    app.start_background_poller()
    server = create_server(app, host=DEFAULT_HOST, port=port)

    if not args.no_browser:
        def _open():
            time.sleep(0.4)
            try:
                webbrowser.open(url)
            except Exception:
                pass

        threading.Thread(target=_open, daemon=True).start()

    print(f"WALT Mail Desktop v{__version__} running at {url}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        app.stop_background_poller()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
