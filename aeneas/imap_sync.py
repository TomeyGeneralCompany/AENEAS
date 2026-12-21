"""IMAP4-SSL mailbox synchronizer for AENEAS.

Provides generic MIME decoding,
\Seen flag preservation, UIDVALIDITY-scoped deduplication, and custom rule bucket routing.
"""
from __future__ import annotations

_COVENANT_ANCHOR = "Isaiah 40:31 — But they that wait upon the LORD shall renew their strength."


from datetime import datetime, timedelta, timezone
import email
from email.header import decode_header, make_header
from email.utils import parseaddr, parsedate_to_datetime
from html.parser import HTMLParser
import imaplib
import ipaddress
import os
import re
import socket
import ssl
from typing import Callable

from .presets import PRESET_BY_ID
from .rules import BucketRule
from .store import MailStore, utc_now

_HOST_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{1,252}$")
_FLAGS_SEEN_RE = re.compile(rb"\\Seen\b", re.IGNORECASE)


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._skip = False
        self._chunks: list[str] = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in ("script", "style", "head"):
            self._skip = True
        elif t in ("p", "br", "div", "tr", "li", "h1", "h2", "h3", "h4"):
            self._chunks.append("\n")

    def handle_endtag(self, tag):
        if tag.lower() in ("script", "style", "head"):
            self._skip = False

    def handle_data(self, data):
        if not self._skip:
            self._chunks.append(data)

    def text(self) -> str:
        raw = "".join(self._chunks)
        lines = [" ".join(line.split()) for line in raw.splitlines()]
        return "\n".join(line for line in lines if line).strip()


def _mail_ssl_context() -> ssl.SSLContext:
    ctx = ssl.create_default_context()
    try:
        import certifi  # optional if packaged with certifi
        ctx.load_verify_locations(cafile=certifi.where())
    except Exception:
        pass
    return ctx


def validate_imap_host(host: str, port: int = 993) -> tuple[str, int]:
    """Validate IMAP hostname and port, blocking local/private/metadata network addresses."""
    cleaned = str(host or "").strip().lower()
    if not cleaned or not _HOST_PATTERN.fullmatch(cleaned):
        raise ValueError("Enter a valid IMAP server hostname (for example, imap.gmail.com).")
    try:
        port_num = int(port)
    except (TypeError, ValueError) as exc:
        raise ValueError("IMAP port must be an integer between 1 and 65535.") from exc
    if not (1 <= port_num <= 65535):
        raise ValueError("IMAP port must be between 1 and 65535.")

    allow_local = os.environ.get("AENEAS_ALLOW_LOCAL_IMAP", "") == "1"
    if not allow_local:
        if cleaned in ("localhost", "localhost.localdomain") or cleaned.endswith(".local") or cleaned.endswith(".internal"):
            raise ValueError("Local or internal IMAP hostnames are blocked for safety.")
        try:
            ip = ipaddress.ip_address(cleaned)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
                raise ValueError("Private, loopback, and link-local IP addresses are not allowed for IMAP.")
        except ValueError as err:
            if "not allowed" in str(err):
                raise
            # Hostname: verify resolved addresses are public
            try:
                infos = socket.getaddrinfo(cleaned, port_num, type=socket.SOCK_STREAM)
            except socket.gaierror:
                # Allow DNS resolution errors to surface naturally at connect time
                infos = []
            for info in infos:
                addr = info[4][0]
                try:
                    ip = ipaddress.ip_address(addr)
                    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
                        raise ValueError("IMAP host resolved to a private or loopback address, which is blocked.")
                except ValueError as ip_err:
                    if "blocked" in str(ip_err):
                        raise
    return cleaned, port_num


def decode_mime_header(raw: str | None) -> str:
    if not raw:
        return ""
    try:
        return str(make_header(decode_header(raw))).strip()
    except Exception:
        return str(raw).strip()


def extract_plain_body(msg: email.message.Message) -> str:
    plain_parts: list[str] = []
    html_parts: list[str] = []
    parts = msg.walk() if msg.is_multipart() else [msg]
    for part in parts:
        if part.is_multipart():
            continue
        disp = str(part.get("Content-Disposition") or "").lower()
        if "attachment" in disp or part.get_filename():
            continue
        ctype = part.get_content_type()
        if ctype not in ("text/plain", "text/html"):
            continue
        payload = part.get_payload(decode=True)
        if payload is None:
            continue
        charset = part.get_content_charset() or "utf-8"
        try:
            text = payload.decode(charset, errors="replace")
        except LookupError:
            text = payload.decode("utf-8", errors="replace")
        if ctype == "text/plain":
            plain_parts.append(text.strip())
        else:
            html_parts.append(text)
    if plain_parts:
        return "\n\n".join(p for p in plain_parts if p)[:50000]
    if html_parts:
        parser = _TextExtractor()
        parser.feed("\n".join(html_parts))
        return parser.text()[:50000]
    return ""


