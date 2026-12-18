"""Localhost-only HTTP server and REST API for AENEAS."""
from __future__ import annotations

_COVENANT_ANCHOR = "Psalm 127:1 — Except the LORD build the house, they labour in vain that build it."


import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
from pathlib import Path
import threading
import time
from urllib.parse import parse_qs, unquote, urlparse

from . import __version__
from .imap_sync import sync_mailbox_once, test_imap_connection
from .license_guard import check_runtime_guard, verify_and_activate_key
from .presets import list_presets
from .rules import BucketRule, load_rules, save_rules
from .store import MailStore
from .ui import AENEAS_HTML

log = logging.getLogger("aeneas")
BRAND_DIR = Path(__file__).resolve().parent / "brand"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8780
ALLOWED_BRAND_FILES = {"tomey.png", "tomey-seal.png", "aeneas.png", "aeneas.ico"}


class ReuseThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class AeneasApp:
    def __init__(self, data_dir: Path | str | None = None, *, imap_factory=None, gumroad_post_fn=None, bypass_license: bool = False):
        self.store = MailStore(data_dir)
        self.imap_factory = imap_factory
        self.gumroad_post_fn = gumroad_post_fn
        self.bypass_license = bypass_license
        self.license_path = self.store.data_dir / 'license.key'
        self.lock = threading.RLock()
        self.sync_lock = threading.Lock()
        self.rules: list[BucketRule] = load_rules(self.store.rules_path)
        self._stop_event = threading.Event()
        self._poller_thread: threading.Thread | None = None

    def license_status(self) -> dict:
        if self.bypass_license:
            st = check_runtime_guard(self.license_path)
            st["ok"] = True
            st["code"] = "OK"
            st["reason"] = "License active."
            return st
        return check_runtime_guard(self.license_path)

    def activate_license(self, raw_key: str) -> dict:
        with self.lock:
            return verify_and_activate_key(raw_key, self.license_path, post_fn=self.gumroad_post_fn)

    def reload_rules(self) -> list[BucketRule]:
        with self.lock:
            self.rules = load_rules(self.store.rules_path)
            return list(self.rules)

    def add_rule(self, payload: dict) -> BucketRule:
        with self.lock:
            rule = BucketRule.from_dict({**payload, "id": ""})
            self.rules.append(rule)
            self.rules = save_rules(self.store.rules_path, self.rules)
            self.store.reclassify_all(self.rules)
            return self.rules[-1]

    def update_rule(self, rule_id: str, payload: dict) -> BucketRule:
        with self.lock:
            updated = None
            new_list: list[BucketRule] = []
            for r in self.rules:
                if r.id == rule_id:
                    updated = BucketRule.from_dict({**payload, "id": rule_id})
                    new_list.append(updated)
                else:
                    new_list.append(r)
            if updated is None:
                raise KeyError(f"Bucket rule '{rule_id}' not found.")
            self.rules = save_rules(self.store.rules_path, new_list)
            self.store.reclassify_all(self.rules)
            return updated

    def delete_rule(self, rule_id: str) -> bool:
        with self.lock:
            before = len(self.rules)
            self.rules = [r for r in self.rules if r.id != rule_id]
            if len(self.rules) == before:
                return False
            self.rules = save_rules(self.store.rules_path, self.rules)
            self.store.reclassify_all(self.rules)
            return True

    def replace_rules(self, raw_rules: list[dict]) -> list[BucketRule]:
        with self.lock:
            parsed = [BucketRule.from_dict(item) for item in raw_rules if isinstance(item, dict)]
            self.rules = save_rules(self.store.rules_path, parsed)
            self.store.reclassify_all(self.rules)
            return list(self.rules)

    def sync_now(self) -> dict:
        if not self.sync_lock.acquire(blocking=False):
            return {"ok": True, "imported": 0, "checked": 0, "message": "Sync is already running."}
        try:
            with self.lock:
                rules_snapshot = list(self.rules)
                settings = self.store.get_settings()
            return sync_mailbox_once(
                self.store,
                rules_snapshot,
                settings=settings,
                imap_factory=self.imap_factory,
            )
        finally:
            self.sync_lock.release()

    def start_background_poller(self) -> None:
        if self._poller_thread is not None:
            return

        def _loop():
            while not self._stop_event.is_set():
                cfg = self.store.get_settings()
                interval = max(30, int(cfg.get("poll_interval_sec", 300)))
                if self.license_status().get("ok") and cfg.get("auto_poll") and cfg.get("imap_user") and cfg.get("has_password"):
                    try:
                        res = self.sync_now()
                        if res.get("imported"):
                            log.info("Background sync imported %d new email(s).", res["imported"])
                    except Exception:
                        log.exception("Background IMAP sync failed.")
                self._stop_event.wait(interval)

        self._poller_thread = threading.Thread(target=_loop, name="aeneas-poller", daemon=True)
        self._poller_thread.start()

    def stop_background_poller(self) -> None:
        self._stop_event.set()


