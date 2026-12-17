# AENEAS Android Wrapper (Google Play Console)

Native Kotlin Android application (`com.tomeygeneral.aeneas`) targeting Android 15 (SDK 35, minSdk 26) with:
- Pure Kotlin TLS IMAP4-SSL sync (`ImapSyncClient.kt`) with certificate & private-network verification
- Android Keystore `EncryptedSharedPreferences` for storing the user's 16-letter App Password encrypted at rest
- Local SQLite cache + `rules.json` bucket engine + 3-step guided setup wizard
- Zero unnecessary permissions (`INTERNET` only — simple Play Console Data Safety declaration)

## Build & Upload to Google Play Console

1. Generate your upload keystore once (keep this file private & backed up):
   ```bash
   keytool -genkey -v -keystore aeneas-upload.jks -keyalg RSA -keysize 2048 -validity 10000 -alias aeneas
   ```
2. Create `packaging/android/keystore.properties` (git-ignored) or set env vars:
   ```properties
   storeFile=/absolute/path/to/aeneas-upload.jks
   storePassword=YOUR_STORE_PASSWORD
   keyAlias=aeneas
   keyPassword=YOUR_KEY_PASSWORD
   ```
3. Build the Play Store `.aab` bundle (or run the GitHub Actions workflow):
   ```bash
   cd packaging/android && ./build-android.sh
   ```
4. Upload `artifacts/AENEAS-Android-v1.0.0.aab` directly to **Google Play Console -> Release -> Production / Testing**.
