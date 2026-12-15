#!/usr/bin/env bash
# ============================================================================
# AZANUSA — Membuat kunci penandatanganan (android.keystore) untuk rilis
# Google Play via TWA/Bubblewrap.
#
# Pemakaian:
#   scripts/twa-keystore.sh                       # -> ./android.keystore
#   scripts/twa-keystore.sh kunci-rilis.jks azanusa   # path & alias kustom
#
# Non-interaktif (opsional, untuk otomasi):
#   TWA_KEYSTORE_PASSWORD=... TWA_KEY_PASSWORD=... TWA_KEY_DNAME="CN=AZANUSA, O=AZANUSA, C=ID" \
#     scripts/twa-keystore.sh
#
# PENTING:
#   - SIMPAN & CADANGKAN keystore + password di tempat aman (password manager /
#     Google Drive pribadi). Keystore hilang = aplikasi tidak bisa diperbarui
#     lagi di Google Play (kecuali minta reset via Play Console).
#   - JANGAN PERNAH commit keystore ke repository (sudah dikecualikan .gitignore).
# ============================================================================
set -euo pipefail

KEYSTORE="${1:-android.keystore}"
ALIAS="${2:-android}"
VALIDITY_DAYS=10000   # ~27 tahun — memenuhi syarat Play (berlaku s.d. min. 2033)

if [ -f "$KEYSTORE" ]; then
  echo "Keystore sudah ada: $KEYSTORE"
  echo "Hapus/pindahkan berkas itu bila memang ingin membuat ulang (tindakan berisiko!)."
  exit 1
fi

echo "Membuat keystore : $KEYSTORE (alias: $ALIAS, RSA 2048, valid $VALIDITY_DAYS hari)"
echo "Siapkan: password (min. 6 karakter) dan identitas organisasi."
echo "Contoh jawaban:  CN=AZANUSA, OU=Mobile, O=AZANUSA, L=Jakarta, ST=DKI Jakarta, C=ID"
echo

ARGS=(-genkeypair -v -keystore "$KEYSTORE" -alias "$ALIAS"
      -keyalg RSA -keysize 2048 -validity "$VALIDITY_DAYS")
[ -n "${TWA_KEY_DNAME:-}" ]          && ARGS+=(-dname "$TWA_KEY_DNAME")
[ -n "${TWA_KEYSTORE_PASSWORD:-}" ]  && ARGS+=(-storepass "$TWA_KEYSTORE_PASSWORD")
[ -n "${TWA_KEY_PASSWORD:-}" ]       && ARGS+=(-keypass "$TWA_KEY_PASSWORD")

keytool "${ARGS[@]}"

echo
echo "=========================================================================="
echo " SHA-256 fingerprint keystore ini (GANTI placeholder #1 di"
echo " public/.well-known/assetlinks.json dengan nilai berikut):"
echo "=========================================================================="
LIST_ARGS=(-list -v -keystore "$KEYSTORE" -alias "$ALIAS")
[ -n "${TWA_KEYSTORE_PASSWORD:-}" ] && LIST_ARGS+=(-storepass "$TWA_KEYSTORE_PASSWORD")
keytool "${LIST_ARGS[@]}" 2>/dev/null | grep -i "SHA256:" | sed 's/^ */  /'
echo
echo " Cadangkan sekarang: $KEYSTORE + password-nya."
