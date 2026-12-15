"use client";

/**
 * NotificationHealthBanner — deteksi dini penyebab "pengingat azan tidak muncul".
 *
 * Jalur pengingat lokal hanya berjalan bila Notification.permission === "granted";
 * jalur push cloud juga gagal tampil bila izin dicabut. Kedua kondisi ini
 * sebelumnya hanya diperingatkan di dalam halaman Pengaturan — pengguna umum
 * tidak pernah membukanya, sehingga pengingat mati diam-diam tanpa petunjuk.
 * Banner ini tampil di UI utama selama izin belum granted, lengkap dengan
 * panduan pemulihan per platform. Dapat ditutup per sesi (tidak persisten —
 * penting agar tetap muncul setiap aplikasi dibuka selama belum dipulihkan).
 */

import { useState } from "react";
import { BellOff, ChevronDown, ChevronUp, X } from "lucide-react";
import { useNotificationPermission, useNotifications } from "@/hooks/use-notifications";
import { useAppStore } from "@/lib/store";

const HELP_STEPS: Record<"android" | "desktop" | "ios", string[]> = {
  android: [
    "Chrome: ketuk ikon gembok / ⊘ di address bar → Izin → Notifikasi → Izinkan.",
    "PWA terpasang: tahan ikon AZANUSA → Info aplikasi → Notifikasi → aktifkan (wajib di Android 13+).",
    "Matikan juga optimasi baterai untuk aplikasi bila pengingat di latar belakang tidak muncul.",
  ],
  desktop: [
    "Ketuk ikon gembok / ⊘ di address bar → Izin untuk situs ini → Notifikasi → Izinkan.",
    "Muat ulang halaman setelah mengubah izin.",
  ],
  ios: [
    "iOS Safari mendukung notifikasi web mulai iOS 16.4 — tambahkan AZANUSA ke Home Screen dulu.",
    "Lalu buka Pengaturan iOS → AZANUSA → Notifikasi → Izinkan.",
  ],
};

export function NotificationHealthBanner() {
  const permission = useNotificationPermission();
  const location = useAppStore((s) => s.location);
  const [dismissed, setDismissed] = useState(false);
  const [showHelp, setShowHelp] = useState(false);
  const [requesting, setRequesting] = useState(false);
  const { requestPermission } = useNotifications();

  if (!location || dismissed) return null;
  if (permission === "granted" || permission === "unsupported") return null;

  const ua = typeof navigator !== "undefined" ? navigator.userAgent : "";
  const platform: "android" | "desktop" | "ios" = /iPhone|iPad|iPod/i.test(ua)
    ? "ios"
    : /Android/i.test(ua)
      ? "android"
      : "desktop";
  const steps = HELP_STEPS[platform];

  const deny = permission === "denied";

  async function handleActivate() {
    setRequesting(true);
    try {
      await requestPermission();
    } finally {
      setRequesting(false);
    }
  }

  return (
    <div className="mx-auto w-full max-w-xl px-3 pt-3">
      <div
        role="status"
        className={`rounded-2xl border p-3 shadow-sm ${
          deny
            ? "border-amber-400/50 bg-amber-400/10"
            : "border-primary/40 bg-primary/10"
        }`}
      >
        <div className="flex items-start gap-2">
          <BellOff className="mt-0.5 h-5 w-5 shrink-0 text-amber-300" />
          <div className="min-w-0 flex-1">
            <p className="text-sm font-bold leading-snug text-amber-100">
              {deny
                ? "Izin notifikasi MATI — pengingat azan tidak akan muncul"
                : "Notifikasi belum diizinkan — pengingat azan belum aktif"}
            </p>
            <p className="mt-1 text-xs leading-relaxed text-white/75">
              {deny
                ? "AZANUSA tidak dapat menampilkan pengingat sebelum azan maupun saat azan tiba sampai izin dipulihkan."
                : "Izinkan notifikasi agar pengingat sebelum azan dan azan tepat waktu dapat tampil."}
            </p>

            {!deny && (
              <button
                onClick={handleActivate}
                disabled={requesting}
                className="mt-2 rounded-lg bg-gradient-to-b from-[#ffd95c] to-[#f5c542] px-4 py-2 text-xs font-extrabold text-[#01322d] shadow transition hover:brightness-105 disabled:opacity-60"
              >
                {requesting ? "Meminta izin…" : "Aktifkan notifikasi"}
              </button>
            )}

            <button
              onClick={() => setShowHelp((v) => !v)}
              className="mt-2 flex items-center gap-1 text-xs font-semibold text-amber-200 underline underline-offset-2"
              aria-expanded={showHelp}
            >
              {showHelp ? "Tutup panduan" : "Cara memperbaiki"}
              {showHelp ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
            </button>
            {showHelp && (
              <ol className="mt-2 list-decimal space-y-1 pl-5 text-xs leading-relaxed text-white/85">
                {steps.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ol>
            )}
          </div>
          <button
            onClick={() => setDismissed(true)}
            aria-label="Tutup peringatan notifikasi"
            className="rounded p-1 text-white/60 hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
