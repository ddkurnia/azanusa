import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Kebijakan Privasi",
  description:
    "Kebijakan privasi AZANUSA — bagaimana aplikasi jadwal salat ini memproses lokasi, token notifikasi, dan preferensi Anda. Tanpa akun, tanpa iklan, tanpa pelacakan.",
};

const SECTIONS: { id: string; title: string; body: React.ReactNode }[] = [
  {
    id: "ringkasan",
    title: "1. Ringkasan Singkat",
    body: (
      <>
        <p>
          AZANUSA adalah aplikasi/PWA jadwal salat yang dapat dipakai{" "}
          <strong>tanpa membuat akun</strong> — tidak ada pendaftaran, email, nomor
          telepon, maupun kata sandi yang diminta. Kami tidak menjual data, tidak
          menampilkan iklan, dan tidak memasang alat pelacak pihak ketiga (Firebase
          Analytics maupun analitik lain <em>tidak aktif</em>).
        </p>
        <p>
          Data yang diproses terbatas pada hal yang diperlukan agar fitur jadwal salat,
          pengingat azan, arah kiblat, dan pencarian masjid berfungsi — rinciannya di
          bawah.
        </p>
      </>
    ),
  },
  {
    id: "data",
    title: "2. Data yang Diproses",
    body: (
      <>
        <h3 className="mt-4 font-semibold text-emerald-200">
          a. Wilayah yang Anda pilih (kabupaten/kota)
        </h3>
        <p>
          Wilayah (kode 4 digit, nama, provinsi, zona waktu) disimpan{" "}
          <strong>lokal di perangkat Anda</strong> (localStorage/IndexedDB) agar jadwal
          tampil cepat. Bila Anda <strong>mengaktifkan pengingat push</strong>, wilayah
          terpilih dan preferensi notifikasi (salat mana yang diingatkan, berapa menit
          sebelum azan) disimpan di database Firebase Firestore milik aplikasi agar
          pengingat bisa dikirim saat aplikasi tertutup. Data ini berupa kode wilayah
          administratif — <strong>bukan koordinat GPS Anda</strong>.
        </p>
        <h3 className="mt-4 font-semibold text-emerald-200">
          b. Token notifikasi (FCM)
        </h3>
        <p>
          Jika pengingat diaktifkan, perangkat menghasilkan token Firebase Cloud
          Messaging (FCM) yang disimpan di Firestore bersama status pengiriman
          (penanda agar satu azan tidak terkirim ganda). Token hanya digunakan untuk
          mengirim notifikasi jadwal salat yang Anda atur sendiri. Menonaktifkan
          pengingat pada pengaturan aplikasi akan menghentikan pengiriman.
        </p>
        <h3 className="mt-4 font-semibold text-emerald-200">
          c. Koordinat lokasi (GPS) — opsional dan sementara
        </h3>
        <p>
          Koordinat perangkat diminta <strong>hanya saat Anda membuka fitur
          “Masjid terdekat” atau arah kiblat otomatis</strong>, dan hanya dengan izin
          Anda. Koordinat dipakai sementara untuk: (1) mencari masjid melalui layanan
          data terbuka Overpass (OpenStreetMap) atau Photon (Komoot) — dari perangkat
          Anda langsung, atau melalui server AZANUSA sebagai cadangan; (2) perhitungan
          arah kiblat yang dilakukan sepenuhnya di perangkat. Koordinat{" "}
          <strong>tidak disimpan</strong> pada basis data aplikasi dan tidak dikaitkan
          dengan identitas apa pun; server hanya menyimpan hasil pencarian masjid dalam
          cache sementara (sekitar 20 menit, terikat bulat koordinat ≈1 km) demi
          kecepatan dan kehematan sumber daya.
        </p>
        <h3 className="mt-4 font-semibold text-emerald-200">
          d. Cache jadwal salat
        </h3>
        <p>
          Jadwal salat diambil dari penyedia data jadwal lalu di-cache (perangkat dan
          sisi server) agar hemat kuota dan tetap tampil saat luring. Cache tidak
          memuat data pribadi — hanya tanggal, wilayah, dan jam salat.
        </p>
      </>
    ),
  },
  {
    id: "tidak-dikumpulkan",
    title: "3. Data yang Tidak Kami Kumpulkan",
    body: (
      <ul className="list-disc space-y-1 pl-5">
        <li>Nama, email, nomor telepon, atau data kontak apa pun (tidak ada akun).</li>
        <li>Data keuangan / pembayaran.</li>
        <li>
          Riwayat aktivitas untuk iklan, profil iklan, atau pelacakan lintas
          aplikasi/situs.
        </li>
        <li>
          Konten yang Anda tulis (doa, zikir hanya fitur baca; tidak ada unggahan).
        </li>
        <li>Aplikasi terpasang, daftar kontak, foto, atau berkas di perangkat Anda.</li>
      </ul>
    ),
  },
  {
    id: "pihak-ketiga",
    title: "4. Layanan Pihak Ketiga yang Terlibat",
    body: (
      <ul className="list-disc space-y-1 pl-5">
        <li>
          <strong>Firebase (Google)</strong> — Cloud Messaging untuk notifikasi azan
          dan Firestore untuk menyimpan token/preferensi notifikasi. Kebijakan privasi
          Google: privacy.google.com.
        </li>
        <li>
          <strong>Overpass API (OpenStreetMap)</strong> dan{" "}
          <strong>Photon (Komoot)</strong> — pencarian masjid terdekat; menerima
          koordinat sementara hanya saat fitur dipakai.
        </li>
        <li>
          <strong>Vercel</strong> — hosting situs/API; memproses log teknis standar
          sesuai kebijakan Vercel.
        </li>
        <li>
          Penyedia data jadwal salat (termasuk API Kemenag bila tersedia) — menerima
          permintaan berisi wilayah/tanggal, tanpa data pribadi.
        </li>
      </ul>
    ),
  },
  {
    id: "penyimpanan-lokal",
    title: "5. Penyimpanan di Perangkat Anda",
    body: (
      <p>
        Preferensi (wilayah, tema, pengingat, cache jadwal) disimpan di penyimpanan
        lokal browser/aplikasi. Anda dapat menghapus semuanya kapan saja: lewat
        pengaturan situs di peramban (hapus data &amp; izin) atau dengan menghapus
        aplikasi AZANUSA dari perangkat.
      </p>
    ),
  },
  {
    id: "keamanan",
    title: "6. Keamanan",
    body: (
      <p>
        Seluruh komunikasi memakai HTTPS. Aturan akses basis data (firestore.rules)
        membatasi agar dokumen preferensi notifikasi hanya dapat dibaca/tulis oleh
        perangkat pemilik token. Kami tidak menyimpan rahasia apa pun dari perangkat
        Anda di server.
      </p>
    ),
  },
  {
    id: "hak",
    title: "7. Hak Anda",
    body: (
      <ul className="list-disc space-y-1 pl-5">
        <li>
          Menonaktifkan pengingat azan kapan saja di pengaturan notifikasi — token
          berhenti dipakai dan tidak ada data baru yang dikirim.
        </li>
        <li>
          Menghapus data lokal lewat pengaturan browser atau uninstal aplikasi.
        </li>
        <li>
          Meminta penghapusan data di Firestore (token &amp; preferensi) dengan
          menghubungi kami melalui kanal kontak di bawah — akan dihapus dalam waktu
          paling lama 30 hari.
        </li>
      </ul>
    ),
  },
  {
    id: "anak",
    title: "8. Pengguna Anak",
    body: (
      <p>
        AZANUSA tidak mengumpulkan data apa pun secara sadar dari anak di bawah 13
        tahun; aplikasi tidak meminta akun maupun data pribadi dari siapa pun,
        termasuk anak-anak.
      </p>
    ),
  },
  {
    id: "perubahan",
    title: "9. Perubahan Kebijakan",
    body: (
      <p>
        Bila praktik data berubah, halaman ini diperbarui dan tanggal di bawah
        disesuaikan. Perubahan materi (mis. mulai memakai analitik atau iklan) akan
        kami kabarkan melalui aplikasi sebelum berlaku.
      </p>
    ),
  },
  {
    id: "kontak",
    title: "10. Kontak",
    body: (
      <p>
        Pertanyaan, permintaan data, atau laporan privasi dapat disampaikan melalui
        pelacak isu repositori resmi proyek:{" "}
        <a
          href="https://github.com/ddkurnia/azanusa/issues"
          target="_blank"
          rel="noopener noreferrer"
          className="underline decoration-emerald-500 underline-offset-2 hover:text-emerald-200"
        >
          github.com/ddkurnia/azanusa/issues
        </a>
        .
      </p>
    ),
  },
];

