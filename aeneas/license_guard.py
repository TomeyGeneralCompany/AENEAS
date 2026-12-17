"""AENEAS Gumroad License Guard, Hardware Binding, and Source Integrity Anchor.

Mirrors the WALT / MAVIS licensing architecture with zero third-party dependencies:
- Zero-server Gumroad v2 License API verification (2-phase probe -> commit, refund/dispute/max-uses checks)
- Hardware-bound offline perpetual receipt (`AEN-GUM1.<payload>.<hmac>`) tied to `AEN-HW-XXXX-XXXX-XXXX-XXXX`
- Offline vendor-signed Ed25519 keys (`AEN1.<payload>.<sig>`)
- Load-bearing integrity anchors across core AENEAS modules
"""

from __future__ import annotations

import ast
import base64
from datetime import datetime, timezone
import hashlib
import hmac
import importlib
import json
import os
from pathlib import Path
import platform
import re
import socket
import subprocess
import sys
from urllib.parse import urlencode
import urllib.error
import urllib.request
import uuid

_COVENANT_ANCHOR = "2 Thessalonians 3:3 — But the Lord is faithful, who shall stablish you, and keep you from evil."

COVENANT_MODULES = (
    "presets",
    "rules",
    "store",
    "imap_sync",
    "server",
    "ui",
    "license_guard",
)

EXPECTED_COVENANT_SHA256 = "cdca12128eebf7f4bcc573f841bf4cff49003d59f56162c0cbae0b50f731b405"

# Replace with your own generated 32-byte Ed25519 public key hex via:
#   python3 tools/aeneas_license_tool.py --init-keys
# Never embed a private signing seed in shipped code.
DEFAULT_VENDOR_PUBLIC_KEY_HEX = (
    "b935f54d6397ca34bdf74cf88a274281e7d86e83713af73ce0b3f5e998340474"
)

# Commercial Gumroad configuration — paste your Gumroad Product ID(s) here before release
# (or override via AENEAS_GUMROAD_PRODUCT_ID / AENEAS_GUMROAD_PRODUCT_IDS env vars).
GUMROAD_VERIFY_URL = "https://api.gumroad.com/v2/licenses/verify"
GUMROAD_MAX_USES = 2
GUMROAD_PRODUCT_IDS: dict[str, str] = {
    "aeneas_standalone": "-UQskYLewFDnE5Sm17GsyA==",   # Paste your AENEAS standalone Gumroad product_id here
    "complete_suite": "fp-4_o-iAw3HhV2jhskIKw==",      # Optional: paste your Tomey General Complete Suite Gumroad product_id here
}

DEFAULT_PURCHASE_URL = "https://tomeygeneral.gumroad.com"
DEFAULT_LICENSE_PRICE = "$40 one-time (no subscription)"
DEFAULT_SUPPORT_EMAIL = "tomeygeneral@gmail.com"
DEFAULT_SUPPORT_PHONE = ""

# ---------------------------------------------------------------------------
# Pure-Python RFC 8032 Ed25519 (zero third-party crypto packages)
# ---------------------------------------------------------------------------
_P = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _ed_xrecover(y: int) -> int:
    xx = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P != 0:
        x = (x * _I) % _P
    if x % 2 != 0:
        x = _P - x
    return x


_BY = (4 * pow(5, _P - 2, _P)) % _P
_BX = _ed_xrecover(_BY)
_B = (_BX % _P, _BY % _P, 1, (_BX * _BY) % _P)


def _ed_add(P1, P2):
    X1, Y1, Z1, T1 = P1
    X2, Y2, Z2, T2 = P2
    A = ((Y1 - X1) * (Y2 - X2)) % _P
    B = ((Y1 + X1) * (Y2 + X2)) % _P
    C = (2 * _D * T1 * T2) % _P
    D = (2 * Z1 * Z2) % _P
    E = (B - A) % _P
    F = (D - C) % _P
    G = (D + C) % _P
    H = (B + A) % _P
    return ((E * F) % _P, (G * H) % _P, (F * G) % _P, (E * H) % _P)


def _ed_scalarmult(P, e: int):
    Q = (0, 1, 1, 0)
    R = P
    while e > 0:
        if e & 1:
            Q = _ed_add(Q, R)
        R = _ed_add(R, R)
        e >>= 1
    return Q


def _ed_encodepoint(P) -> bytes:
    X, Y, Z, _ = P
    zi = pow(Z, _P - 2, _P)
    x = (X * zi) % _P
    y = (Y * zi) % _P
    bits = y | ((x & 1) << 255)
    return bits.to_bytes(32, "little")


