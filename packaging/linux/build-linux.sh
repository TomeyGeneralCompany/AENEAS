#!/usr/bin/env bash
set -euo pipefail

# Build Linux distribution packages for AENEAS:
#   1. Debian/Ubuntu .deb      (artifacts/AENEAS-Linux-v1.0.0-<arch>.deb)
#   2. Portable Linux .tar.gz  (artifacts/AENEAS-Linux-v1.0.0-<arch>.tar.gz)
#   3. AppImage                (artifacts/AENEAS-Linux-v1.0.0-<arch>.AppImage, when appimagetool is available)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

VERSION="$(python3 -c 'import aeneas; print(aeneas.__version__)')"
ARCH="$(dpkg --print-architecture 2>/dev/null || uname -m)"
mkdir -p artifacts build

# --- 1. Debian / Ubuntu .deb package ---
DEB_STAGE="build/linux-deb-stage"
rm -rf "$DEB_STAGE"
mkdir -p \
  "$DEB_STAGE/DEBIAN" \
  "$DEB_STAGE/opt/aeneas" \
  "$DEB_STAGE/usr/local/bin" \
  "$DEB_STAGE/usr/share/applications" \
  "$DEB_STAGE/usr/share/metainfo" \
  "$DEB_STAGE/usr/share/icons/hicolor/256x256/apps" \
  "$DEB_STAGE/usr/share/pixmaps" \
  "$DEB_STAGE/usr/lib/systemd/user"

cp -r aeneas packaging/aeneas_desktop.py "$DEB_STAGE/opt/aeneas/"
install -m 755 packaging/linux/aeneas-linux-launcher.sh "$DEB_STAGE/usr/local/bin/aeneas"
install -m 644 aeneas/brand/aeneas.png "$DEB_STAGE/usr/share/icons/hicolor/256x256/apps/com.tomeygeneral.aeneas.png"
install -m 644 aeneas/brand/aeneas.png "$DEB_STAGE/usr/share/pixmaps/com.tomeygeneral.aeneas.png"
install -m 644 aeneas/brand/aeneas.png "$DEB_STAGE/usr/share/pixmaps/aeneas.png"
install -m 644 packaging/linux/com.tomeygeneral.aeneas.desktop "$DEB_STAGE/usr/share/applications/com.tomeygeneral.aeneas.desktop"
install -m 644 packaging/linux/com.tomeygeneral.aeneas.metainfo.xml "$DEB_STAGE/usr/share/metainfo/com.tomeygeneral.aeneas.metainfo.xml"
install -m 644 packaging/linux/aeneas.service "$DEB_STAGE/usr/lib/systemd/user/aeneas.service"

cat > "$DEB_STAGE/DEBIAN/control" <<CTL
Package: aeneas
Version: ${VERSION}
Section: mail
Priority: optional
Architecture: ${ARCH}
Depends: python3 (>= 3.10)
Recommends: xdg-utils
Maintainer: Tomey General Company, LLC <tomeygeneral@gmail.com>
Homepage: https://github.com/TomeyGeneralCompany/AENEAS
Description: AENEAS — Automated Email Navigation, Extraction And Sorting
 Standalone local-first IMAP inbox organizer with guided 3-step setup,
 custom keyword buckets, unread badges, and offline perpetual licensing.
CTL

cat > "$DEB_STAGE/DEBIAN/postinst" <<'POST'
#!/usr/bin/env bash
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database -q /usr/share/applications || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true
fi
POST
chmod 755 "$DEB_STAGE/DEBIAN/postinst"

cat > "$DEB_STAGE/DEBIAN/postrm" <<'POSTRM'
#!/usr/bin/env bash
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database -q /usr/share/applications || true
fi
POSTRM
chmod 755 "$DEB_STAGE/DEBIAN/postrm"

if command -v dpkg-deb >/dev/null 2>&1; then
  DEB_OUT="artifacts/AENEAS-Linux-v${VERSION}-${ARCH}.deb"
  dpkg-deb --build "$DEB_STAGE" "$DEB_OUT"
  # Also write legacy filename alias for compatibility
  cp "$DEB_OUT" "artifacts/AENEAS-v${VERSION}-${ARCH}.deb"
  echo "Built $DEB_OUT"
else
  echo "Note: dpkg-deb not installed; skipped .deb creation"
fi

# --- 2. Universal AppDir + Portable Tarball + Optional AppImage ---
APPDIR="build/AENEAS.AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" "$APPDIR/usr/share/metainfo" "$APPDIR/usr/share/icons/hicolor/256x256/apps"
cp -r aeneas packaging/aeneas_desktop.py "$APPDIR/usr/bin/"
install -m 755 packaging/linux/aeneas-linux-launcher.sh "$APPDIR/usr/bin/aeneas-linux-launcher.sh"
install -m 644 aeneas/brand/aeneas.png "$APPDIR/com.tomeygeneral.aeneas.png"
install -m 644 aeneas/brand/aeneas.png "$APPDIR/.DirIcon"
install -m 644 aeneas/brand/aeneas.png "$APPDIR/usr/share/icons/hicolor/256x256/apps/com.tomeygeneral.aeneas.png"
sed 's|^Exec=.*|Exec=aeneas-linux-launcher.sh %u|' packaging/linux/com.tomeygeneral.aeneas.desktop > "$APPDIR/com.tomeygeneral.aeneas.desktop"
cp "$APPDIR/com.tomeygeneral.aeneas.desktop" "$APPDIR/usr/share/applications/com.tomeygeneral.aeneas.desktop"
install -m 644 packaging/linux/com.tomeygeneral.aeneas.metainfo.xml "$APPDIR/usr/share/metainfo/com.tomeygeneral.aeneas.metainfo.xml"

cat > "$APPDIR/AppRun" <<'APPRUN'
#!/usr/bin/env bash
set -euo pipefail
HERE="$(dirname "$(readlink -f "${0}")")"
exec "$HERE/usr/bin/aeneas-linux-launcher.sh" "$@"
APPRUN
chmod 755 "$APPDIR/AppRun"

TAR_OUT="artifacts/AENEAS-Linux-v${VERSION}-${ARCH}.tar.gz"
tar -czf "$TAR_OUT" -C build AENEAS.AppDir
echo "Built $TAR_OUT"

if command -v appimagetool >/dev/null 2>&1; then
  APPIMAGE_OUT="artifacts/AENEAS-Linux-v${VERSION}-${ARCH}.AppImage"
  ARCH="$(uname -m)" appimagetool "$APPDIR" "$APPIMAGE_OUT"
  echo "Built $APPIMAGE_OUT"
fi
