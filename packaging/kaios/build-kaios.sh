#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../../artifacts

python3 - <<'EOF'
import zipfile
from pathlib import Path

root = Path(".")
artifacts = Path("../../artifacts")
common_files = [
    "index.html",
    "app.css",
    "app.js",
    "rules-engine.js",
    "imap-client.js",
    "license-guard.js",
    "icons/icon_56.png",
    "icons/icon_112.png",
    "icons/icon_128.png",
    "icons/icon_512.png",
]

z25 = artifacts / "AENEAS-KaiOS-v2.5.zip"
with zipfile.ZipFile(z25, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write(root / "manifest.webapp", "manifest.webapp")
    for f in common_files:
        zf.write(root / f, f)

z30 = artifacts / "AENEAS-KaiOS-v3.0.zip"
with zipfile.ZipFile(z30, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write(root / "manifest.webmanifest", "manifest.webmanifest")
    for f in common_files:
        zf.write(root / f, f)

print(f"Built {z25} ({z25.stat().st_size} bytes)")
print(f"Built {z30} ({z30.stat().st_size} bytes)")
EOF