def parse_rfc822_message(
    raw_bytes: bytes,
    *,
    source_key: str,
    folder: str,
    imap_uid: str,
    is_read: bool = False,
) -> dict:
    msg = email.message_from_bytes(raw_bytes)
    subject = decode_mime_header(msg.get("Subject")) or "(No subject)"
    from_decoded = decode_mime_header(msg.get("From"))
    sender_name, sender_email = parseaddr(from_decoded)
    sender_email = (sender_email or "").strip().lower()
    sender_name = (sender_name or sender_email or "Unknown sender").strip()
    body_text = extract_plain_body(msg)
    snippet = " ".join(body_text.split())[:220]
    raw_date = msg.get("Date")
    received_at = utc_now()
    if raw_date:
        try:
            dt = parsedate_to_datetime(raw_date)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            received_at = dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            pass
    return {
        "source_key": source_key,
        "folder": folder,
        "imap_uid": str(imap_uid),
        "message_id": (msg.get("Message-ID") or "").strip(),
        "sender_name": sender_name,
        "sender_email": sender_email,
        "subject": subject,
        "snippet": snippet,
        "body_text": body_text,
        "received_at": received_at,
        "is_read": bool(is_read),
    }


def _friendly_imap_error(exc: Exception, provider: str = "gmail") -> str:
    msg = str(exc)
    low = msg.lower()
    preset = PRESET_BY_ID.get(provider)
    if "authenticationfailed" in low or "invalid credentials" in low or "login" in low and "fail" in low:
        if preset and preset.app_password_url:
            return (
                f"Login failed for {preset.label}. Make sure you are using an App Password "
                f"(not your normal login password) and that IMAP is enabled."
            )
        return "IMAP login failed. Check your email address and App Password."
    if "timed out" in low or "timeout" in low:
        return "Connection timed out while contacting the IMAP server. Check host, port (993), and internet access."
    if "getaddrinfo" in low or "name or service not known" in low:
        return "Could not resolve the IMAP hostname. Double-check the provider preset or custom host."
    return f"IMAP error: {msg[:240]}"


def test_imap_connection(
    *,
    host: str,
    port: int,
    user: str,
    password: str,
    folder: str = "INBOX",
    provider: str = "gmail",
    imap_factory: Callable | None = None,
) -> dict:
    clean_host, clean_port = validate_imap_host(host, port)
    clean_user = str(user or "").strip()
    clean_pw = str(password or "").replace(" ", "").strip()
    if not clean_user or not clean_pw:
        return {"ok": False, "message": "Enter both your email address and App Password first."}

    factory = imap_factory or (lambda h, p: imaplib.IMAP4_SSL(h, p, ssl_context=_mail_ssl_context(), timeout=20))
    conn = None
    try:
        conn = factory(clean_host, clean_port)
        conn.login(clean_user, clean_pw)
        status, sel = conn.select(folder or "INBOX", readonly=True)
        if status != "OK":
            return {"ok": False, "message": f"Connected, but folder '{folder}' could not be opened."}
        msg_count = 0
        if sel and sel[0]:
            try:
                msg_count = int(sel[0].decode(errors="ignore").strip())
            except ValueError:
                msg_count = 0
        return {
            "ok": True,
            "message": f"Connected to {clean_host}:{clean_port} ({folder}: {msg_count} messages available).",
            "message_count": msg_count,
        }
    except Exception as exc:
        return {"ok": False, "message": _friendly_imap_error(exc, provider=provider)}
    finally:
        if conn is not None:
            try:
                conn.logout()
            except Exception:
                pass


