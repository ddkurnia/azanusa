# Rilis ke Google Play Store dengan TWA (Android App Bundle)

Panduan mem-bungkus **AZANUSA** (`https://azanusa.vercel.app`) menjadi aplikasi Android
resmi berformat **`.aab`** (Android App Bundle) untuk Google Play Store memakai
**TWA (Trusted Web Activity)** — dibangun dengan **Bubblewrap CLI** (resmi dari Google).
TWA = aplikasi Android yang membuka PWA AZANUSA di Chrome tanpa address bar;
notifikasi FCM (pengingat azan) tetap bekerja seperti di browser terpasang.

## Yang sudah disiapkan di repo ini

| Berkas | Fungsi |
| --- | --- |
| `twa-manifest.json` | Konfigurasi Bubblewrap: paket `com.azanusa.app`, host `azanusa.vercel.app`, warna, ikon, pintasan, fitur lokasi (GPS) & notifikasi |
| `public/.well-known/assetlinks.json` | Digital Asset Links produksi — **placeholder SHA-256 menunggu diisi** (langkah 3) |
| `scripts/twa-keystore.sh` | Membuat kunci penandatanganan `android.keystore` + mencetak SHA-256 |
| `scripts/twa-build.sh` | Menghasilkan `app-release-bundle.aab` + `app-release-signed.apk` |
| `scripts/twa-version.sh` | Menaikkan `appVersionName` + `appVersionCode` sebelum rilis baru (langkah 8) |
| `public/icons/maskable-512.png`, `maskable-192.png` | Ikon maskable zona aman (simbol resmi + gradasi teal resmi) |
| `scripts/gen-pwa-icons.py` | Generator ulang seluruh ikon PWA dari aset resmi |

Status PWA (audit 15 Des 2026): manifest ✓ (name/short_name/id/start_url/scope,
`display: standalone`, `orientation: portrait`, theme `#01322d`, background `#012e29`,
lang `id`), ikon `any` 192+512 ✓, ikon `maskable` 192+512 ✓ (zona aman lingkaran 80%),
service worker `sw.js` dengan fetch handler + offline ✓, HTTPS ✓, registrasi SW ✓ —
memenuhi kriteria kualitas TWA Google Play.

## Prasyarat

- **Node.js 18+** (`node -v`).
- Saat `bubblewrap` pertama kali dijalankan ia menawarkan **unduhan otomatis JDK & Android SDK** — pilih *yes*. (Alternatif manual: pasang JDK 17 + Android SDK, lalu `bubblewrap doctor`.)
- Koneksi internet (build mengunduh Gradle + dependensi, ~menit pertama lebih lama).

## Langkah 1 — Buat kunci penandatanganan (sekali saja)

```bash
scripts/twa-keystore.sh
```

Membuat `android.keystore` (RSA 2048, valid 10.000 hari, alias `android`).
**Cadangkan keystore + password di luar komputer ini** — bila hilang, aplikasi tidak
bisa diperbarui lagi di Play Store. Keystore tidak pernah di-commit (sudah di `.gitignore`).

## Langkah 2 — Ambil SHA-256 fingerprint

Skrip langkah 1 sudah mencetak `SHA256: AA:BB:…:CC` ke layar. Untuk melihat ulang:

```bash
keytool -list -v -keystore android.keystore -alias android | grep SHA256:
```

## Langkah 3 — Isi `public/.well-known/assetlinks.json`

Ganti kedua placeholder (simpan tanda kutip dan format kolom `AA:BB:…`):

```json
"sha256_cert_fingerprints": [
  "ISI_SHA256_KEYSTORE",        <- SHA-256 dari langkah 2 (kunci upload)
  "ISI_SHA256_APP_SIGNING"      <- SHA-256 dari Play Console (langkah 7)
]
```

> Bila belum sempat ke Play Console, hapus dulu baris kedua (satu fingerprint pun valid),
> lalu tambahkan setelahnya.

