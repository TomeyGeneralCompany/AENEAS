#!/usr/bin/env bash
set -euo pipefail

# Native macOS wrapper launcher for AENEAS (works inside AENEAS.app/Contents/MacOS or from repo).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "${AENEAS_DATA_DIR:-}" ]]; then
  if [[ -d "$HOME/.local/share/aeneas" ]]; then
    export AENEAS_DATA_DIR="$HOME/.local/share/aeneas"
  else
    export AENEAS_DATA_DIR="$HOME/Library/Application Support/AENEAS"
  fi
fi
mkdir -p "$AENEAS_DATA_DIR"

for cand in \
  "$SCRIPT_DIR/../Resources/aeneas_desktop.py" \
  "$SCRIPT_DIR/../aeneas_desktop.py" \
  "$SCRIPT_DIR/aeneas_desktop.py"; do
  if [[ -f "$cand" ]]; then
    exec python3 "$cand" --platform macos --data-dir "$AENEAS_DATA_DIR" "$@"
  fi
done

echo "AENEAS macOS error: could not locate aeneas_desktop.py" >&2
exit 1
