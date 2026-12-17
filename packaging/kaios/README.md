# AENEAS KaiOS Wrapper (KaiStore 2.5 & 3.0)

Feature-phone-native AENEAS app built for 240×320 D-pad & softkey devices (Nokia 2780 Flip, Alcatel Go Flip, JioPhone, etc.):
- Full `ArrowUp` / `ArrowDown` / `Enter` / `SoftLeft` / `SoftRight` navigation (`cursor: false`)
- Direct IMAP4-SSL over TLS using KaiOS's privileged `navigator.mozTCPSocket` (`tcp-socket`)
- Guided 3-step setup for Gmail, Yahoo, Outlook, GMX, iCloud, and Custom IMAP
- Custom keyword buckets with unread count badges and plain-text email reader

## Build & Upload to KaiStore Developer Portal

```bash
./packaging/kaios/build-kaios.sh
```

This creates two store-ready archives in `artifacts/`:
- **`AENEAS-KaiOS-v2.5.zip`** — upload for **KaiOS 2.5** devices (`manifest.webapp`)
- **`AENEAS-KaiOS-v3.0.zip`** — upload for **KaiOS 3.0** devices (`manifest.webmanifest`)
