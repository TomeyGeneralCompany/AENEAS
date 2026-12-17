#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../../artifacts

# Builds Google Play Console App Bundle (.aab) and direct-install APK (.apk)
gradle bundleRelease assembleRelease
cp app/build/outputs/bundle/release/*.aab ../../artifacts/AENEAS-Android-v1.0.0.aab
cp app/build/outputs/apk/release/*.apk ../../artifacts/AENEAS-Android-v1.0.0.apk
echo "Built artifacts/AENEAS-Android-v1.0.0.aab (for Google Play) and .apk"
