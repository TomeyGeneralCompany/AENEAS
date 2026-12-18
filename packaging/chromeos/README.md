# AENEAS ChromeOS Wrapper (Crostini `.deb` + Standalone Chromebook PWA + Shelf App)

Native Chromebook wrapper for **AENEAS — Automated Email Navigation, Extraction And Sorting** (`com.tomeygeneral.aeneas`) by Tomey General Company, LLC:

- **One-Click Chromebook Install (`.deb` via Linux / Crostini):** Right-click `AENEAS-ChromeOS-v1.0.0-<arch>.deb` in the ChromeOS **Files** app and select **Install with Linux**. AENEAS appears automatically in the ChromeOS Launcher and can be pinned to the Shelf.
- **ChromeOS Native Window Bridge (`garcon-url-handler`):** Automatically detects the Crostini container bridge (`garcon-url-handler`) so clicking the Shelf icon starts the local IMAP daemon once and opens AENEAS cleanly inside ChromeOS.
- **Installable Standalone ChromeOS PWA:** The local AENEAS server serves `/manifest.webmanifest` and `/sw.js` with Tomey Crimson (`#d8001b`) window chrome so users can also click **Install AENEAS** in the ChromeOS address bar for a dedicated standalone window.
- **Chromebooks with Google Play (ARC++):** Users without Linux enabled can alternatively install the Android package from `packaging/android/` (`AENEAS-Android-v1.0.0.aab` / `.apk`), which runs in resizable desktop window mode on ChromeOS.

## Build ChromeOS Packages

From the repository root:

```bash
./packaging/chromeos/build-chromeos.sh
```

This builds into `artifacts/`:
1. **`AENEAS-ChromeOS-v1.0.0-<arch>.deb`** — Crostini-tuned Chromebook installer (supports `amd64` and `arm64` Chromebooks)
2. **`AENEAS-ChromeOS-PWA-v1.0.0.zip`** — Standalone ChromeOS PWA manifest, service worker, and icon bundle

## One-Command Terminal Install (Inside Chromebook Linux Terminal)

```bash
./packaging/chromeos/chromeos-install.sh
```
