# Packaging & Distribution Guide — WALT Mail

WALT Mail has **zero third-party Python runtime dependencies**, making standalone bundles small and fast to build.

## 1. Windows (`WALT-Mail-Windows-v1.0.0-Setup.exe`)

```powershell
pip install pyinstaller
pyinstaller --noconfirm packaging/walt-mail.spec
iscc packaging/windows/walt-mail.iss
```

## 2. macOS (`WALT-Mail.app` / `.dmg`)

```bash
pip install pyinstaller
pyinstaller --noconfirm packaging/walt-mail.spec
```

## 3. Linux / ChromeOS (`.deb`)

```bash
chmod +x packaging/build-deb.sh
./packaging/build-deb.sh
```
