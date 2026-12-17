# Packaging & Publishing AENEAS

AENEAS ships with ready-to-build wrappers for all 5 platforms:

| Platform | Store / Distribution | Wrapper Path | Output Artifact |
|---|---|---|---|
| **Windows** | Direct / Microsoft Store | `packaging/aeneas.spec` + `packaging/windows/aeneas.iss` | `AENEAS-Windows-v1.0.0-Setup.exe` |
| **macOS** | Direct / Mac App Store | `packaging/aeneas.spec` | `AENEAS.app` (`AENEAS-macOS.zip`) |
| **Linux / ChromeOS** | Direct `.deb` | `packaging/build-deb.sh` | `AENEAS-v1.0.0-amd64.deb` |
| **Android** | Google Play Console | `packaging/android/` | `AENEAS-Android-v1.0.0.aab` + `.apk` |
| **KaiOS 2.5 & 3.0** | KaiStore Developer Portal | `packaging/kaios/` | `AENEAS-KaiOS-v2.5.zip` & `v3.0.zip` |

## One-Click Cloud Build (GitHub Actions)
Copy `packaging/github-workflow-build-installers.yml` to `.github/workflows/build-installers.yml` in GitHub (or push a `v1.0.0` tag) to build all 5 platform installers automatically and download them straight from GitHub Actions Artifacts.
