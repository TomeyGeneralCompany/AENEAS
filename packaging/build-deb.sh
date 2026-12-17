#!/usr/bin/env bash
set -euo pipefail

VERSION="1.0.0"
ARCH="$(dpkg --print-architecture 2>/dev/null || echo amd64)"
STAGE="build/deb-stage"

rm -rf "$STAGE"
mkdir -p "$STAGE/DEBIAN" "$STAGE/opt/aeneas" "$STAGE/usr/local/bin" "$STAGE/usr/share/applications" "$STAGE/usr/share/pixmaps" artifacts

cp -r aeneas packaging/aeneas_desktop.py "$STAGE/opt/aeneas/"
cp aeneas/brand/aeneas.png "$STAGE/usr/share/pixmaps/aeneas.png"

cat > "$STAGE/usr/local/bin/aeneas" <<'BIN'
#!/usr/bin/env bash
exec python3 /opt/aeneas/aeneas_desktop.py "$@"
BIN
chmod +x "$STAGE/usr/local/bin/aeneas"

cat > "$STAGE/usr/share/applications/aeneas.desktop" <<'DESK'
[Desktop Entry]
Name=AENEAS
Comment=Automated Email Navigation, Extraction And Sorting
Exec=/usr/local/bin/aeneas
Icon=/usr/share/pixmaps/aeneas.png
Terminal=false
Type=Application
Categories=Network;Email;Office;
DESK

cat > "$STAGE/DEBIAN/control" <<CTL
Package: aeneas
Version: ${VERSION}
Section: mail
Priority: optional
Architecture: ${ARCH}
Depends: python3 (>= 3.10)
Maintainer: Tomey General Company, LLC
Description: AENEAS — Automated Email Navigation, Extraction And Sorting
 Simple, local-first IMAP inbox organizer with guided setup and custom keyword buckets.
CTL

dpkg-deb --build "$STAGE" "artifacts/AENEAS-v${VERSION}-${ARCH}.deb"
echo "Built artifacts/AENEAS-v${VERSION}-${ARCH}.deb"
