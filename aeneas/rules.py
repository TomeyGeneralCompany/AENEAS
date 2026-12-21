"""Local JSON custom rule engine for AENEAS keyword buckets.

Each rule defines a user-created keyword bucket stored in `rules.json`:
  - id: unique identifier
  - name: bucket display name
  - keywords: list of case-insensitive terms
  - match_mode: "any" | "all"
  - sender_filter: optional comma-separated sender email or @domain filters
  - exclude_keywords: optional terms that disqualify a message from this bucket
  - search_in: "both" | "subject" | "body"
  - color: visual accent token ("teal", "crimson", "amber", "slate")
  - enabled: boolean
"""
from __future__ import annotations

_COVENANT_ANCHOR = "Psalm 119:105 — Thy word is a lamp unto my feet, and a light unto my path."


from dataclasses import asdict, dataclass, field
import json
import os
from pathlib import Path
import re
import secrets
from typing import Iterable

VALID_MATCH_MODES = ("any", "all")
VALID_SEARCH_IN = ("both", "subject", "body")
VALID_COLORS = ("teal", "crimson", "amber", "slate")


def _clean_terms(raw: Iterable[str] | str | None) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        parts = re.split(r"[,\n;]+", raw)
    else:
        parts = [str(item) for item in raw]
    out: list[str] = []
    seen: set[str] = set()
    for part in parts:
        cleaned = " ".join(str(part).strip().split())
        if not cleaned:
            continue
        low = cleaned.casefold()
        if low not in seen:
            seen.add(low)
            out.append(cleaned[:120])
    return out


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug[:40] or "bucket"


@dataclass
class BucketRule:
    id: str
    name: str
    keywords: list[str] = field(default_factory=list)
    match_mode: str = "any"
    sender_filter: str = ""
    exclude_keywords: list[str] = field(default_factory=list)
    search_in: str = "both"
    color: str = "teal"
    enabled: bool = True

    def normalized(self) -> "BucketRule":
        name = " ".join(str(self.name or "").strip().split())[:80]
        if not name:
            raise ValueError("Bucket name cannot be empty.")
        match_mode = str(self.match_mode or "any").strip().lower()
        if match_mode not in VALID_MATCH_MODES:
            match_mode = "any"
        search_in = str(self.search_in or "both").strip().lower()
        if search_in not in VALID_SEARCH_IN:
            search_in = "both"
        color = str(self.color or "teal").strip().lower()
        if color not in VALID_COLORS:
            color = "teal"
        keywords = _clean_terms(self.keywords)
        exclude_keywords = _clean_terms(self.exclude_keywords)
        sender_parts = _clean_terms(self.sender_filter)
        sender_filter = ", ".join(sender_parts)[:240]
        if not keywords and not sender_filter:
            raise ValueError("Add at least one keyword or a sender filter for this bucket.")
        rid = re.sub(r"[^a-zA-Z0-9_-]+", "", str(self.id or "").strip())[:60]
        if not rid:
            rid = f"{_slugify(name)}-{secrets.token_hex(3)}"
        return BucketRule(
            id=rid,
            name=name,
            keywords=keywords,
            match_mode=match_mode,
            sender_filter=sender_filter,
            exclude_keywords=exclude_keywords,
            search_in=search_in,
            color=color,
            enabled=bool(self.enabled),
        )

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "BucketRule":
        return cls(
            id=str(data.get("id", "")),
            name=str(data.get("name", "")),
            keywords=_clean_terms(data.get("keywords")),
            match_mode=str(data.get("match_mode", "any")),
            sender_filter=str(data.get("sender_filter", "") or ""),
            exclude_keywords=_clean_terms(data.get("exclude_keywords")),
            search_in=str(data.get("search_in", "both")),
            color=str(data.get("color", "teal")),
            enabled=bool(data.get("enabled", True)),
        ).normalized()


