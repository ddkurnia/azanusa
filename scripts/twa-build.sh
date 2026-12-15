#!/usr/bin/env bash
# ============================================================================
# AZANUSA — Build .aab (Google Play) + .apk (pengujian) via @bubblewrap/cli.
#
# Pemakaian:
#   scripts/twa-keystore.sh                 # sekali saja (buat android.keystore)
#   scripts/twa-build.sh                    # build .aab + .apk
#
# Non-interaktif (opsional, untuk CI):
#   BUBBLEWRAP_KEYSTORE_PASSWORD=... BUBBLEWRAP_KEY_PASSWORD=... scripts/twa-build.sh
#
# Kustomisasi:
#   TWA_WORKDIR=/path/kerja scripts/twa-build.sh     # default: .twa-build/
#   TWA_KEYSTORE=/path/kunci scripts/twa-build.sh    # default: ./android.keystore
#
# Prasyarat: Node 18+. Bubblewrap menawarkan unduhan otomatis JDK & Android SDK
# saat dijalankan pertama kali (pilih "y"). Hasil build ada di folder kerja:
#   app-release-bundle.aab     -> diunggah ke Google Play Console
#   app-release-signed.apk     -> dipasang langsung ke HP untuk pengujian
# ============================================================================
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKDIR="${TWA_WORKDIR:-$ROOT/.twa-build}"
KEYSTORE="${TWA_KEYSTORE:-$ROOT/android.keystore}"

# --- 1. Siapkan direktori kerja (terpisah agar repo tetap bersih) ----------
mkdir -p "$WORKDIR"
cp "$ROOT/twa-manifest.json" "$WORKDIR/twa-manifest.json"

# --- 2. Keystore wajib sudah ada -------------------------------------------
if [ ! -f "$KEYSTORE" ]; then
  echo "Keystore tidak ditemukan: $KEYSTORE"
  echo "Buat dulu dengan: scripts/twa-keystore.sh"
  exit 1
fi
cp "$KEYSTORE" "$WORKDIR/android.keystore"

# --- 3. Pastikan SHA-256 sudah diisi di assetlinks (peringatan saja) -------
if grep -q "GANTI_DENGAN_SHA256" "$ROOT/public/.well-known/assetlinks.json"; then
  echo "PERINGATAN: public/.well-known/assetlinks.json masih memakai placeholder."
  echo "Aplikasi tetap bisa dibuild & diuji, tetapi TWA akan menampilkan address"
  echo "bar di dalam aplikasi sampai SHA-256 asli terpasang di produksi."
  echo "Lihat docs/PLAYSTORE-TWA.md langkah 3-4."
  echo
fi

# --- 4. Build ---------------------------------------------------------------
cd "$WORKDIR"
# --manifest WAJIB berupa PATH FILE twa-manifest.json (bukan folder) —
# TwaManifest.fromFile() membaca file langsung (diverifikasi di @bubblewrap/cli 1.28.1).
npx --yes @bubblewrap/cli@latest build --manifest="$WORKDIR/twa-manifest.json"

echo
echo "=========================================================================="
echo " Build selesai. Berkas di $WORKDIR:"
echo "   app-release-bundle.aab  -> unggah ke Play Console (Rilis > Produksi/"
echo "                              Pengujian internal)"
echo "   app-release-signed.apk  -> pengujian: adb install app-release-signed.apk"
echo "                              (atau salin ke HP lalu buka)"
echo " SHA-256 keystore untuk assetlinks:"
echo "   keytool -list -v -keystore android.keystore -alias android | grep SHA256"
echo " Verifikasi assetlinks produksi:"
echo "   curl -s https://azanusa.vercel.app/.well-known/assetlinks.json"
echo "=========================================================================="