def _ed_decodepoint(s: bytes):
    if len(s) != 32:
        raise ValueError("Invalid point length")
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    if y >= _P:
        raise ValueError("y out of range")
    x = _ed_xrecover(y)
    if (x * x * (_D * y * y + 1) - (y * y - 1)) % _P != 0:
        raise ValueError("Point not on curve")
    if x == 0 and sign == 1:
        raise ValueError("Invalid negative zero")
    if (x & 1) != sign:
        x = _P - x
    return (x, y, 1, (x * y) % _P)


def ed25519_public_key(seed32: bytes) -> bytes:
    if len(seed32) != 32:
        raise ValueError("Ed25519 private seed must be 32 bytes")
    h = hashlib.sha512(seed32).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return _ed_encodepoint(_ed_scalarmult(_B, a))


def ed25519_sign(seed32: bytes, message: bytes) -> bytes:
    if len(seed32) != 32:
        raise ValueError("Ed25519 private seed must be 32 bytes")
    h = hashlib.sha512(seed32).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    prefix = h[32:]
    pub = _ed_encodepoint(_ed_scalarmult(_B, a))
    r = int.from_bytes(hashlib.sha512(prefix + message).digest(), "little") % _L
    R = _ed_encodepoint(_ed_scalarmult(_B, r))
    k = int.from_bytes(hashlib.sha512(R + pub + message).digest(), "little") % _L
    S = (r + k * a) % _L
    return R + S.to_bytes(32, "little")


def ed25519_verify(public_key32: bytes, message: bytes, signature64: bytes) -> bool:
    try:
        if len(public_key32) != 32 or len(signature64) != 64:
            return False
        A = _ed_decodepoint(public_key32)
        R_bytes = signature64[:32]
        R = _ed_decodepoint(R_bytes)
        S = int.from_bytes(signature64[32:], "little")
        if S >= _L:
            return False
        k = int.from_bytes(hashlib.sha512(R_bytes + public_key32 + message).digest(), "little") % _L
        lhs = _ed_encodepoint(_ed_scalarmult(_B, S))
        rhs = _ed_encodepoint(_ed_add(R, _ed_scalarmult(A, k)))
        return hmac.compare_digest(lhs, rhs)
    except Exception:
        return False


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64u_decode(text: str) -> bytes:
    pad = "=" * ((4 - len(text) % 4) % 4)
    return base64.urlsafe_b64decode((text + pad).encode("ascii"))


# ---------------------------------------------------------------------------
# Integrity Anchor Verification (Dead Man's Switch)
# ---------------------------------------------------------------------------
def _extract_anchor_from_ast(mod_name: str) -> str | None:
    src_path = Path(__file__).resolve().parent / f"{mod_name}.py"
    if not src_path.is_file():
        return None
    try:
        tree = ast.parse(src_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "_COVENANT_ANCHOR":
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        return node.value.value
    return None


def compute_covenant_digest() -> tuple[str, list[str]]:
    h = hashlib.sha256()
    broken: list[str] = []
    for mod_name in COVENANT_MODULES:
        full_name = f"aeneas.{mod_name}"
        mod = sys.modules.get(full_name)
        if mod is None:
            try:
                mod = importlib.import_module(full_name)
            except Exception:
                mod = None
        anchor = getattr(mod, "_COVENANT_ANCHOR", None) if mod is not None else _extract_anchor_from_ast(mod_name)
        if not isinstance(anchor, str) or not anchor.strip():
            broken.append(mod_name)
            h.update(f"{mod_name}:MISSING\x00".encode("utf-8"))
            continue
        h.update(f"{mod_name}:{anchor}\x00".encode("utf-8"))
    return h.hexdigest(), broken


def verify_covenant_integrity() -> tuple[bool, str, list[str]]:
    live, broken = compute_covenant_digest()
    ok = (not broken) and hmac.compare_digest(live, EXPECTED_COVENANT_SHA256)
    return ok, live, broken


# ---------------------------------------------------------------------------
# Hardware Fingerprinting (Single-Machine Binding: AEN-HW-XXXX-XXXX-XXXX-XXXX)
# ---------------------------------------------------------------------------
def _read_first_line(path: str) -> str:
    try:
        p = Path(path)
        if p.is_file():
            return p.read_text(encoding="utf-8", errors="ignore").strip().splitlines()[0].strip()
    except Exception:
        pass
    return ""


def _windows_machine_guid() -> str:
    if sys.platform != "win32":
        return ""
    try:
        import winreg
        for view in (winreg.KEY_WOW64_64KEY, 0):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0, winreg.KEY_READ | view) as key:
                    val, _ = winreg.QueryValueEx(key, "MachineGuid")
                    if val:
                        return str(val).strip().lower()
            except OSError:
                continue
    except Exception:
        pass
    return ""


