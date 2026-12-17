"""Durable SQLite local email & bucket store with safe 0o600 local secret storage."""
from __future__ import annotations

_COVENANT_ANCHOR = "Proverbs 16:3 — Commit thy works unto the LORD, and thy thoughts shall be established."


from contextlib import closing
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import stat
from typing import Iterable

from .presets import get_preset
from .rules import BucketRule, classify_message

UNBUCKETED_ID = "__unbucketed__"

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sync_state (
    folder TEXT PRIMARY KEY,
    uidvalidity TEXT NOT NULL DEFAULT '',
    last_sync_at TEXT NOT NULL DEFAULT '',
    last_error TEXT NOT NULL DEFAULT '',
    last_imported INTEGER NOT NULL DEFAULT 0,
    total_synced INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_key TEXT NOT NULL UNIQUE,
    folder TEXT NOT NULL DEFAULT 'INBOX',
    imap_uid TEXT NOT NULL DEFAULT '',
    message_id TEXT NOT NULL DEFAULT '',
    sender_name TEXT NOT NULL DEFAULT '',
    sender_email TEXT NOT NULL DEFAULT '',
    subject TEXT NOT NULL DEFAULT '',
    snippet TEXT NOT NULL DEFAULT '',
    body_text TEXT NOT NULL DEFAULT '',
    received_at TEXT NOT NULL DEFAULT '',
    is_read INTEGER NOT NULL DEFAULT 0,
    starred INTEGER NOT NULL DEFAULT 0,
    synced_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_messages_received ON messages(received_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_messages_unread ON messages(is_read, id DESC);

CREATE TABLE IF NOT EXISTS message_buckets (
    message_row_id INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    bucket_id TEXT NOT NULL,
    matched_keywords TEXT NOT NULL DEFAULT '[]',
    PRIMARY KEY (message_row_id, bucket_id)
);

CREATE INDEX IF NOT EXISTS idx_message_buckets_bucket ON message_buckets(bucket_id, message_row_id DESC);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_data_dir() -> Path:
    override = os.environ.get("AENEAS_DATA_DIR", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        return (base / "AENEAS").resolve()
    xdg = os.environ.get("XDG_DATA_HOME", "").strip()
    if xdg:
        return (Path(xdg) / "aeneas").resolve()
    return (Path.home() / ".local" / "share" / "aeneas").resolve()


def _chmod_600(path: Path) -> None:
    try:
        if os.name != "nt" and path.exists():
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


class MailStore:
    def __init__(self, data_dir: Path | str | None = None):
        self.data_dir = Path(data_dir).expanduser().resolve() if data_dir else default_data_dir()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "aeneas.db"
        self.rules_path = self.data_dir / "rules.json"
        self.secret_path = self.data_dir / "mailbox.secret"
        self._init_db()

    def connect(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.db_path, timeout=20.0)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        return con

    def _init_db(self) -> None:
        with closing(self.connect()) as con:
            con.executescript(SCHEMA)
            con.commit()
        _chmod_600(self.db_path)

    # --- Settings & Local Secret Management ---
    def get_settings(self) -> dict:
        defaults = {
            "provider": "gmail",
            "imap_host": "imap.gmail.com",
            "imap_port": 993,
            "imap_folder": "INBOX",
            "imap_user": os.environ.get("AENEAS_USER", "").strip(),
            "poll_interval_sec": 300,
            "max_fetch": 150,
            "auto_poll": True,
        }
        with closing(self.connect()) as con:
            rows = con.execute("SELECT key, value FROM settings").fetchall()
        stored = {r["key"]: r["value"] for r in rows}
        provider = stored.get("provider", defaults["provider"])
        preset = get_preset(provider)
        try:
            port = int(stored.get("imap_port", preset.imap_port))
        except ValueError:
            port = preset.imap_port
        try:
            poll_sec = max(30, min(3600, int(stored.get("poll_interval_sec", defaults["poll_interval_sec"]))))
        except ValueError:
            poll_sec = defaults["poll_interval_sec"]
        try:
            max_fetch = max(10, min(500, int(stored.get("max_fetch", defaults["max_fetch"]))))
        except ValueError:
            max_fetch = defaults["max_fetch"]
        return {
            "provider": preset.id,
            "imap_host": (stored.get("imap_host") or preset.imap_host).strip(),
            "imap_port": port,
            "imap_folder": (stored.get("imap_folder") or preset.default_folder or "INBOX").strip(),
            "imap_user": (stored.get("imap_user") or defaults["imap_user"]).strip(),
            "poll_interval_sec": poll_sec,
            "max_fetch": max_fetch,
            "auto_poll": stored.get("auto_poll", "1") != "0",
            "has_password": bool(self.get_app_password()),
        }

    def save_settings(self, payload: dict) -> dict:
        provider = str(payload.get("provider") or "gmail").strip().lower()
        preset = get_preset(provider)
        imap_host = str(payload.get("imap_host") or preset.imap_host).strip()
        try:
            imap_port = int(payload.get("imap_port") or preset.imap_port)
        except (TypeError, ValueError) as exc:
            raise ValueError("IMAP port must be a valid integer between 1 and 65535.") from exc
        if not (1 <= imap_port <= 65535):
            raise ValueError("IMAP port must be between 1 and 65535.")
        imap_folder = str(payload.get("imap_folder") or preset.default_folder or "INBOX").strip()[:120] or "INBOX"
        imap_user = str(payload.get("imap_user") or "").strip()[:200]
        try:
            poll_sec = max(30, min(3600, int(payload.get("poll_interval_sec", 300))))
        except (TypeError, ValueError):
            poll_sec = 300
        try:
            max_fetch = max(10, min(500, int(payload.get("max_fetch", 150))))
        except (TypeError, ValueError):
            max_fetch = 150
        auto_poll = "1" if payload.get("auto_poll", True) else "0"

        now = utc_now()
        updates = {
            "provider": preset.id,
            "imap_host": imap_host,
            "imap_port": str(imap_port),
            "imap_folder": imap_folder,
            "imap_user": imap_user,
            "poll_interval_sec": str(poll_sec),
            "max_fetch": str(max_fetch),
            "auto_poll": auto_poll,
        }
        with closing(self.connect()) as con:
            for k, v in updates.items():
                con.execute(
                    """INSERT INTO settings(key, value, updated_at) VALUES(?, ?, ?)
                       ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at""",
                    (k, v, now),
                )
            con.commit()

        raw_pw = payload.get("app_password")
        if raw_pw is not None:
            cleaned_pw = str(raw_pw).replace(" ", "").strip()
            if cleaned_pw:
                self.set_app_password(cleaned_pw)
        if payload.get("clear_password"):
            self.clear_app_password()
        return self.get_settings()

    def get_app_password(self) -> str:
        env_pw = os.environ.get("AENEAS_APP_PASSWORD", "").replace(" ", "").strip()
        if env_pw:
            return env_pw
        if self.secret_path.is_file():
            try:
                return self.secret_path.read_text(encoding="utf-8").replace(" ", "").strip()
            except OSError:
                return ""
        return ""

    def set_app_password(self, password: str) -> None:
        cleaned = str(password).replace(" ", "").strip()
        tmp = self.secret_path.with_suffix(f".tmp.{os.getpid()}")
        tmp.write_text(cleaned, encoding="utf-8")
        _chmod_600(tmp)
        os.replace(tmp, self.secret_path)
        _chmod_600(self.secret_path)

    def clear_app_password(self) -> None:
        try:
            if self.secret_path.exists():
                self.secret_path.unlink()
        except OSError:
            pass

    # --- Sync State ---
    def get_sync_state(self, folder: str = "INBOX") -> dict:
        with closing(self.connect()) as con:
            row = con.execute("SELECT * FROM sync_state WHERE folder=?", (folder,)).fetchone()
        if not row:
            return {
                "folder": folder,
                "uidvalidity": "",
                "last_sync_at": "",
                "last_error": "",
                "last_imported": 0,
                "total_synced": 0,
            }
        return dict(row)

    def record_sync_result(self, *, folder: str, uidvalidity: str = "", imported: int = 0, error: str = "") -> None:
        now = utc_now()
        with closing(self.connect()) as con:
            total = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            con.execute(
                """INSERT INTO sync_state(folder, uidvalidity, last_sync_at, last_error, last_imported, total_synced)
                   VALUES(?, ?, ?, ?, ?, ?)
                   ON CONFLICT(folder) DO UPDATE SET
                     uidvalidity=CASE WHEN excluded.uidvalidity != '' THEN excluded.uidvalidity ELSE sync_state.uidvalidity END,
                     last_sync_at=excluded.last_sync_at,
                     last_error=excluded.last_error,
                     last_imported=excluded.last_imported,
                     total_synced=excluded.total_synced""",
                (folder, uidvalidity, now, error[:500], int(imported), int(total)),
            )
            con.commit()

    # --- Messages & Bucket Classification ---
    def has_source_key(self, source_key: str) -> bool:
        with closing(self.connect()) as con:
            return con.execute("SELECT 1 FROM messages WHERE source_key=?", (source_key,)).fetchone() is not None

    def upsert_message(self, msg: dict, rules: list[BucketRule]) -> tuple[int, bool]:
        now = utc_now()
        with closing(self.connect()) as con:
            existing = con.execute("SELECT id FROM messages WHERE source_key=?", (msg["source_key"],)).fetchone()
            if existing:
                return int(existing["id"]), False
            cur = con.execute(
                """INSERT INTO messages(
                       source_key, folder, imap_uid, message_id, sender_name, sender_email,
                       subject, snippet, body_text, received_at, is_read, starred, synced_at
                   ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    msg["source_key"],
                    msg.get("folder", "INBOX"),
                    str(msg.get("imap_uid", "")),
                    str(msg.get("message_id", ""))[:300],
                    str(msg.get("sender_name", ""))[:200],
                    str(msg.get("sender_email", ""))[:200],
                    str(msg.get("subject", "(No subject)"))[:500],
                    str(msg.get("snippet", ""))[:400],
                    str(msg.get("body_text", ""))[:50000],
                    str(msg.get("received_at") or now),
                    1 if msg.get("is_read") else 0,
                    1 if msg.get("starred") else 0,
                    now,
                ),
            )
            row_id = int(cur.lastrowid)
            matches = classify_message(msg, rules)
            if matches:
                for m in matches:
                    con.execute(
                        "INSERT OR REPLACE INTO message_buckets(message_row_id, bucket_id, matched_keywords) VALUES(?, ?, ?)",
                        (row_id, m["bucket_id"], json.dumps(m["matched_keywords"])),
                    )
            else:
                con.execute(
                    "INSERT OR REPLACE INTO message_buckets(message_row_id, bucket_id, matched_keywords) VALUES(?, ?, '[]')",
                    (row_id, UNBUCKETED_ID),
                )
            con.commit()
            return row_id, True

    def reclassify_all(self, rules: list[BucketRule]) -> int:
        with closing(self.connect()) as con:
            rows = con.execute(
                "SELECT id, sender_name, sender_email, subject, snippet, body_text FROM messages"
            ).fetchall()
            con.execute("DELETE FROM message_buckets")
            for row in rows:
                msg = dict(row)
                matches = classify_message(msg, rules)
                if matches:
                    for m in matches:
                        con.execute(
                            "INSERT OR REPLACE INTO message_buckets(message_row_id, bucket_id, matched_keywords) VALUES(?, ?, ?)",
                            (row["id"], m["bucket_id"], json.dumps(m["matched_keywords"])),
                        )
                else:
                    con.execute(
                        "INSERT OR REPLACE INTO message_buckets(message_row_id, bucket_id, matched_keywords) VALUES(?, ?, '[]')",
                        (row["id"], UNBUCKETED_ID),
                    )
            con.commit()
            return len(rows)

    def dashboard_state(
        self,
        rules: list[BucketRule],
        *,
        search: str = "",
        unread_only: bool = False,
        per_bucket_limit: int = 50,
    ) -> dict:
        q = str(search or "").strip().casefold()
        like_pat = f"%{q}%"
        with closing(self.connect()) as con:
            total_messages = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            total_unread = con.execute("SELECT COUNT(*) FROM messages WHERE is_read = 0").fetchone()[0]

            buckets_out: list[dict] = []
            bucket_defs: list[tuple[str, dict]] = [(r.id, r.to_dict()) for r in rules]
            bucket_defs.append((
                UNBUCKETED_ID,
                {
                    "id": UNBUCKETED_ID,
                    "name": "Other / Unmatched",
                    "keywords": [],
                    "match_mode": "any",
                    "sender_filter": "",
                    "exclude_keywords": [],
                    "search_in": "both",
                    "color": "slate",
                    "enabled": True,
                    "system": True,
                },
            ))

            for bucket_id, meta in bucket_defs:
                counts = con.execute(
                    """SELECT COUNT(*) AS total,
                              COALESCE(SUM(CASE WHEN m.is_read = 0 THEN 1 ELSE 0 END), 0) AS unread
                       FROM message_buckets mb
                       JOIN messages m ON m.id = mb.message_row_id
                       WHERE mb.bucket_id = ?""",
                    (bucket_id,),
                ).fetchone()

                sql = """SELECT m.id, m.sender_name, m.sender_email, m.subject, m.snippet,
                                m.received_at, m.is_read, m.starred, mb.matched_keywords
                         FROM message_buckets mb
                         JOIN messages m ON m.id = mb.message_row_id
                         WHERE mb.bucket_id = ?"""
                params: list = [bucket_id]
                if unread_only:
                    sql += " AND m.is_read = 0"
                if q:
                    sql += " AND (LOWER(m.subject) LIKE ? OR LOWER(m.sender_email) LIKE ? OR LOWER(m.sender_name) LIKE ? OR LOWER(m.body_text) LIKE ?)"
                    params.extend([like_pat, like_pat, like_pat, like_pat])
                sql += " ORDER BY m.received_at DESC, m.id DESC LIMIT ?"
                params.append(int(per_bucket_limit))

                msg_rows = con.execute(sql, params).fetchall()
                items = []
                for r in msg_rows:
                    try:
                        mkw = json.loads(r["matched_keywords"] or "[]")
                    except json.JSONDecodeError:
                        mkw = []
                    items.append({
                        "id": int(r["id"]),
                        "sender_name": r["sender_name"],
                        "sender_email": r["sender_email"],
                        "subject": r["subject"],
                        "snippet": r["snippet"],
                        "received_at": r["received_at"],
                        "is_read": bool(r["is_read"]),
                        "starred": bool(r["starred"]),
                        "matched_keywords": mkw,
                    })

                buckets_out.append({
                    **meta,
                    "total_count": int(counts["total"]),
                    "unread_count": int(counts["unread"]),
                    "messages": items,
                })

        return {
            "total_messages": int(total_messages),
            "total_unread": int(total_unread),
            "buckets": buckets_out,
        }

    def get_message(self, msg_id: int) -> dict | None:
        with closing(self.connect()) as con:
            row = con.execute("SELECT * FROM messages WHERE id=?", (int(msg_id),)).fetchone()
            if not row:
                return None
            brows = con.execute(
                "SELECT bucket_id, matched_keywords FROM message_buckets WHERE message_row_id=?",
                (int(msg_id),),
            ).fetchall()
        out = dict(row)
        out["is_read"] = bool(out["is_read"])
        out["starred"] = bool(out["starred"])
        out["buckets"] = [
            {"bucket_id": br["bucket_id"], "matched_keywords": json.loads(br["matched_keywords"] or "[]")}
            for br in brows
        ]
        return out

    def mark_read(self, msg_id: int, is_read: bool = True) -> bool:
        with closing(self.connect()) as con:
            cur = con.execute(
                "UPDATE messages SET is_read=? WHERE id=?",
                (1 if is_read else 0, int(msg_id)),
            )
            con.commit()
            return cur.rowcount > 0

    def mark_bucket_read(self, bucket_id: str) -> int:
        with closing(self.connect()) as con:
            cur = con.execute(
                """UPDATE messages SET is_read = 1
                   WHERE id IN (SELECT message_row_id FROM message_buckets WHERE bucket_id = ?)""",
                (str(bucket_id),),
            )
            con.commit()
            return cur.rowcount

    def toggle_star(self, msg_id: int) -> bool | None:
        with closing(self.connect()) as con:
            row = con.execute("SELECT starred FROM messages WHERE id=?", (int(msg_id),)).fetchone()
            if not row:
                return None
            new_val = 0 if row["starred"] else 1
            con.execute("UPDATE messages SET starred=? WHERE id=?", (new_val, int(msg_id)))
            con.commit()
            return bool(new_val)