export default function PrivasiPage() {
  return (
    <main className="min-h-screen bg-[#012e29] text-emerald-50">
      <div className="mx-auto w-full max-w-2xl px-5 py-10 sm:px-8 sm:py-14">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-400">
          AZANUSA
        </p>
        <h1 className="mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
          Kebijakan Privasi
        </h1>
        <p className="mt-3 text-sm text-emerald-200/80">
          Terakhir diperbarui: 15 Desember 2026 · Berlaku untuk azanusa.vercel.app
          dan aplikasi AZANUSA di Google Play (com.azanusa.app)
        </p>

        <div className="mt-8 space-y-8">
          {SECTIONS.map((s) => (
            <section
              key={s.id}
              id={s.id}
              className="rounded-2xl border border-emerald-900/60 bg-[#01322d]/70 p-5 shadow-sm sm:p-6"
            >
              <h2 className="text-lg font-bold text-emerald-100 sm:text-xl">
                {s.title}
              </h2>
              <div className="mt-3 space-y-3 text-[15px] leading-relaxed text-emerald-50/90 [&_strong]:text-emerald-100">
                {s.body}
              </div>
            </section>
          ))}
        </div>

        <p className="mt-10 text-center text-sm text-emerald-300/70">
          <Link
            href="/"
            className="underline decoration-emerald-600 underline-offset-4 hover:text-emerald-200"
          >
            ← Kembali ke aplikasi AZANUSA
          </Link>
        </p>
      </div>
    </main>
  );
}