def sync_mailbox_once(
    store: MailStore,
    rules: list[BucketRule],
    *,
    settings: dict | None = None,
    password: str | None = None,
    imap_factory: Callable | None = None,
) -> dict:
    cfg = settings or store.get_settings()
    user = str(cfg.get("imap_user") or "").strip()
    secret = (password if password is not None else store.get_app_password()).replace(" ", "").strip()
    folder = str(cfg.get("imap_folder") or "INBOX").strip() or "INBOX"
    provider = str(cfg.get("provider") or "gmail").strip().lower()
    if not (user and secret):
        return {
            "ok": False,
            "imported": 0,
            "checked": 0,
            "message": "Mailbox is not configured yet. Open Mailbox Setup to choose a provider and enter your App Password.",
        }

    try:
        host, port = validate_imap_host(cfg.get("imap_host", ""), int(cfg.get("imap_port", 993)))
    except ValueError as err:
        store.record_sync_result(folder=folder, error=str(err))
        return {"ok": False, "imported": 0, "checked": 0, "message": str(err)}

    raw_max_fetch = cfg.get("max_fetch", 0)
    try:
        max_fetch_val = int(raw_max_fetch) if raw_max_fetch not in (None, "") else 0
    except (TypeError, ValueError):
        max_fetch_val = 0
    max_fetch = 0 if max_fetch_val <= 0 else max(10, min(50000, max_fetch_val))

    try:
        batch_size = max(10, min(1000, int(cfg.get("batch_size", 200))))
    except (TypeError, ValueError):
        batch_size = 200

    try:
        lookback_days = max(0, int(cfg.get("lookback_days", 0) or 0))
    except (TypeError, ValueError):
        lookback_days = 0

    factory = imap_factory or (lambda h, p: imaplib.IMAP4_SSL(h, p, ssl_context=_mail_ssl_context(), timeout=20))

    imported = 0
    checked = 0
    total_available = 0
    remaining = 0
    uidvalidity = ""
    conn = None
    try:
        conn = factory(host, port)
        conn.login(user, secret)
        status, _ = conn.select(folder, readonly=True)
        if status != "OK":
            raise RuntimeError(f"Cannot select folder '{folder}'")
        _, info = conn.response("UIDVALIDITY")
        uidvalidity = info[0].decode(errors="replace").strip() if info and info[0] else "unknown"

        if lookback_days > 0:
            since_dt = datetime.now(timezone.utc) - timedelta(days=lookback_days)
            since_str = since_dt.strftime("%d-%b-%Y")
            status, data = conn.uid("search", None, "SINCE", since_str)
        else:
            status, data = conn.uid("search", None, "ALL")
        if status != "OK" or not data or not data[0]:
            store.record_sync_result(folder=folder, uidvalidity=uidvalidity, imported=0, error="")
            return {
                "ok": True,
                "imported": 0,
                "checked": 0,
                "total_available": 0,
                "remaining": 0,
                "message": "Mailbox checked — no messages found.",
            }

        all_uids = data[0].split()
        if max_fetch > 0:
            target_uids = all_uids[-max_fetch:]
        else:
            target_uids = all_uids
        total_available = len(target_uids)

        # Walk newest-first and skip UIDs already imported
        pending_uids: list[bytes] = []
        for uid_b in reversed(target_uids):
            uid_str = uid_b.decode(errors="replace")
            source_key = f"imap:{user.lower()}:{folder}:{uidvalidity}:{uid_str}"
            if store.has_source_key(source_key):
                continue
            pending_uids.append(uid_b)

        uids = pending_uids[:batch_size]
        remaining = max(0, len(pending_uids) - len(uids))

        for uid_b in uids:
            uid_str = uid_b.decode(errors="replace")
            source_key = f"imap:{user.lower()}:{folder}:{uidvalidity}:{uid_str}"
            checked += 1
            res, records = conn.uid("fetch", uid_b, "(FLAGS RFC822)")
            if res != "OK" or not records:
                continue
            raw_bytes = None
            is_read = False
            for entry in records:
                if isinstance(entry, tuple) and len(entry) >= 2:
                    meta_b, payload_b = entry[0], entry[1]
                    if isinstance(meta_b, bytes) and _FLAGS_SEEN_RE.search(meta_b):
                        is_read = True
                    if isinstance(payload_b, bytes):
                        raw_bytes = payload_b
            if not raw_bytes:
                continue
            parsed = parse_rfc822_message(
                raw_bytes,
                source_key=source_key,
                folder=folder,
                imap_uid=uid_str,
                is_read=is_read,
            )
            _, added = store.upsert_message(parsed, rules)
            if added:
                imported += 1

        store.record_sync_result(folder=folder, uidvalidity=uidvalidity, imported=imported, error="")
        msg = f"Synced {folder}: {imported} new message(s) imported."
        if remaining > 0:
            msg += f" {remaining} older message(s) remaining (sync again to continue backfill)."
        return {
            "ok": True,
            "imported": imported,
            "checked": checked,
            "total_available": total_available,
            "remaining": remaining,
            "message": msg,
        }
    except Exception as exc:
        friendly = _friendly_imap_error(exc, provider=provider)
        store.record_sync_result(folder=folder, uidvalidity=uidvalidity, imported=imported, error=friendly)
        return {"ok": False, "imported": imported, "checked": checked, "message": friendly}
    finally:
        if conn is not None:
            try:
                conn.logout()
            except Exception:
                pass
