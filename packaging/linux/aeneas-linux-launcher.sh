#!/usr/bin/env bash
set -euo pipefail

# Native Linux desktop wrapper launcher for AENEAS (com.tomeygeneral.aeneas).
# Works from /opt/aeneas (.deb), AppImage ($APPDIR), Flatpak (/app), portable tarball, or repo checkout.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
export AENEAS_DATA_DIR="${AENEAS_DATA_DIR:-$XDG_DATA_HOME/aeneas}"
mkdir -p "$AENEAS_DATA_DIR"

# Prefer PyInstaller standalone binary if bundled alongside this launcher
for bin_cand in \
  "$SCRIPT_DIR/AENEAS" \
  "$SCRIPT_DIR/bin/AENEAS" \
  "/opt/aeneas/AENEAS" \
  "/app/bin/AENEAS"; do
  if [[ -x "$bin_cand" && ! -d "$bin_cand" ]]; then
    exec "$bin_cand" "$@"
  fi
done

# Locate aeneas_desktop.py across installed and source layouts
DESKTOP_ENTRY=""
for py_cand in \
  "$SCRIPT_DIR/aeneas_desktop.py" \
  "$SCRIPT_DIR/../aeneas_desktop.py" \
  "/opt/aeneas/aeneas_desktop.py" \
  "/app/share/aeneas/aeneas_desktop.py"; do
  if [[ -f "$py_cand" ]]; then
    DESKTOP_ENTRY="$py_cand"
    break
  fi
done

if [[ -z "$DESKTOP_ENTRY" ]]; then
  echo "AENEAS error: could not locate aeneas_desktop.py" >&2
  exit 1
fi

PYTHON_BIN="${AENEAS_PYTHON:-python3}"
exec "$PYTHON_BIN" "$DESKTOP_ENTRY" --platform linux "$@"
