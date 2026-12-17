# AENEAS

**Standalone local-first IMAP keyword-bucket email organizer by Tomey General Company, LLC.**

AENEAS (**Automated Email Navigation, Extraction And Sorting**) is a zero-dependency, local-first desktop inbox organizer built for simplicity. Connects directly to your mailbox over IMAP4-SSL (zero third-party cloud relays), classifies incoming email with a local `rules.json` rule engine, and displays your inbox in customizable keyword buckets.

## Key Features

- **Provider Preset Dropdowns:** Built-in IMAP4-SSL presets for **Gmail**, **Yahoo**, **Outlook / Office 365**, **GMX**, **iCloud**, and **Custom IMAP**.
- **App Password Helper Guides:** Direct provider security links and step-by-step setup instructions right inside Mailbox Setup.
- **Custom Local JSON Rule Engine (`rules.json`):** Replace fixed ticket rules with unlimited user-created buckets — configure **Bucket Name**, **Keywords**, **Match Mode (`ANY` / `ALL`)**, **Sender Filter** (`@domain.com` or exact address), **Exclude Keywords**, and **Search Scope** (`Subject + Body`, `Subject`, or `Body`).
- **Bucketized Dashboard:** Clean control-room layout with an inline **Add / Edit Keyword Bar**, **Unread Count Badges** on every bucket, **Mark All Read**, **One-Click Refresh**, and a safe plain-text message reader.
- **Zero External Dependencies:** Runs on pure Python 3.10+ standard library + SQLite (`WAL` mode) and packages cleanly with PyInstaller, Inno Setup (Windows), macOS `.dmg`, and Debian/ChromeOS `.deb`.

## Quick Start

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

See [`packaging/README.md`](packaging/README.md) for Windows `.exe` installer, macOS `.app`/`.dmg`, and Debian/ChromeOS `.deb` build commands.
