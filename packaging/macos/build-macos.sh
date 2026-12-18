#!/usr/bin/env bash
set -euo pipefail

# Build macOS distribution artifacts for AENEAS:
#   1. dist/AENEAS.app
#   2. artifacts/AENEAS-macOS-v1.0.0.dmg (on macOS with hdiutil)
#   3. artifacts/AENEAS-macOS-v1.0.0.zip (and legacy artifacts/AENEAS-macOS.zip)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

VERSION="$(python3 -c 'import aeneas; print(aeneas.__version__)')"
TARGET_ARCH="${AENEAS_MACOS_ARCH:-}"
mkdir -p artifacts build dist

# 1. Generate Retina .icns if on macOS
"$SCRIPT_DIR/make-icns.sh" "$ROOT_DIR/aeneas/brand/aeneas.png" "$SCRIPT_DIR/AENEAS.icns" || true

APP_BUNDLE="dist/AENEAS.app"
if [[ "${1:-}" == "--lightweight" ]] || ! command -v pyinstaller >/dev/null 2>&1; then
  # Build a zero-PyInstaller native .app bundle backed by system Python 3.10+
  rm -rf "$APP_BUNDLE"
  mkdir -p "$APP_BUNDLE/Contents/MacOS" "$APP_BUNDLE/Contents/Resources"
  cp -r aeneas packaging/aeneas_desktop.py "$APP_BUNDLE/Contents/Resources/"
  install -m 755 "$SCRIPT_DIR/aeneas-macos-launcher.sh" "$APP_BUNDLE/Contents/MacOS/AENEAS"
  cp "$SCRIPT_DIR/Info.plist" "$APP_BUNDLE/Contents/Info.plist"
  if [[ -f "$SCRIPT_DIR/AENEAS.icns" ]]; then
    cp "$SCRIPT_DIR/AENEAS.icns" "$APP_BUNDLE/Contents/Resources/AENEAS.icns"
  else
    cp aeneas/brand/aeneas.png "$APP_BUNDLE/Contents/Resources/AENEAS.png"
  fi
  echo "Built lightweight native bundle at $APP_BUNDLE"
else
  PYI_ARGS=(packaging/aeneas.spec --noconfirm)
  if [[ -n "$TARGET_ARCH" ]]; then
    PYI_ARGS+=(--target-arch "$TARGET_ARCH")
  fi
  pyinstaller "${PYI_ARGS[@]}"
  cp "$SCRIPT_DIR/Info.plist" "$APP_BUNDLE/Contents/Info.plist"
  if [[ -f "$SCRIPT_DIR/AENEAS.icns" ]]; then
    cp "$SCRIPT_DIR/AENEAS.icns" "$APP_BUNDLE/Contents/Resources/AENEAS.icns"
  fi
  echo "Built standalone PyInstaller bundle at $APP_BUNDLE"
fi

# Inject current version into Info.plist
python3 -c '
import sys
from pathlib import Path
plist_path, ver = Path(sys.argv[1]), sys.argv[2]
txt = plist_path.read_text(encoding="utf-8")
txt = txt.replace("<string>1.0.0</string>", f"<string>{ver}</string>")
plist_path.write_text(txt, encoding="utf-8")
' "$APP_BUNDLE/Contents/Info.plist" "$VERSION"

# 2. Optional Developer ID code-signing
if [[ -n "${APPLE_SIGN_IDENTITY:-}" ]] && command -v codesign >/dev/null 2>&1; then
  codesign --deep --force --options runtime --timestamp \
    --entitlements "$SCRIPT_DIR/entitlements.plist" \
    --sign "$APPLE_SIGN_IDENTITY" \
    "$APP_BUNDLE"
  codesign --verify --deep --strict --verbose=2 "$APP_BUNDLE"
  echo "Code-signed $APP_BUNDLE"
fi

# 3. Zip archive
ZIP_OUT="artifacts/AENEAS-macOS-v${VERSION}.zip"
if command -v ditto >/dev/null 2>&1; then
  ditto -c -k --sequesterRsrc --keepParent "$APP_BUNDLE" "$ZIP_OUT"
else
  python3 -c '
import sys, zipfile
from pathlib import Path
src, dest = Path(sys.argv[1]), Path(sys.argv[2])
with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(src.rglob("*")):
        if f.is_file():
            zf.write(f, f.relative_to(src.parent).as_posix())
' "$APP_BUNDLE" "$ZIP_OUT"
fi
cp "$ZIP_OUT" "artifacts/AENEAS-macOS.zip"
echo "Built $ZIP_OUT"

# 4. Drag-to-Applications DMG (macOS hdiutil)
if command -v hdiutil >/dev/null 2>&1; then
  DMG_STAGE="build/macos-dmg-stage"
  rm -rf "$DMG_STAGE"
  mkdir -p "$DMG_STAGE"
  cp -R "$APP_BUNDLE" "$DMG_STAGE/AENEAS.app"
  ln -s /Applications "$DMG_STAGE/Applications"
  DMG_OUT="artifacts/AENEAS-macOS-v${VERSION}.dmg"
  rm -f "$DMG_OUT"
  hdiutil create -volname "AENEAS ${VERSION}" -srcfolder "$DMG_STAGE" -ov -format UDZO "$DMG_OUT"
  if [[ -n "${APPLE_SIGN_IDENTITY:-}" ]] && command -v codesign >/dev/null 2>&1; then
    codesign --force --timestamp --sign "$APPLE_SIGN_IDENTITY" "$DMG_OUT"
  fi
  if [[ -n "${APPLE_NOTARY_PROFILE:-}" ]] && command -v xcrun >/dev/null 2>&1; then
    xcrun notarytool submit "$DMG_OUT" --keychain-profile "$APPLE_NOTARY_PROFILE" --wait
    xcrun stapler staple "$DMG_OUT"
  fi
  echo "Built $DMG_OUT"
else
  echo "Note: hdiutil requires macOS; skipped .dmg creation on $(uname -s)."
fi