def _macos_platform_uuid() -> str:
    if sys.platform != "darwin":
        return ""
    try:
        out = subprocess.check_output(
            ["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
            stderr=subprocess.DEVNULL,
            timeout=3,
            text=True,
        )
        m = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', out)
        if m:
            return m.group(1).strip().lower()
    except Exception:
        pass
    return ""


def machine_id() -> str:
    override = os.getenv("AENEAS_MACHINE_ID_OVERRIDE", "").strip().upper()
    if re.fullmatch(r"AEN-HW-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{4}", override):
        return override

    parts: list[str] = [platform.system().lower(), platform.machine().lower()]
    anchor = (
        _windows_machine_guid()
        or _macos_platform_uuid()
        or _read_first_line("/etc/machine-id")
        or _read_first_line("/var/lib/dbus/machine-id")
        or _read_first_line("/sys/class/dmi/id/product_uuid")
    )
    if anchor:
        parts.append(anchor)
    else:
        parts.append(socket.gethostname().lower())
        parts.append(hex(uuid.getnode()))

    digest = hashlib.sha256(
        ("AENEAS-HW-V1|" + "|".join(parts) + "|" + EXPECTED_COVENANT_SHA256).encode("utf-8")
    ).hexdigest().upper()
    return f"AEN-HW-{digest[0:4]}-{digest[4:8]}-{digest[8:12]}-{digest[12:16]}"


def vendor_public_key_bytes() -> bytes:
    hex_str = os.getenv("AENEAS_VENDOR_PUBLIC_KEY_HEX", DEFAULT_VENDOR_PUBLIC_KEY_HEX).strip()
    return bytes.fromhex(hex_str)


# ---------------------------------------------------------------------------
# Gumroad Product IDs & Verification Config
# ---------------------------------------------------------------------------
def gumroad_max_uses() -> int:
    raw = os.getenv("AENEAS_GUMROAD_MAX_USES", str(GUMROAD_MAX_USES)).strip()
    try:
        return max(1, int(raw))
    except ValueError:
        return GUMROAD_MAX_USES


def gumroad_product_ids() -> dict[str, str]:
    mapping = {k: str(v or "").strip() for k, v in GUMROAD_PRODUCT_IDS.items()}
    single = os.getenv("AENEAS_GUMROAD_PRODUCT_ID", "").strip()
    if single:
        mapping["aeneas_standalone"] = single
    suite = os.getenv("AENEAS_GUMROAD_PRODUCT_ID_SUITE", "").strip()
    if suite:
        mapping["complete_suite"] = suite
    raw_json = os.getenv("AENEAS_GUMROAD_PRODUCT_IDS", "").strip()
    if raw_json:
        try:
            parsed = json.loads(raw_json)
            if isinstance(parsed, dict):
                for k, v in parsed.items():
                    sv = str(v or "").strip()
                    if sv:
                        mapping[str(k).strip()] = sv
        except Exception:
            pass
    return mapping


def purchase_url() -> str:
    return os.getenv("AENEAS_PURCHASE_URL", DEFAULT_PURCHASE_URL).strip() or DEFAULT_PURCHASE_URL


def support_email() -> str:
    return os.getenv("AENEAS_SUPPORT_EMAIL", DEFAULT_SUPPORT_EMAIL).strip() or DEFAULT_SUPPORT_EMAIL


# ---------------------------------------------------------------------------
# Offline Ed25519 Keys (AEN1) & Hardware-Bound Gumroad Receipts (AEN-GUM1)
# ---------------------------------------------------------------------------
def _signing_message(payload_bytes: bytes, covenant_digest: str) -> bytes:
    return b"AENEAS-LIC-V1\x00" + covenant_digest.encode("utf-8") + b"\x00" + payload_bytes


def issue_offline_license(
    private_seed_hex: str,
    target_machine_id: str,
    licensee: str,
    *,
    order_id: str = "",
    edition: str = "aeneas_standalone",
    covenant_digest: str | None = None,
) -> str:
    seed = bytes.fromhex(private_seed_hex.strip())
    mid = target_machine_id.strip().upper()
    if not re.fullmatch(r"AEN-HW-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{4}-[A-F0-9]{4}", mid):
        raise ValueError("Machine ID must look like AEN-HW-XXXX-XXXX-XXXX-XXXX")
    owner = licensee.strip()[:120]
    if not owner:
        raise ValueError("Licensee name is required")
    digest = covenant_digest or EXPECTED_COVENANT_SHA256
    payload = {
        "v": 1,
        "product": "aeneas",
        "type": "perpetual-single-machine",
        "edition": edition,
        "machine_id": mid,
        "licensee": owner,
        "order_id": order_id.strip()[:80],
        "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    payload_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig = ed25519_sign(seed, _signing_message(payload_bytes, digest))
    return f"AEN1.{_b64u_encode(payload_bytes)}.{_b64u_encode(sig)}"


def _gumroad_receipt_secret(live_mid: str, covenant_digest: str, product_id: str, pub: bytes | None = None) -> bytes:
    pub_b = pub if pub is not None else vendor_public_key_bytes()
    return hashlib.sha256(
        b"AENEAS-GUM1-HW-BIND\x00"
        + live_mid.strip().upper().encode("utf-8") + b"\x00"
        + covenant_digest.encode("utf-8") + b"\x00"
        + product_id.strip().encode("utf-8") + b"\x00"
        + pub_b
    ).digest()


def _mint_gumroad_receipt(
    *,
    live_mid: str,
    covenant_digest: str,
    edition: str,
    gumroad_product_id: str,
    gumroad_key: str,
    uses: int,
    licensee: str = "",
    order_id: str = "",
) -> str:
    payload = {
        "v": 1,
        "product": "aeneas",
        "source": "gumroad",
        "machine_id": live_mid.strip().upper(),
        "edition": edition,
        "gumroad_product_id": gumroad_product_id.strip(),
        "gumroad_key_sha256": hashlib.sha256(gumroad_key.strip().encode("utf-8")).hexdigest(),
        "gumroad_uses": int(uses),
        "licensee": licensee.strip(),
        "order_id": order_id.strip(),
        "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    payload_bytes = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    mac = hmac.new(_gumroad_receipt_secret(live_mid, covenant_digest, payload["gumroad_product_id"]), payload_bytes, hashlib.sha256).digest()
    return f"AEN-GUM1.{_b64u_encode(payload_bytes)}.{_b64u_encode(mac)}"


def verify_stored_token(token: str, *, expected_machine_id: str | None = None, public_key_bytes: bytes | None = None) -> dict:
    cov_ok, live_digest, broken = verify_covenant_integrity()
    if not cov_ok:
        return {
            "ok": False,
            "code": "ERR-INTEGRITY-ANCHOR",
            "reason": "Core software integrity anchors were modified.",
            "broken_modules": broken,
            "payload": {},
        }

    raw = str(token or "").strip()
    parts = raw.split(".")
    if len(parts) != 3 or parts[0] not in ("AEN1", "AEN-GUM1"):
        return {"ok": False, "code": "ERR-NO-LICENSE", "reason": "No valid license key activated on this computer.", "payload": {}}

    try:
        payload_bytes = _b64u_decode(parts[1])
        sig_bytes = _b64u_decode(parts[2])
        payload = json.loads(payload_bytes.decode("utf-8"))
    except Exception:
        return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "License key could not be decoded.", "payload": {}}

    if not isinstance(payload, dict) or payload.get("product") != "aeneas" or int(payload.get("v", 0)) != 1:
        return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "License key is not valid for AENEAS.", "payload": {}}

    live_mid = (expected_machine_id or machine_id()).strip().upper()
    lic_mid = str(payload.get("machine_id", "")).strip().upper()
    if not hmac.compare_digest(lic_mid, live_mid):
        return {
            "ok": False,
            "code": "ERR-HW-MISMATCH",
            "reason": f"This license is hardware-locked to {lic_mid}, but this computer is {live_mid}.",
            "payload": payload,
        }

    if parts[0] == "AEN1":
        pub = public_key_bytes if public_key_bytes is not None else vendor_public_key_bytes()
        if not ed25519_verify(pub, _signing_message(payload_bytes, live_digest), sig_bytes):
            return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "Offline license signature is invalid.", "payload": payload}
        return {"ok": True, "code": "OK", "reason": "Valid offline hardware-bound license.", "payload": payload}

    # AEN-GUM1 hardware receipt
    pid = str(payload.get("gumroad_product_id", "")).strip()
    if not pid:
        return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "Gumroad receipt missing product ID.", "payload": payload}
    expected_mac = hmac.new(_gumroad_receipt_secret(live_mid, live_digest, pid, public_key_bytes), payload_bytes, hashlib.sha256).digest()
    if not hmac.compare_digest(sig_bytes, expected_mac):
        return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "Stored Gumroad hardware receipt was altered.", "payload": payload}
    return {"ok": True, "code": "OK", "reason": "Valid offline hardware-bound Gumroad license.", "payload": payload}


