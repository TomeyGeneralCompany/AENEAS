#!/usr/bin/env python3
"""Cross-platform self-contained WALT Mail desktop launcher (Windows, macOS, Linux, ChromeOS)."""
from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path
import socket
import sys
import threading
import time
import webbrowser

# Ensure package root is importable when run directly or frozen by PyInstaller
if getattr(sys, "frozen", False):
    _base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
else:
    _base = Path(__file__).resolve().parent.parent
if str(_base) not in sys.path:
    sys.path.insert(0, str(_base))

from walt_mail import __version__
from walt_mail.server import DEFAULT_HOST, DEFAULT_PORT, WaltMailApp, create_server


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
    port = _find_open_port(args.port)
    url = f"http://{DEFAULT_HOST}:{port}/"

    app = WaltMailApp(data_dir=args.data_dir)
    app.start_background_poller()
    server = create_server(app, host=DEFAULT_HOST, port=port)

    if not args.no_browser:
        def _open():
            time.sleep(0.45)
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
