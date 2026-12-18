#!/usr/bin/env bash
set -euo pipefail

# One-command Chromebook Crostini installer for AENEAS.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

"$SCRIPT_DIR/build-chromeos.sh"
ARCH="$(dpkg --print-architecture 2>/dev/null || echo amd64)"
VERSION="$(python3 -c 'import aeneas; print(aeneas.__version__)')"
DEB="artifacts/AENEAS-ChromeOS-v${VERSION}-${ARCH}.deb"

if [[ -f "$DEB" ]]; then
  echo "Installing $DEB into ChromeOS Linux environment..."
  sudo apt-get update -qq || true
  sudo apt-get install -y "$ROOT_DIR/$DEB"
  echo "Done! Open AENEAS from your Chromebook Launcher -> Linux apps -> AENEAS."
else
  echo "Built ChromeOS bundle in artifacts/. Copy the .deb to ChromeOS Files and right-click -> Install with Linux."
fi
