#!/usr/bin/env bash
set -euo pipefail

# Native ChromeOS (Crostini) wrapper launcher for AENEAS (com.tomeygeneral.aeneas).
# Starts a single-instance local AENEAS daemon on 127.0.0.1:8785 and opens it in ChromeOS.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${AENEAS_PORT:-8785}"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
export AENEAS_DATA_DIR="${AENEAS_DATA_DIR:-$XDG_DATA_HOME/aeneas}"
mkdir -p "$AENEAS_DATA_DIR"

DESKTOP_ENTRY=""
for cand in \
  "/opt/aeneas/aeneas_desktop.py" \
  "$SCRIPT_DIR/aeneas_desktop.py" \
  "$SCRIPT_DIR/../aeneas_desktop.py"; do
  if [[ -f "$cand" ]]; then
    DESKTOP_ENTRY="$cand"
    break
  fi
done

if [[ -z "$DESKTOP_ENTRY" ]]; then
  echo "AENEAS ChromeOS error: could not locate aeneas_desktop.py" >&2
  exit 1
fi

URL="http://127.0.0.1:${PORT}/"

open_in_chromeos() {
  local target="$1"
  # Prefer ChromeOS Crostini host browser bridge (garcon-url-handler)
  if command -v garcon-url-handler >/dev/null 2>&1; then
    nohup garcon-url-handler "$target" >/dev/null 2>&1 &
    return 0
  fi
  for browser in google-chrome chromium chromium-browser; do
    if command -v "$browser" >/dev/null 2>&1; then
      nohup "$browser" --app="$target" --class=aeneas-chromeos >/dev/null 2>&1 &
      return 0
    fi
  done
  if command -v xdg-open >/dev/null 2>&1; then
    nohup xdg-open "$target" >/dev/null 2>&1 &
    return 0
  fi
  return 1
}

check_health() {
  python3 -c 'import json, sys, urllib.request; port=int(sys.argv[1]); r=urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=0.6); assert r.status==200 and json.loads(r.read().decode()).get("app")=="aeneas"' "$PORT" >/dev/null 2>&1
}

# Check if already running; if so, immediately reopen window
if check_health; then
  open_in_chromeos "$URL" || true
  exit 0
fi

# Launch AENEAS background daemon cleanly and wait for localhost health check
LOG_FILE="$AENEAS_DATA_DIR/aeneas-chromeos.log"
nohup python3 "$DESKTOP_ENTRY" --platform chromeos --port "$PORT" --no-browser "$@" >>"$LOG_FILE" 2>&1 &

for _ in $(seq 1 30); do
  if check_health; then
    break
  fi
  sleep 0.2
done

open_in_chromeos "$URL" || true
