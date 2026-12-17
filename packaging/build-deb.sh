#!/usr/bin/env bash
set -euo pipefail

VERSION="1.0.0"
ARCH="$(dpkg --print-architecture 2>/dev/null || echo amd64)"
STAGE="build/deb-stage"

rm -rf "$STAGE"
mkdir -p "$STAGE/DEBIAN" "$STAGE/opt/walt-mail" "$STAGE/usr/local/bin" "$STAGE/usr/share/applications" "$STAGE/usr/share/pixmaps" artifacts

cp -r walt_mail packaging/walt_mail_desktop.py "$STAGE/opt/walt-mail/"
cp walt_mail/brand/walt.png "$STAGE/usr/share/pixmaps/walt-mail.png"

cat > "$STAGE/usr/local/bin/walt-mail" <<'BIN'
#!/usr/bin/env bash
exec python3 /opt/walt-mail/walt_mail_desktop.py "$@"
BIN
chmod +x "$STAGE/usr/local/bin/walt-mail"

cat > "$STAGE/usr/share/applications/walt-mail.desktop" <<'DESK'
[Desktop Entry]
Name=WALT Mail
Comment=Simple, private email organizer with custom keyword buckets
Exec=/usr/local/bin/walt-mail
Icon=/usr/share/pixmaps/walt-mail.png
Terminal=false
Type=Application
Categories=Network;Email;Office;
DESK

cat > "$STAGE/DEBIAN/control" <<CTL
Package: walt-mail
Version: ${VERSION}
Section: mail
Priority: optional
Architecture: ${ARCH}
Depends: python3 (>= 3.10)
Maintainer: Tomey General Company, LLC
Description: Simple, local-first email organizer with guided IMAP setup and keyword buckets
CTL

dpkg-deb --build "$STAGE" "artifacts/WALT-Mail-v${VERSION}-${ARCH}.deb"
echo "Built artifacts/WALT-Mail-v${VERSION}-${ARCH}.deb"
