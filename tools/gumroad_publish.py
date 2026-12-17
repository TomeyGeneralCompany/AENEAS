#!/usr/bin/env python3
"""Create the AENEAS Gumroad product (via OAuth access token) and/or wire a Gumroad Product ID across Desktop, Android, and KaiOS.

Usage:
  # Option A: Already created the product on gumroad.com/products — paste its product_id:
  python3 tools/gumroad_publish.py --product-id YOUR_PRODUCT_ID

  # Option B: Create draft listing via Gumroad API v2 + auto-wire returned product_id:
  GUMROAD_ACCESS_TOKEN=... python3 tools/gumroad_publish.py --create --price-dollars 40
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlencode
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent

LISTING_NAME = "AENEAS — Automated Email Navigation, Extraction And Sorting"
LISTING_DESCRIPTION = (
    "AENEAS is a private, local-first email organizer built by Tomey General Company, LLC. "
    "Connect Gmail, Yahoo, Outlook, GMX, or iCloud in 3 simple guided steps with built-in App Password helper links, "
    "then automatically sort your inbox into custom keyword buckets with unread badges and one-click refresh. "
    "No subscriptions, no cloud tracking, and works offline forever after a one-time license activation (up to 2 devices). "
    "Includes installers for Windows, macOS, Linux, ChromeOS, Android, and KaiOS."
)


def create_gumroad_product(access_token: str, *, price_dollars: int = 40, draft: bool = True) -> dict:
    payload = urlencode({
        "name": LISTING_NAME,
        "price": str(int(price_dollars) * 100),
        "description": LISTING_DESCRIPTION,
        "custom_permalink": "aeneas",
        "draft": "true" if draft else "false",
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.gumroad.com/v2/products",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"Gumroad HTTP {err.code}: {body}") from err

    if not data.get("success"):
        raise RuntimeError(f"Gumroad rejected product creation: {data.get('message') or data}")
    return data.get("product") or data


def wire_product_id(product_id: str, *, suite_id: str | None = None) -> list[str]:
    pid = product_id.strip()
    if not pid:
        raise ValueError("product_id cannot be empty.")

    updated: list[str] = []

    # 1. Desktop (aeneas/license_guard.py)
    lg = ROOT / "aeneas/license_guard.py"
    txt = lg.read_text(encoding="utf-8")
    txt_new, n = re.subn(
        r'("aeneas_standalone"\s*:\s*)"[^"]*"',
        rf'\1"{pid}"',
        txt,
        count=1,
    )
    if n != 1:
        raise RuntimeError("Could not locate aeneas_standalone slot in aeneas/license_guard.py")
    if suite_id is not None:
        txt_new = re.sub(r'("complete_suite"\s*:\s*)"[^"]*"', rf'\1"{suite_id.strip()}"', txt_new, count=1)
    lg.write_text(txt_new, encoding="utf-8")
    updated.append(str(lg.relative_to(ROOT)))

    # 2. Android (LicenseGuard.kt)
    kt = ROOT / "packaging/android/app/src/main/java/com/tomeygeneral/aeneas/LicenseGuard.kt"
    txt = kt.read_text(encoding="utf-8")
    txt_new, n = re.subn(
        r'("aeneas_standalone"\s+to\s+)"[^"]*"',
        rf'\1"{pid}"',
        txt,
        count=1,
    )
    if n != 1:
        raise RuntimeError("Could not locate aeneas_standalone slot in LicenseGuard.kt")
    if suite_id is not None:
        txt_new = re.sub(r'("complete_suite"\s+to\s+)"[^"]*"', rf'\1"{suite_id.strip()}"', txt_new, count=1)
    kt.write_text(txt_new, encoding="utf-8")
    updated.append(str(kt.relative_to(ROOT)))

    # 3. KaiOS (license-guard.js)
    js = ROOT / "packaging/kaios/license-guard.js"
    txt = js.read_text(encoding="utf-8")
    txt_new, n = re.subn(
        r'(aeneas_standalone\s*:\s*)"[^"]*"',
        rf'\1"{pid}"',
        txt,
        count=1,
    )
    if n != 1:
        raise RuntimeError("Could not locate aeneas_standalone slot in license-guard.js")
    if suite_id is not None:
        txt_new = re.sub(r'(complete_suite\s*:\s*)"[^"]*"', rf'\1"{suite_id.strip()}"', txt_new, count=1)
    js.write_text(txt_new, encoding="utf-8")
    updated.append(str(js.relative_to(ROOT)))

    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description="Create and/or wire AENEAS Gumroad Product ID across all platforms.")
    parser.add_argument("--product-id", default="", help="Existing Gumroad product_id to wire into Desktop, Android, and KaiOS.")
    parser.add_argument("--suite-id", default=None, help="Optional Complete Suite Gumroad product_id override.")
    parser.add_argument("--create", action="store_true", help="Create the AENEAS listing via Gumroad API v2 using GUMROAD_ACCESS_TOKEN.")
    parser.add_argument("--price-dollars", type=int, default=40, help="Price in whole USD dollars when using --create (default: 40).")
    parser.add_argument("--publish", action="store_true", help="Create published immediately instead of draft.")
    args = parser.parse_args()

    pid = args.product_id.strip()
    if args.create:
        token = os.getenv("GUMROAD_ACCESS_TOKEN", "").strip()
        if not token:
            print("ERROR: Set GUMROAD_ACCESS_TOKEN in your environment first.", file=sys.stderr)
            return 1
        product = create_gumroad_product(token, price_dollars=args.price_dollars, draft=not args.publish)
        pid = str(product.get("id") or "").strip()
        print(f"Created Gumroad listing: {product.get('name')} | URL: {product.get('short_url')} | product_id: {pid}")

    if not pid:
        parser.print_help()
        return 1

    files = wire_product_id(pid, suite_id=args.suite_id)
    print(f"Wired AENEAS product_id '{pid}' into:")
    for f in files:
        print(f"  - {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
