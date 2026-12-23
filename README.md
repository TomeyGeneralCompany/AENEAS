# AENEAS

**Standalone local-first IMAP keyword-bucket email organizer by Tomey General Company, LLC.**

AENEAS (**Automated Email Navigation, Extraction And Sorting**) is a zero-dependency, local-first inbox organizer built for simplicity. Connects directly to your mailbox over IMAP4-SSL (zero third-party cloud relays), classifies incoming email with a local `rules.json` rule engine, and displays your inbox in customizable keyword buckets.

## Download Installers ([Latest Release — v1.0.2](https://github.com/TomeyGeneralCompany/AENEAS/releases/latest))

Grab the installer for your platform directly below (or view all files on the **[Releases Page](https://github.com/TomeyGeneralCompany/AENEAS/releases/tag/v1.0.2)**):

| Platform | Direct Download | How to Install |
| --- | --- | --- |
| **Windows** | **[AENEAS-Windows-v1.0.2-Setup.exe](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-Windows-v1.0.2-Setup.exe)** | Run the Windows 10/11 Setup installer |
| **macOS** | **[AENEAS-macOS-v1.0.2.zip](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-macOS-v1.0.2.zip)** | Unzip and drag `AENEAS.app` to Applications |
| **Linux** | **[AENEAS-Linux-v1.0.2-amd64.deb](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-Linux-v1.0.2-amd64.deb)** | `sudo apt install ./AENEAS-Linux-v1.0.2-amd64.deb` |
| **ChromeOS (Intel / AMD)** | **[AENEAS-ChromeOS-v1.0.2-amd64.deb](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-ChromeOS-v1.0.2-amd64.deb)** | Right-click in Files → **Install with Linux** |
| **ChromeOS (ARM)** | **[AENEAS-ChromeOS-v1.0.2-arm64.deb](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-ChromeOS-v1.0.2-arm64.deb)** | ARM Chromebook Crostini `.deb` installer |
| **ChromeOS (PWA)** | **[AENEAS-ChromeOS-PWA-v1.0.2.zip](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-ChromeOS-PWA-v1.0.2.zip)** | Standalone Chromebook PWA shell bundle |
| **Android (APK)** | **[AENEAS-Android-v1.0.2.apk](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-Android-v1.0.2.apk)** | Android release APK |
| **Android (Play Store)** | **[AENEAS-Android-v1.0.2.aab](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-Android-v1.0.2.aab)** | Google Play App Bundle |
| **KaiOS 2.5** | **[AENEAS-KaiOS-v2.5-v1.0.2.zip](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-KaiOS-v2.5-v1.0.2.zip)** | KaiOS 2.5 KaiStore / sideload package |
| **KaiOS 3.0** | **[AENEAS-KaiOS-v3.0-v1.0.2.zip](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/AENEAS-KaiOS-v3.0-v1.0.2.zip)** | KaiOS 3.0 KaiStore / sideload package |
| **Verification** | **[SHA256SUMS.txt](https://github.com/TomeyGeneralCompany/AENEAS/releases/download/v1.0.2/SHA256SUMS.txt)** | SHA-256 checksums for all installers |

## Key Features

- **Provider Preset Dropdowns:** Built-in IMAP4-SSL presets for **Gmail**, **Yahoo**, **Outlook / Office 365**, **GMX**, **iCloud**, and **Custom IMAP**.
- **App Password Helper Guides:** Direct provider security links and step-by-step setup instructions right inside Mailbox Setup.
- **Custom Local JSON Rule Engine (`rules.json`):** Replace fixed ticket rules with unlimited user-created buckets — configure **Bucket Name**, **Keywords**, **Match Mode (`ANY` / `ALL`)**, **Sender Filter** (`@domain.com` or exact address), **Exclude Keywords**, and **Search Scope** (`Subject + Body`, `Subject`, or `Body`).
- **Bucketized Dashboard:** Clean control-room layout with an inline **Add / Edit Keyword Bar**, **Unread Count Badges** on every bucket, **Mark All Read**, **One-Click Refresh**, and a safe plain-text message reader.
- **Zero External Dependencies:** Runs on pure Python 3.10+ standard library + SQLite (`WAL` mode) and ships native installers across Windows, macOS, Linux, ChromeOS, Android, and KaiOS.

## Quick Start (From Source)

```bash
python3 -m aeneas
# Opens on http://127.0.0.1:8780
```

Or launch the desktop wrapper (auto-opens your browser):

```bash
python3 packaging/aeneas_desktop.py
```

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## Packaging

See [`packaging/README.md`](packaging/README.md) for Windows `.exe` installer, macOS `.app`/`.dmg`, Debian/Linux `.deb`, ChromeOS `.deb`/PWA, Android `.apk`/`.aab`, and KaiOS build instructions.