def _post_gumroad_verify(product_id: str, license_key: str, *, increment_uses_count: bool, timeout: float = 12.0) -> tuple[int, dict]:
    url = os.getenv("AENEAS_GUMROAD_VERIFY_URL", GUMROAD_VERIFY_URL).strip() or GUMROAD_VERIFY_URL
    if not url.startswith("https://"):
        raise ValueError("Gumroad verify URL must use HTTPS.")
    form = urlencode({
        "product_id": product_id,
        "license_key": license_key,
        "increment_uses_count": "true" if increment_uses_count else "false",
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=form,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "User-Agent": "AENEAS/1.0.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return int(getattr(resp, "status", 200)), json.loads(raw or "{}")
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8", errors="replace") or "{}")
        except Exception:
            body = {}
        return int(exc.code), body


def verify_and_activate_key(
    raw_key: str,
    license_file: Path,
    *,
    expected_machine_id: str | None = None,
    post_fn=None,
    public_key_bytes: bytes | None = None,
) -> dict:
    """Activate either an offline AEN1... key OR a Gumroad license key (2-phase verify -> bind to hardware)."""
    cov_ok, live_digest, broken = verify_covenant_integrity()
    if not cov_ok:
        return {"ok": False, "code": "ERR-INTEGRITY-ANCHOR", "reason": "Core software integrity anchors are missing or modified.", "broken_modules": broken}

    clean = str(raw_key or "").strip()
    if not clean or len(clean) < 8 or len(clean) > 2048:
        return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "Please paste a valid Gumroad license key or AEN1 offline key."}

    live_mid = (expected_machine_id or machine_id()).strip().upper()

    # Path A: Direct offline signed AEN1 key
    if clean.startswith("AEN1."):
        res = verify_stored_token(clean, expected_machine_id=live_mid, public_key_bytes=public_key_bytes)
        if not res["ok"]:
            return res
        _write_secret_file(license_file, clean)
        return {"ok": True, "code": "OK", "reason": "Offline hardware-bound license activated!", "payload": res["payload"]}

    # Path B: Gumroad license key (2-phase probe -> commit)
    if any(ord(ch) < 33 for ch in clean):
        return {"ok": False, "code": "ERR-LICENSE-FORGED", "reason": "Gumroad license key format is invalid."}

    product_map = {k: v for k, v in gumroad_product_ids().items() if v}
    if not product_map:
        return {
            "ok": False,
            "code": "ERR-GUMROAD-UNCONFIGURED",
            "reason": "No Gumroad Product ID is configured in this build yet. Set GUMROAD_PRODUCT_IDS in aeneas/license_guard.py (or AENEAS_GUMROAD_PRODUCT_ID env var).",
        }

    poster = post_fn or _post_gumroad_verify
    max_uses = gumroad_max_uses()
    matched = None
    saw_network_error = False

    # Step 1: Probe with increment_uses_count=False (never burns a use on wrong product or over-cap key)
    for edition, pid in product_map.items():
        try:
            status, body = poster(pid, clean, increment_uses_count=False)
        except Exception:
            saw_network_error = True
            continue
        if status == 200 and body.get("success") is True:
            matched = (edition, pid, body)
            break

    if matched is None:
        if saw_network_error:
            return {
                "ok": False,
                "code": "ERR-GUMROAD-NETWORK",
                "reason": "Could not reach Gumroad to verify your license key. Connect to the internet once for activation; after that AENEAS runs offline forever.",
            }
        return {"ok": False, "code": "ERR-GUMROAD-INVALID", "reason": "Gumroad did not recognize that license key for AENEAS."}

    edition, pid, probe_body = matched
    purchase = probe_body.get("purchase") if isinstance(probe_body.get("purchase"), dict) else {}
    if (
        purchase.get("refunded")
        or purchase.get("chargebacked")
        or purchase.get("disputed")
        or purchase.get("subscription_ended_at")
        or purchase.get("subscription_failed_at")
    ):
        return {"ok": False, "code": "ERR-GUMROAD-REVOKED", "reason": "This Gumroad purchase was refunded, disputed, or cancelled."}

    uses_before = int(probe_body.get("uses", 0) or 0)
    if uses_before >= max_uses:
        return {
            "ok": False,
            "code": "ERR-GUMROAD-USES-EXCEEDED",
            "reason": f"This Gumroad key already reached its {uses_before}/{max_uses} device limit. Email {support_email()} for a hardware transfer.",
        }

    # Step 2: Commit activation count once on the verified product_id
    try:
        c_status, c_body = poster(pid, clean, increment_uses_count=True)
    except Exception:
        return {"ok": False, "code": "ERR-GUMROAD-NETWORK", "reason": "Lost internet connection while completing activation. Please try again."}

    if c_status != 200 or c_body.get("success") is not True:
        return {"ok": False, "code": "ERR-GUMROAD-INVALID", "reason": "Gumroad rejected activation commit. Please try again."}

    c_purchase = c_body.get("purchase") if isinstance(c_body.get("purchase"), dict) else purchase
    licensee = str(c_purchase.get("full_name") or c_purchase.get("email") or "Gumroad Customer").strip()
    order_id = str(c_purchase.get("order_number") or c_purchase.get("id") or "").strip()
    uses_after = int(c_body.get("uses", uses_before + 1) or (uses_before + 1))

    receipt = _mint_gumroad_receipt(
        live_mid=live_mid,
        covenant_digest=live_digest,
        edition=edition,
        gumroad_product_id=pid,
        gumroad_key=clean,
        uses=uses_after,
        licensee=licensee,
        order_id=order_id,
    )
    _write_secret_file(license_file, receipt)
    verified = verify_stored_token(receipt, expected_machine_id=live_mid, public_key_bytes=public_key_bytes)
    return {
        "ok": True,
        "code": "OK",
        "reason": "Gumroad license verified and hardware-bound to this computer! AENEAS now runs offline forever.",
        "payload": verified.get("payload", {}),
    }


def _write_secret_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text.strip() + "\n", encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, path)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def check_runtime_guard(license_file: Path, *, expected_machine_id: str | None = None, public_key_bytes: bytes | None = None) -> dict:
    cov_ok, live_digest, broken = verify_covenant_integrity()
    mid = (expected_machine_id or machine_id()).strip().upper()
    configured_pids = {k: v for k, v in gumroad_product_ids().items() if v}

    if not cov_ok:
        return {
            "ok": False,
            "code": "ERR-INTEGRITY-ANCHOR",
            "reason": "Core software integrity anchors are missing or modified.",
            "machine_id": mid,
            "covenant_ok": False,
            "covenant_digest": live_digest[:16],
            "gumroad_configured": bool(configured_pids),
            "purchase_url": purchase_url(),
            "support_email": support_email(),
            "license_price": DEFAULT_LICENSE_PRICE,
            "license": {},
        }

    if os.getenv("AENEAS_DEV_UNLOCK", "").strip() == "1":
        return {
            "ok": True,
            "code": "OK",
            "reason": "Development unlock active.",
            "machine_id": mid,
            "covenant_ok": True,
            "covenant_digest": live_digest[:16],
            "gumroad_configured": bool(configured_pids),
            "purchase_url": purchase_url(),
            "support_email": support_email(),
            "license_price": DEFAULT_LICENSE_PRICE,
            "license": {"licensee": "Developer Mode", "edition": "aeneas_standalone", "source": "dev"},
        }

    if not license_file.is_file():
        return {
            "ok": False,
            "code": "ERR-NO-LICENSE",
            "reason": "Activate AENEAS with your Gumroad license key to unlock inbox syncing and sorting.",
            "machine_id": mid,
            "covenant_ok": True,
            "covenant_digest": live_digest[:16],
            "gumroad_configured": bool(configured_pids),
            "purchase_url": purchase_url(),
            "support_email": support_email(),
            "license_price": DEFAULT_LICENSE_PRICE,
            "license": {},
        }

    token = license_file.read_text(encoding="utf-8", errors="ignore").strip()
    res = verify_stored_token(token, expected_machine_id=mid, public_key_bytes=public_key_bytes)
    return {
        "ok": res["ok"],
        "code": res["code"],
        "reason": res["reason"],
        "machine_id": mid,
        "covenant_ok": True,
        "covenant_digest": live_digest[:16],
        "gumroad_configured": bool(configured_pids),
        "purchase_url": purchase_url(),
        "support_email": support_email(),
        "license_price": DEFAULT_LICENSE_PRICE,
        "license": res.get("payload", {}),
    }
