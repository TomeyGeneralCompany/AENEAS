# Packaging & Distribution Guide — AENEAS

AENEAS has **zero third-party Python runtime dependencies**, making standalone bundles small and fast to build.

## 1. Windows (`AENEAS-Windows-v1.0.0-Setup.exe`)

```powershell
pip install pyinstaller
pyinstaller --noconfirm packaging/aeneas.spec
iscc packaging/windows/aeneas.iss
```

## 2. macOS (`AENEAS.app` / `.dmg`)

```bash
pip install pyinstaller
pyinstaller --noconfirm packaging/aeneas.spec
```

## 3. Linux / ChromeOS (`.deb`)

```bash
chmod +x packaging/build-deb.sh
./packaging/build-deb.sh
```