> Kolom `relation` berisi DUA izin sekaligus — jangan menghapus salah satunya:
> - `delegate_permission/common.handle_all_urls` — wajib agar address bar tidak muncul
>   (verifikasi TWA standar).
> - `delegate_permission/common.push_messaging` — diperlukan **notification delegation**
>   TWA agar pengingat azan / Web Push tetap terkirim di dalam aplikasi Android
>   (karena `enableNotifications: true` di `twa-manifest.json`).

Commit & push — Vercel otomatis mem-deploy, lalu verifikasi (wajib `200` +
`Content-Type: application/json`):

```bash
curl -sI https://azanusa.vercel.app/.well-known/assetlinks.json
curl -s https://azanusa.vercel.app/.well-known/assetlinks.json
```

Header sudah dipaksa `application/json` lewat `next.config.ts` → `headers()`
(sumber `/.well-known/assetlinks.json`).

## Langkah 4 — Build `.aab` + `.apk`

```bash
scripts/twa-build.sh
```

Skrip menyalin `twa-manifest.json` + `android.keystore` ke folder kerja `.twa-build/`,
lalu menjalankan `bubblewrap build`. Hasil (di `.twa-build/`):

- `app-release-bundle.aab` — untuk diunggah ke Google Play Console
- `app-release-signed.apk` — untuk pengujian langsung ke HP

Manual (tanpa skrip): `npm i -g @bubblewrap/cli` → salin `twa-manifest.json` + keystore ke
satu folder → `bubblewrap build`. Validasi kualitas PWA kapan saja:
`bubblewrap validate --url=https://azanusa.vercel.app`.

## Langkah 5 — Uji APK

```bash
adb install .twa-build/app-release-signed.apk   # atau salin berkas ke HP lalu buka
```

Buka aplikasi AZANUSA di HP: **address bar tidak boleh muncul**. Address bar muncul =
Digital Asset Links belum terverifikasi (periksa langkah 3, tunggu cache DNS/Chrome ±5
menit, lihat tabel troubleshooting).

## Langkah 6 — Unggah ke Google Play Console

