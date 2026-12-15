#!/usr/bin/env bash
# ============================================================================
# AZANUSA — Naikkan versi aplikasi Android TWA di twa-manifest.json.
#
# Pemakaian:
#   scripts/twa-version.sh 1.0.1      # appVersionName=1.0.1, appVersionCode +1
#
# Jalankan ini SEBELUM scripts/twa-build.sh. (scripts/twa-build.sh selalu
# menyalin twa-manifest.json dari akar repo ke folder kerja .twa-build/, jadi
# perubahan versi harus dilakukan pada berkas di akar repo — bukan lewat
# `bubblewrap update` di folder kerja, agar tidak tertimpa saat build.)
# ============================================================================
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$ROOT/twa-manifest.json"
NEW_VERSION="${1:-}"

if [ -z "$NEW_VERSION" ]; then
  echo "Pemakaian: scripts/twa-version.sh <versi-baru>"
  echo "Contoh   : scripts/twa-version.sh 1.0.1"
  exit 1
fi

node -e '
const fs = require("fs");
const [file, version] = process.argv.slice(1);
if (!/^\d+\.\d+\.\d+$/.test(version)) {
  console.error("Versi harus format X.Y.Z (contoh: 1.0.1)");
  process.exit(1);
}
const m = JSON.parse(fs.readFileSync(file, "utf8"));
m.appVersion = version;
m.appVersionCode = Number(m.appVersionCode || 1) + 1;
fs.writeFileSync(file, JSON.stringify(m, null, 2) + "\n");
console.log("twa-manifest.json -> appVersionName:", version, "| appVersionCode:", m.appVersionCode);
' "$MANIFEST" "$NEW_VERSION"
