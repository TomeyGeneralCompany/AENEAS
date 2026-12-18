# Packaging & Publishing AENEAS

AENEAS ships with dedicated, ready-to-build native wrappers for **all 6 platforms**:

| Platform | Store / Distribution | Wrapper Path | Output Artifacts |
|---|---|---|---|
| **Windows** | Direct / Microsoft Store | `packaging/windows/` + `packaging/aeneas.spec` | `AENEAS-Windows-v1.0.0-Setup.exe`, `AENEAS-Windows-v1.0.0-Portable.zip`, optional `.msix` |
| **macOS** | Direct / Mac App Store | `packaging/macos/` + `packaging/aeneas.spec` | `AENEAS-macOS-v1.0.0.dmg`, `AENEAS-macOS-v1.0.0.zip` (`AENEAS.app`) |
| **Linux** | Debian/Ubuntu `.deb`, AppImage, Flatpak, systemd | `packaging/linux/` | `AENEAS-Linux-v1.0.0-amd64.deb`, `AENEAS-Linux-v1.0.0-amd64.tar.gz`, optional `.AppImage` |
| **ChromeOS** | Crostini `.deb` + Installable Chromebook PWA + ARC++ | `packaging/chromeos/` | `AENEAS-ChromeOS-v1.0.0-amd64.deb`, `AENEAS-ChromeOS-PWA-v1.0.0.zip` |
| **Android** | Google Play Console | `packaging/android/` | `AENEAS-Android-v1.0.0.aab` + `.apk` |
| **KaiOS 2.5 & 3.0** | KaiStore Developer Portal | `packaging/kaios/` | `AENEAS-KaiOS-v2.5.zip` & `AENEAS-KaiOS-v3.0.zip` |

## Quick Build Commands

- **Windows (PowerShell):** `.\packaging\windows\build-windows.ps1`
- **macOS:** `./packaging/macos/build-macos.sh`
- **Linux:** `./packaging/linux/build-linux.sh`
- **ChromeOS:** `./packaging/chromeos/build-chromeos.sh`
- **Android:** `cd packaging/android && ./build-android.sh`
- **KaiOS:** `./packaging/kaios/build-kaios.sh`

## One-Click Cloud Build (GitHub Actions)

Copy `packaging/github-workflow-build-installers.yml` to `.github/workflows/build-installers.yml` in GitHub (or push a `v1.0.0` tag) to build all 6 platform packages automatically and download them straight from GitHub Actions Artifacts.