def make_handler(app: AeneasApp):
    csp = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "object-src 'none'; "
        "base-uri 'none'; "
        "frame-ancestors 'none'"
    )

    class AeneasHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _send_bytes(self, status: int, content_type: str, payload: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy", csp)
            self.end_headers()
            self.wfile.write(payload)

        def _send_json(self, status: int, data: dict) -> None:
            raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self._send_bytes(status, "application/json; charset=utf-8", raw)

        def _read_json_body(self) -> dict:
            length = int(self.headers.get("Content-Length", "0") or 0)
            if length > 512 * 1024:
                raise ValueError("Request body too large.")
            raw = self.rfile.read(max(0, length))
            if not raw:
                return {}
            parsed = json.loads(raw.decode("utf-8"))
            if not isinstance(parsed, dict):
                raise ValueError("Expected JSON object body.")
            return parsed

        def _verify_local_origin(self) -> bool:
            origin = (self.headers.get("Origin") or "").strip()
            if origin:
                parsed = urlparse(origin)
                if parsed.hostname not in ("127.0.0.1", "localhost", "::1"):
                    return False
            return True

        def do_GET(self):
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            if path == "/favicon.ico":
                ico = BRAND_DIR / "aeneas.ico"
                if ico.is_file():
                    self._send_bytes(HTTPStatus.OK, "image/x-icon", ico.read_bytes())
                    return
            if path in ("/", "/index.html"):
                self._send_bytes(HTTPStatus.OK, "text/html; charset=utf-8", AENEAS_HTML.encode("utf-8"))
                return
            if path == "/manifest.webmanifest":
                manifest = {
                    "id": "com.tomeygeneral.aeneas",
                    "name": "AENEAS — Automated Email Navigation, Extraction And Sorting",
                    "short_name": "AENEAS",
                    "description": "Local-first IMAP keyword-bucket email organizer by Tomey General Company, LLC.",
                    "start_url": "/",
                    "scope": "/",
                    "display": "standalone",
                    "display_override": ["window-controls-overlay", "standalone"],
                    "background_color": "#d8001b",
                    "theme_color": "#d8001b",
                    "icons": [
                        {"src": "/brand/aeneas.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                        {"src": "/brand/aeneas.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
                    ],
                }
                self._send_bytes(
                    HTTPStatus.OK,
                    "application/manifest+json; charset=utf-8",
                    json.dumps(manifest).encode("utf-8"),
                )
                return
            if path == "/sw.js":
                sw_body = (
                    "const C='aeneas-v1';self.addEventListener('install',()=>self.skipWaiting());"
                    "self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));"
                    "self.addEventListener('fetch',e=>{const u=new URL(e.request.url);"
                    "if(u.pathname.startsWith('/api/')||e.request.method!=='GET')return;"
                    "e.respondWith(fetch(e.request));});"
                )
                self._send_bytes(HTTPStatus.OK, "application/javascript; charset=utf-8", sw_body.encode("utf-8"))
                return

            if path.startswith("/brand/"):
                fname = Path(path).name
                if fname in ALLOWED_BRAND_FILES:
                    asset = (BRAND_DIR / fname).resolve()
                    if asset.is_file() and str(asset).startswith(str(BRAND_DIR.resolve())):
                        ctype = "image/x-icon" if fname.endswith(".ico") else "image/png"
                        self._send_bytes(HTTPStatus.OK, ctype, asset.read_bytes())
                        return
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Brand asset not found."})
                return

            if path in ("/health", "/api/health"):
                self._send_json(HTTPStatus.OK, {"ok": True, "app": "aeneas", "version": __version__})
                return

            if path == "/api/license":
                self._send_json(HTTPStatus.OK, app.license_status())
                return
            if path == "/api/state":
                q = (qs.get("q") or [""])[0]
                unread_only = (qs.get("unread") or ["0"])[0] == "1"
                with app.lock:
                    settings = app.store.get_settings()
                    rules_list = [r.to_dict() for r in app.rules]
                    dash = app.store.dashboard_state(app.rules, search=q, unread_only=unread_only)
                    sync_state = app.store.get_sync_state(settings.get("imap_folder", "INBOX"))
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "version": __version__,
                        "presets": list_presets(),
                        "settings": settings,
                        "rules": rules_list,
                        "rules_path": str(app.store.rules_path),
                        "dashboard": dash,
                        "sync_state": sync_state,
                        "license": app.license_status(),
                    },
                )
                return

            if path.startswith("/api/messages/"):
                raw_id = path.split("/api/messages/", 1)[1].strip("/")
                if raw_id.isdigit():
                    msg = app.store.get_message(int(raw_id))
                    if msg:
                        self._send_json(HTTPStatus.OK, msg)
                        return
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Message not found."})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

        def do_POST(self):
            if not self._verify_local_origin():
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Cross-origin write blocked."})
                return
            path = urlparse(self.path).path
            try:
                if path == "/api/license/activate":
                    body = self._read_json_body()
                    res = app.activate_license(str(body.get("license_key") or ""))
                    self._send_json(HTTPStatus.OK if res.get("ok") else HTTPStatus.BAD_REQUEST, res)
                    return
                guard = app.license_status()
                if not guard.get("ok"):
                    try:
                        clen = int(self.headers.get("Content-Length") or "0")
                        if 0 < clen <= MAX_JSON_BODY:
                            self.rfile.read(clen)
                    except Exception:
                        pass
                    self._send_json(HTTPStatus.PAYMENT_REQUIRED, {"ok": False, "license_locked": True, "code": guard.get("code"), "error": guard.get("reason")})
                    return
                if path == "/api/sync":
                    self._read_json_body()
                    res = app.sync_now()
                    self._send_json(HTTPStatus.OK, res)
                    return

                if path == "/api/rules":
                    body = self._read_json_body()
                    rule = app.add_rule(body)
                    self._send_json(HTTPStatus.CREATED, {"ok": True, "rule": rule.to_dict()})
                    return

                if path == "/api/settings":
                    body = self._read_json_body()
                    if "imap_username" in body and not body.get("imap_user"):
                        body["imap_user"] = body["imap_username"]
                    saved = app.store.save_settings(body)
                    self._send_json(HTTPStatus.OK, {"ok": True, "settings": saved})
                    return

                if path == "/api/settings/test":
                    body = self._read_json_body()
                    saved = app.store.get_settings()
                    pw = str(body.get("app_password") or "").strip() or app.store.get_app_password()
                    res = test_imap_connection(
                        host=str(body.get("imap_host") or saved.get("imap_host") or ""),
                        port=int(body.get("imap_port") or saved.get("imap_port") or 993),
                        user=str(body.get("imap_user") or saved.get("imap_user") or ""),
                        password=pw,
                        folder=str(body.get("imap_folder") or saved.get("imap_folder") or "INBOX"),
                        provider=str(body.get("provider") or saved.get("provider") or "gmail"),
                        imap_factory=app.imap_factory,
                    )
                    self._send_json(HTTPStatus.OK, res)
                    return

                if path.startswith("/api/messages/") and path.endswith("/read"):
                    parts = path.strip("/").split("/")
                    if len(parts) == 4 and parts[2].isdigit():
                        body = self._read_json_body()
                        is_read = bool(body.get("is_read", True))
                        ok = app.store.mark_read(int(parts[2]), is_read=is_read)
                        self._send_json(HTTPStatus.OK if ok else HTTPStatus.NOT_FOUND, {"ok": ok})
                        return

                if path.startswith("/api/buckets/") and path.endswith("/read"):
                    self._read_json_body()
                    parts = path.strip("/").split("/")
                    if len(parts) == 4:
                        bucket_id = unquote(parts[2])
                        updated = app.store.mark_bucket_read(bucket_id)
                        self._send_json(HTTPStatus.OK, {"ok": True, "updated": updated})
                        return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})
            except ValueError as err:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(err)})
            except KeyError as err:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(err)})
            except Exception as err:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(err)})

        def do_PUT(self):
            if not self._verify_local_origin():
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Cross-origin write blocked."})
                return
            guard = app.license_status()
            if not guard.get("ok"):
                try:
                    clen = int(self.headers.get("Content-Length") or "0")
                    if 0 < clen <= MAX_JSON_BODY:
                        self.rfile.read(clen)
                except Exception:
                    pass
                self._send_json(HTTPStatus.PAYMENT_REQUIRED, {"ok": False, "license_locked": True, "code": guard.get("code"), "error": guard.get("reason")})
                return
            path = urlparse(self.path).path
            try:
                if path == "/api/rules/bulk":
                    body = self._read_json_body()
                    rules_in = body.get("rules")
                    if not isinstance(rules_in, list):
                        raise ValueError("Expected 'rules' array.")
                    saved = app.replace_rules(rules_in)
                    self._send_json(HTTPStatus.OK, {"ok": True, "rules": [r.to_dict() for r in saved]})
                    return

                if path.startswith("/api/rules/"):
                    rule_id = unquote(path.split("/api/rules/", 1)[1].strip("/"))
                    body = self._read_json_body()
                    rule = app.update_rule(rule_id, body)
                    self._send_json(HTTPStatus.OK, {"ok": True, "rule": rule.to_dict()})
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})
            except ValueError as err:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(err)})
            except KeyError as err:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(err)})

        def do_DELETE(self):
            if not self._verify_local_origin():
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Cross-origin write blocked."})
                return
            guard = app.license_status()
            if not guard.get("ok"):
                self._send_json(HTTPStatus.PAYMENT_REQUIRED, {"ok": False, "license_locked": True, "code": guard.get("code"), "error": guard.get("reason")})
                return
            path = urlparse(self.path).path
            if path.startswith("/api/rules/"):
                rule_id = unquote(path.split("/api/rules/", 1)[1].strip("/"))
                deleted = app.delete_rule(rule_id)
                self._send_json(HTTPStatus.OK if deleted else HTTPStatus.NOT_FOUND, {"ok": deleted})
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

    return AeneasHandler


def create_server(app: AeneasApp, *, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> ReuseThreadingHTTPServer:
    return ReuseThreadingHTTPServer((host, int(port)), make_handler(app))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="aeneas",
        description="AENEAS — Standalone local-first IMAP keyword-bucket email organizer.",
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help="Bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Local HTTP port (default: 8780)")
    parser.add_argument("--data-dir", default=None, help="Directory for local SQLite DB, rules.json, and secret")
    parser.add_argument("--no-poll", action="store_true", help="Disable background IMAP auto-polling")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app = AeneasApp(data_dir=args.data_dir)
    if not args.no_poll:
        app.start_background_poller()
    server = create_server(app, host=args.host, port=args.port)
    print(f"AENEAS v{__version__} running at http://{args.host}:{args.port} (data={app.store.data_dir})", flush=True)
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
