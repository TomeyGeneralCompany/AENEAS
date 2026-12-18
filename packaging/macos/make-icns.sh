#!/usr/bin/env bash
set -euo pipefail

# Build a multi-resolution Retina AENEAS.icns icon from aeneas/brand/aeneas.png on macOS.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
SRC_PNG="${1:-$ROOT_DIR/aeneas/brand/aeneas.png}"
OUT_ICNS="${2:-$SCRIPT_DIR/AENEAS.icns}"

if [[ ! -f "$SRC_PNG" ]]; then
  echo "Source icon not found: $SRC_PNG" >&2
  exit 1
fi

if ! command -v sips >/dev/null 2>&1 || ! command -v iconutil >/dev/null 2>&1; then
  echo "Note: sips/iconutil require macOS; skipping .icns generation on $(uname -s)."
  exit 0
fi

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
ICONSET="$WORK_DIR/AENEAS.iconset"
mkdir -p "$ICONSET"

for sz in 16 32 128 256 512; do
  dbl=$((sz * 2))
  sips -z "$sz" "$sz" "$SRC_PNG" --out "$ICONSET/icon_${sz}x${sz}.png" >/dev/null
  sips -z "$dbl" "$dbl" "$SRC_PNG" --out "$ICONSET/icon_${sz}x${sz}@2x.png" >/dev/null
done

iconutil -c icns "$ICONSET" -o "$OUT_ICNS"
echo "Generated $OUT_ICNS"
