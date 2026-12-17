# AENEAS — Ready-to-Paste Gumroad Listing

Open **https://gumroad.com/products/new** and paste the fields below:

- **Product Name:** `AENEAS — Automated Email Navigation, Extraction And Sorting`
- **Type:** Digital product
- **Price:** `$40` (one-time, no subscription)
- **URL Slug:** `aeneas` (`https://tomeygeneral.gumroad.com/l/aeneas`)
- **Thumbnail / Cover Image:** `aeneas/assets/aeneas.png`
- **IMPORTANT — Enable License Keys:** On the **Content** tab, click **Generate a unique license key per sale** (required so buyers automatically receive their AENEAS unlock key).

## Summary
Simple, private, local-first email organizer for everyone — set up Gmail, Yahoo, Outlook, GMX, or iCloud in 3 easy steps and sort your inbox into custom keyword buckets with zero subscriptions.

## Description
**AENEAS** (*Automated Email Navigation, Extraction And Sorting*) by **Tomey General Company, LLC** turns a cluttered inbox into clean, easy-to-read buckets in under two minutes — built to be simple enough for anyone from a 10-year-old to a 70-year-old grandparent.

### What You Get
- **3-Step Guided Setup:** Pick Gmail, Yahoo, Outlook, GMX, or iCloud and AENEAS fills in all server settings automatically, with direct buttons and plain-English instructions for getting your 16-letter App Password.
- **Custom Keyword Buckets:** Create buckets like *Bills & Receipts*, *Packages & Orders*, *Family & Friends*, or *Work & Quotes* with one-click starter packs, unread count badges, and a local `rules.json` file you control.
- **100% Private & Local-First:** Your emails and passwords never leave your device. No tracking, no ads, no monthly fees.
- **Runs Offline Forever:** One-time Gumroad license verification binds your receipt to up to 2 devices so AENEAS works offline without ever needing a subscription server.
- **All Platforms Included:** Windows, macOS, Linux, ChromeOS, Android, and KaiOS packages.

## After Creating the Listing
Copy the **Product ID** shown in Gumroad (or on the License Key test widget) and run:

```bash
python3 tools/gumroad_publish.py --product-id "PASTE_YOUR_PRODUCT_ID_HERE"
```

That automatically wires your AENEAS Product ID into Desktop, Android, and KaiOS (your WALT Complete Suite ID `fp-4_o-iAw3HhV2jhskIKw==` is already pre-wired).
