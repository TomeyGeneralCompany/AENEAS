#!/usr/bin/env python3
"""Owner tool for generating AENEAS Ed25519 vendor keys and issuing offline hardware-bound AEN1 licenses."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from aeneas.license_guard import ed25519_public_key, issue_offline_license, machine_id


def main() -> int:
    p = argparse.ArgumentParser(description="AENEAS Owner License Key Tool")
    p.add_argument("--init-keys", action="store_true", help="Generate a fresh Ed25519 private seed + public key hex")
    p.add_argument("--machine-id", help="Target customer Machine ID (AEN-HW-XXXX-XXXX-XXXX-XXXX)")
    p.add_argument("--licensee", help="Customer name or email")
    p.add_argument("--order-id", default="", help="Optional order number")
    p.add_argument("--seed-hex", default=os.getenv("AENEAS_VENDOR_PRIVATE_SEED_HEX", ""), help="32-byte private seed hex (keep secret!)")
    p.add_argument("--show-machine-id", action="store_true", help="Print this computer's Machine ID")
    args = p.parse_args()

    if args.show_machine_id:
        print(machine_id())
        return 0

    if args.init_keys:
        seed = secrets.token_bytes(32)
        pub = ed25519_public_key(seed)
        print("PRIVATE SEED HEX (KEEP SECRET — NEVER COMMIT TO GIT):")
        print(seed.hex())
        print("\nPUBLIC KEY HEX (PASTE INTO aeneas/license_guard.py -> DEFAULT_VENDOR_PUBLIC_KEY_HEX):")
        print(pub.hex())
        return 0

    if args.machine_id and args.licensee:
        if not args.seed_hex:
            print("Error: pass --seed-hex or set AENEAS_VENDOR_PRIVATE_SEED_HEX", file=sys.stderr)
            return 1
        key = issue_offline_license(args.seed_hex, args.machine_id, args.licensee, order_id=args.order_id)
        print(key)
        return 0

    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