DEFAULT_RULES: tuple[dict, ...] = (
    {
        "id": "urgent-requests",
        "name": "Urgent & Requests",
        "keywords": ["urgent", "quote", "estimate", "asap", "request", "callback"],
        "match_mode": "any",
        "sender_filter": "",
        "exclude_keywords": ["unsubscribe"],
        "search_in": "both",
        "color": "crimson",
        "enabled": True,
    },
    {
        "id": "invoices-receipts",
        "name": "Invoices & Receipts",
        "keywords": ["invoice", "receipt", "payment", "statement", "order confirmation", "paid"],
        "match_mode": "any",
        "sender_filter": "",
        "exclude_keywords": [],
        "search_in": "both",
        "color": "teal",
        "enabled": True,
    },
    {
        "id": "shipping-orders",
        "name": "Shipping & Orders",
        "keywords": ["tracking", "shipped", "delivery", "out for delivery", "package"],
        "match_mode": "any",
        "sender_filter": "",
        "exclude_keywords": [],
        "search_in": "both",
        "color": "amber",
        "enabled": True,
    },
    {
        "id": "bills-payments",
        "name": "Bills & Payments",
        "keywords": ["bill", "amount due", "balance due", "payment due", "autopay", "utility", "statement"],
        "match_mode": "any",
        "sender_filter": "",
        "exclude_keywords": ["unsubscribe"],
        "search_in": "both",
        "color": "teal",
        "enabled": True,
    },
    {
        "id": "family-friends",
        "name": "Family & Friends",
        "keywords": [],
        "match_mode": "any",
        "sender_filter": "@gmail.com, @yahoo.com, @icloud.com, @outlook.com, @hotmail.com, @aol.com",
        "exclude_keywords": ["unsubscribe", "no-reply", "noreply", "newsletter", "promo", "tracking", "order confirmation"],
        "search_in": "both",
        "color": "slate",
        "enabled": True,
    },
    {
        "id": "appointments-alerts",
        "name": "Appointments & Alerts",
        "keywords": ["appointment", "reminder", "verification code", "security alert", "confirmed for"],
        "match_mode": "any",
        "sender_filter": "",
        "exclude_keywords": ["unsubscribe"],
        "search_in": "both",
        "color": "crimson",
        "enabled": True,
    },
    {
        "id": "promotions-clutter",
        "name": "Promotions & Clutter",
        "keywords": ["unsubscribe", "% off", "limited time", "newsletter", "special offer", "flash sale"],
        "match_mode": "any",
        "sender_filter": "",
        "exclude_keywords": [],
        "search_in": "both",
        "color": "amber",
        "enabled": True,
    },
)


def default_rules() -> list[BucketRule]:
    return [BucketRule.from_dict(item) for item in DEFAULT_RULES]


def load_rules(path: Path) -> list[BucketRule]:
    p = Path(path)
    if not p.is_file():
        rules = default_rules()
        save_rules(p, rules)
        return rules
    raw = json.loads(p.read_text(encoding="utf-8"))
    items = raw.get("rules", raw) if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        raise ValueError('rules.json must contain a JSON array or {"rules": [...]}.')
    seen: set[str] = set()
    rules: list[BucketRule] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        rule = BucketRule.from_dict(item)
        if rule.id in seen:
            rule.id = f"{rule.id}-{secrets.token_hex(2)}"
        seen.add(rule.id)
        rules.append(rule)
    return rules


def save_rules(path: Path, rules: list[BucketRule]) -> list[BucketRule]:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    normalized = [r.normalized() for r in rules]
    payload = {
        "schema_version": 1,
        "rules": [r.to_dict() for r in normalized],
    }
    tmp = p.with_suffix(f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)
    return normalized


def _sender_matches(sender_email: str, sender_name: str, sender_filter: str) -> bool:
    filters = _clean_terms(sender_filter)
    if not filters:
        return True
    hay_email = str(sender_email or "").strip().casefold()
    hay_name = str(sender_name or "").strip().casefold()
    combined = f"{hay_name} <{hay_email}>"
    for token in filters:
        t = token.casefold()
        if t.startswith("@"):
            if hay_email.endswith(t) or t in hay_email:
                return True
        elif t in hay_email or t in combined:
            return True
    return False


def match_rule(message: dict, rule: BucketRule) -> list[str] | None:
    """Return list of matched terms/sender hits if `message` matches `rule`, else None."""
    if not rule.enabled:
        return None
    sender_email = str(message.get("sender_email") or "")
    sender_name = str(message.get("sender_name") or "")
    if rule.sender_filter and not _sender_matches(sender_email, sender_name, rule.sender_filter):
        return None

    subject = str(message.get("subject") or "")
    body = str(message.get("body_text") or message.get("snippet") or "")
    if rule.search_in == "subject":
        haystack = subject.casefold()
    elif rule.search_in == "body":
        haystack = body.casefold()
    else:
        haystack = f"{subject}\n{body}".casefold()

    for excl in rule.exclude_keywords:
        if excl.casefold() in haystack:
            return None

    hits: list[str] = []
    if rule.keywords:
        for kw in rule.keywords:
            if kw.casefold() in haystack:
                hits.append(kw)
        if rule.match_mode == "all":
            if len(hits) != len(rule.keywords):
                return None
        else:
            if not hits:
                return None
    if rule.sender_filter and not hits:
        hits.append(f"sender:{rule.sender_filter}")
    return hits


def classify_message(message: dict, rules: list[BucketRule]) -> list[dict]:
    """Evaluate all enabled rules against one email and return matched buckets."""
    matches: list[dict] = []
    for rule in rules:
        hits = match_rule(message, rule)
        if hits is not None:
            matches.append({
                "bucket_id": rule.id,
                "bucket_name": rule.name,
                "matched_keywords": hits,
            })
    return matches
