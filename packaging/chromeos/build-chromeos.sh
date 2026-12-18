#!/usr/bin/env bash
set -euo pipefail

# Build ChromeOS packages for AENEAS:
#   1. Crostini .deb package     (artifacts/AENEAS-ChromeOS-v1.0.0-<arch>.deb)
#   2. Standalone PWA zip shell  (artifacts/AENEAS-ChromeOS-PWA-v1.0.0.zip)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

VERSION="$(python3 -c 'import aeneas; print(aeneas.__version__)')"
ARCH="${AENEAS_CHROMEOS_ARCH:-$(dpkg --print-architecture 2>/dev/null || echo amd64)}"
mkdir -p artifacts build

# --- 1. ChromeOS Crostini .deb ---
STAGE="build/chromeos-deb-stage"
rm -rf "$STAGE"
mkdir -p \
  "$STAGE/DEBIAN" \
  "$STAGE/opt/aeneas" \
  "$STAGE/usr/local/bin" \
  "$STAGE/usr/share/applications" \
  "$STAGE/usr/share/icons/hicolor/256x256/apps" \
  "$STAGE/usr/share/pixmaps"

cp -r aeneas packaging/aeneas_desktop.py "$STAGE/opt/aeneas/"
install -m 755 packaging/chromeos/aeneas-chromeos-launcher.sh "$STAGE/usr/local/bin/aeneas-chromeos"
ln -sf /usr/local/bin/aeneas-chromeos "$STAGE/usr/local/bin/aeneas"
install -m 644 aeneas/brand/aeneas.png "$STAGE/usr/share/icons/hicolor/256x256/apps/com.tomeygeneral.aeneas.png"
install -m 644 aeneas/brand/aeneas.png "$STAGE/usr/share/pixmaps/com.tomeygeneral.aeneas.png"
install -m 644 packaging/chromeos/com.tomeygeneral.aeneas.chromeos.desktop "$STAGE/usr/share/applications/com.tomeygeneral.aeneas.desktop"

cat > "$STAGE/DEBIAN/control" <<CTL
Package: aeneas-chromeos
Version: ${VERSION}
Section: mail
Priority: optional
Architecture: ${ARCH}
Depends: python3 (>= 3.10)
Conflicts: aeneas
Replaces: aeneas
Provides: aeneas
Maintainer: Tomey General Company, LLC <tomeygeneral@gmail.com>
Homepage: https://github.com/TomeyGeneralCompany/AENEAS
Description: AENEAS for ChromeOS — Automated Email Navigation, Extraction And Sorting
 Chromebook-native wrapper for AENEAS with Crostini shelf integration,
 garcon-url-handler window bridge, and standalone PWA support.
CTL

cat > "$STAGE/DEBIAN/postinst" <<'POST'
#!/usr/bin/env bash
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database -q /usr/share/applications || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
fi
POST
chmod 755 "$STAGE/DEBIAN/postinst"

if command -v dpkg-deb >/dev/null 2>&1; then
  DEB_OUT="artifacts/AENEAS-ChromeOS-v${VERSION}-${ARCH}.deb"
  dpkg-deb --build "$STAGE" "$DEB_OUT"
  echo "Built $DEB_OUT"
else
  echo "Note: dpkg-deb not installed; skipped ChromeOS .deb creation"
fi

# --- 2. ChromeOS Standalone PWA Asset Bundle ---
PWA_STAGE="build/chromeos-pwa-stage"
rm -rf "$PWA_STAGE"
mkdir -p "$PWA_STAGE/brand"
cp packaging/chromeos/manifest.webmanifest "$PWA_STAGE/manifest.webmanifest"
cp packaging/chromeos/sw.js "$PWA_STAGE/sw.js"
cp packaging/chromeos/README.md "$PWA_STAGE/README.md"
cp aeneas/brand/aeneas.png aeneas/brand/tomey.png aeneas/brand/tomey-seal.png aeneas/brand/aeneas.ico "$PWA_STAGE/brand/"

PWA_ZIP="artifacts/AENEAS-ChromeOS-PWA-v${VERSION}.zip"
python3 -c '
import sys, zipfile
from pathlib import Path
src, dest = Path(sys.argv[1]), Path(sys.argv[2])
dest.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(src.rglob("*")):
        if f.is_file():
            zf.write(f, f.relative_to(src).as_posix())
' "$PWA_STAGE" "$PWA_ZIP"
echo "Built $PWA_ZIP"
