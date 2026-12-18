# AENEAS macOS Wrapper (`AENEAS.app`, `.dmg` Disk Image & Mac App Store)

Native macOS application bundle wrapper for **AENEAS — Automated Email Navigation, Extraction And Sorting** (`com.tomeygeneral.aeneas`) by Tomey General Company, LLC:

- Native `AENEAS.app` bundle (`Info.plist`, multi-DPI `AENEAS.icns` Retina icon, `LSApplicationCategoryType=public.app-category.productivity`)
- Supports Apple Silicon (`arm64`), Intel (`x86_64`), and Universal (`universal2`) builds
- Drag-to-Applications `.dmg` installer (`AENEAS-macOS-v1.0.0.dmg`) plus direct archive (`AENEAS-macOS-v1.0.0.zip`)
- Hardened Runtime (`entitlements.plist`) for Developer ID notarization AND App Sandbox (`entitlements-mas.plist`) for Mac App Store builds
- Stores local SQLite inbox & encrypted credentials under `~/Library/Application Support/AENEAS` (with automatic migration/preservation if `~/.local/share/aeneas` already exists)

## Build on macOS

From the repository root:

```bash
python3 -m pip install pyinstaller
./packaging/macos/build-macos.sh
```

This creates in `artifacts/`:
1. **`AENEAS-macOS-v1.0.0.dmg`** — Drag-and-drop macOS installer disk image (`AENEAS.app` + `/Applications` link)
2. **`AENEAS-macOS-v1.0.0.zip`** — Standalone `AENEAS.app` archive

## Optional: Code Signing & Apple Notarization

```bash
export APPLE_SIGN_IDENTITY="Developer ID Application: Tomey General Company, LLC (TEAMID)"
export APPLE_NOTARY_PROFILE="aeneas-notary"
./packaging/macos/build-macos.sh
```

Store notarization credentials once with:

```bash
xcrun notarytool store-credentials "aeneas-notary" \
  --apple-id "YOUR_APPLE_ID" \
  --team-id "YOUR_TEAM_ID" \
  --password "APP_SPECIFIC_PASSWORD"
```