1. [play.google.com/console](https://play.google.com/console) → **Buat aplikasi**
   (nama ≤30 karakter, contoh: `AZANUSA: Jadwal Salat & Azan`; kategori: Gaya Hidup /
   Lifestyle; gratis).
2. **Pengujian internal** → unggah `app-release-bundle.aab` → tunggu proses selesai.
3. Lengkapi **Listing toko**: deskripsi, tangkapan layar min. 2 (bisa tangkap layar PWA
   di HP), ikon aplikasi 512×512 (`public/icons/icon-512.png`), grafik fitur 1024×500.
4. Isi **App content**: URL kebijakan privasi → `https://azanusa.vercel.app/privasi`
   (halaman sudah tersedia di repo, `src/app/privasi/page.tsx`), iklan (tidak ada),
   peringkat konten, target audiens, **Data safety** (AZANUSA: tidak mengumpulkan
   data pribadi; tanpa akun; hanya token FCM + wilayah + preferensi notifikasi saat
   pengingat aktif; koordinat GPS opsional untuk masjid terdekat & tidak disimpan),
   lalu kirim untuk ditinjau.

## Langkah 7 — Play App Signing (WAJIB untuk assetlinks)

Untuk aplikasi baru Google Play **secara bawaan mengaktifkan Play App Signing**:
yang terpasang di HP pengguna ditandatangani **kunci app signing milik Google**, bukan
keystore Anda. Karena itu `assetlinks.json` berisi DUA fingerprint:

- Baris 1 = SHA-256 `android.keystore` (kunci upload),
- Baris 2 = SHA-256 **App signing** dari **Play Console → Rilis → Penyiapan →
  Penandatanganan aplikasi** (bagian "Sertifikat kunci penandatanganan aplikasi",
  format kolom `AA:BB:…`).

Ambil nilai itu setelah pertama kali membuat aplikasi di Console, isi langkah 3, push,
selesai — tanpa itu aplikasi ter-verify hanya saat diuji dengan APK sendiri, dan
TWA dari Play Store akan menampilkan address bar.

## Langkah 8 — Pembaruan versi berikutnya

```bash
scripts/twa-version.sh 1.0.1   # set appVersionName=1.0.1, appVersionCode otomatis +1
scripts/twa-build.sh           # build ulang .aab/.apk dengan versi baru, unggah ke Play
```

> `scripts/twa-build.sh` selalu menyalin `twa-manifest.json` dari akar repo ke folder
> kerja `.twa-build/`, jadi naikkan versi lewat `scripts/twa-version.sh` (bukan
> `bubblewrap update` di folder kerja — perubahan di situ akan tertimpa saat build
> berikutnya). Bila ikon/pintasan web berubah dan ingin menyegarkan proyek TWA:
> `cd .twa-build && npx @bubblewrap/cli@latest update` lalu salin balik dengan
> `cp twa-manifest.json ../twa-manifest.json` sebelum memanggil `scripts/twa-build.sh`.

Perubahan isi web (tanpa ubah versi Android) cukup push ke `main` — aplikasi
terpasang selalu memuat versi web terbaru.

## Alternatif: PWABuilder (tanpa terminal)

Buka [pwabuilder.com](https://www.pwabuilder.com) → masukkan `https://azanusa.vercel.app`
→ **Package for stores → Android** → opsi *Signing key*: pilih **"Upload my own"
dengan `android.keystore`** (atau unduh paket baru dari PWABuilder, tapi wajib isi
SHA-256-nya ke assetlinks juga) → **Download** → hasil `.aab`/`.apk` setara Bubblewrap.
Tetap gunakan `com.azanusa.app` dan panduan langkah 3 & 7 di atas.

## Troubleshooting

| Gejala | Penyebab & solusi |
| --- | --- |
| Address bar muncul di aplikasi | `assetlinks.json` belum terisi benar / belum ter-deploy. Cek `curl -sI` harus `200` + `application/json`; fingerprint harus sama persis (huruf besar, dipisah titik dua) |
| Baris ke-2 (Play App Signing) belum ada | Isi dulu 1 fingerprint keystore; tambahkan SHA-256 app signing setelah aplikasi dibuat di Console |
| `bubblewrap build` gagal: JDK / Android SDK | Jalankan `npx @bubblewrap/cli@latest doctor`; terima penawaran unduhan otomatis, atau `bubblewrap updateConfig --jdkPath=... --androidSdkPath=...` |
| Gagal: password keystore | Set env `BUBBLEWRAP_KEYSTORE_PASSWORD` & `BUBBLEWRAP_KEY_PASSWORD` sebelum `scripts/twa-build.sh` |
| Izin lokasi tidak muncul di aplikasi (cari masjid / lacak otomatis mati) | Fitur `locationDelegation` wajib aktif — sudah disetel di `twa-manifest.json` → `features.locationDelegation.enabled: true`; bila tidak sengaja terhapus, kembalikan |
| Validasi PWA gagal di build | Sementara: `npx @bubblewrap/cli@latest build --skipPwaValidation` — tapi perbaiki penyebabnya (kriteria: manifest + SW + HTTPS + ikon 512) |
| Pengingat azan tidak muncul di dalam aplikasi Android | Relation `push_messaging` harus ada di `assetlinks.json` (sudah disiapkan, lihat langkah 3); di Android 13+ izin notifikasi diminta saat aplikasi pertama dibuka — pastikan pengguna mengizinkannya |
| Ikon launcher terpotong lingkaran | Jangan edit `maskable-*.png` manual — jalankan `python3 scripts/gen-pwa-icons.py` (zona aman dihitung otomatis) |
| Aplikasi terbuka putih/kosong | Cek proteksi deployment Vercel tidak aktif untuk domain produksi (status saat ini: publik, aman) |

## Checklist akhir

- [ ] `android.keystore` dibuat + dicadangkan (bukan di repo!)
- [ ] SHA-256 keystore terpasang di `public/.well-known/assetlinks.json`
- [ ] `https://azanusa.vercel.app/.well-known/assetlinks.json` → 200 + `application/json`
- [ ] `app-release-bundle.aab` terunggah ke Play Console
- [ ] SHA-256 App Signing dari Play Console juga terpasang di assetlinks
- [ ] APK pengujian: tanpa address bar, ikon & notifikasi azan jalan
