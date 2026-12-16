"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Compass, Smartphone, Navigation } from "lucide-react";
import { useAppStore } from "@/lib/store";
import { qiblaBearing, distanceToKaabaKm, compassDirection, KAABA_LAT, KAABA_LNG } from "@/lib/qibla";
import { EmptyState } from "./CalendarView";

interface OrientationEventWithCompass extends DeviceOrientationEvent {
  webkitCompassHeading?: number;
}

/**
 * Sudut rotasi layar saat ini (0/90/180/270) — mengikuti pengaturan
 * auto-rotate Android. Perlu dikoreksi ke heading karena sensor mengukur
 * terhadap orientasi alami perangkat (portrait), sedangkan yang dihadapi
 * pengguna adalah "atas layar".
 */
function screenAngle(): number {
  if (typeof window === "undefined") return 0;
  const so = (screen as Screen & { orientation?: ScreenOrientation }).orientation;
  if (so && typeof so.angle === "number") return so.angle;
  const w = window as unknown as { orientation?: number };
  if (typeof w.orientation === "number") return ((w.orientation % 360) + 360) % 360;
  return 0;
}

/** Selisih dua sudut diambil lewat lintasan terpendek (rentang -180..180) */
function wrapDelta(d: number): number {
  return ((d + 540) % 360) - 180;
}

export function QiblaView() {
  const location = useAppStore((s) => s.location);
  const [heading, setHeading] = useState<number | null>(null);
  const [sensorAbsolute, setSensorAbsolute] = useState(false);
  const [active, setActive] = useState(false);
  const [error, setError] = useState("");
  const displayRef = useRef<number | null>(null);
  const lastRawRef = useRef<{ base: number; angle: number } | null>(null);
  const absoluteSeenRef = useRef(false);

  const bearing = useMemo(
    () => (location ? qiblaBearing(location.lat, location.lng) : 0),
    [location]
  );
  const distance = useMemo(
    () => (location ? distanceToKaabaKm(location.lat, location.lng) : 0),
    [location]
  );

  /** Terapkan heading dasar (relatif orientasi portrait) + koreksi rotasi layar + penghalusan */
  const applyHeading = useCallback((base: number) => {
    const angle = screenAngle();
    lastRawRef.current = { base, angle };
    const raw = (base + angle) % 360;
    const prev = displayRef.current;
    if (prev !== null && Math.abs(wrapDelta(raw - prev)) < 0.5) return;
    const next = prev === null ? raw : (prev + wrapDelta(raw - prev) * 0.35 + 360) % 360;
    displayRef.current = next;
    setHeading(Math.round(next * 10) / 10);
  }, []);

  const startCompass = useCallback(async () => {
    setError("");
    if (typeof window === "undefined" || !("DeviceOrientationEvent" in window)) {
      setError("Perangkat/peramban tidak mendukung sensor kompas. Gunakan angka derajat dengan kompas fisik atau aplikasi peta.");
      return;
    }
    try {
      const DOE = window.DeviceOrientationEvent as unknown as {
        requestPermission?: () => Promise<string>;
      };
      if (typeof DOE?.requestPermission === "function") {
        const res = await DOE.requestPermission();
        if (res !== "granted") {
          setError("Izin sensor kompas ditolak.");
          return;
        }
      }
      displayRef.current = null;
      lastRawRef.current = null;
      absoluteSeenRef.current = false;
      setActive(true);
    } catch (e) {
      setError((e as Error).message);
    }
  }, []);

  useEffect(() => {
    if (!active) return;

    const extractBase = (e: DeviceOrientationEvent): number | null => {
      const wch = (e as OrientationEventWithCompass).webkitCompassHeading;
      if (typeof wch === "number" && !Number.isNaN(wch)) return wch;
      if (typeof e.alpha === "number" && !Number.isNaN(e.alpha)) {
        // alpha = sudut searah jarum jam dari utara → heading = 360 - alpha
        return (360 - (e.alpha % 360)) % 360;
      }
      return null;
    };

    // Prioritas: event ABSOLUT (utara magnetik sungguhan). Event biasa hanya
    // dipakai bila perangkat tidak mengirim event absolut sama sekali —
    // mencampur keduanya membuat jarum melompat antar basis berbeda.
    const onAbsolute = (ev: Event) => {
      if (!absoluteSeenRef.current) {
        absoluteSeenRef.current = true;
        setSensorAbsolute(true);
      }
      const base = extractBase(ev as DeviceOrientationEvent);
      if (base !== null) applyHeading(base);
    };
    const onRegular = (ev: Event) => {
      const e = ev as DeviceOrientationEvent;
      if (!e.absolute && absoluteSeenRef.current) return;
      const base = extractBase(e);
      if (base !== null) applyHeading(base);
    };

    // Layar dirotasi (auto-rotate Android) → hitung ulang dari data sensor terakhir
    const recompute = () => {
      const l = lastRawRef.current;
      if (l) applyHeading(l.base);
    };

    window.addEventListener("deviceorientationabsolute", onAbsolute, true);
    window.addEventListener("deviceorientation", onRegular, true);
    window.addEventListener("orientationchange", recompute);
    screen.orientation?.addEventListener?.("change", recompute);
    return () => {
      window.removeEventListener("deviceorientationabsolute", onAbsolute, true);
      window.removeEventListener("deviceorientation", onRegular, true);
      window.removeEventListener("orientationchange", recompute);
      screen.orientation?.removeEventListener?.("change", recompute);
    };
  }, [active, applyHeading]);

  if (!location) {
    return (
      <EmptyState
        icon={Compass}
        title="Arah Kiblat"
        text="Pilih wilayah terlebih dahulu untuk menghitung arah kiblat dari koordinat wilayah Anda."
      />
    );
  }

  const rotation = heading !== null ? bearing - heading : bearing;
  const deviation = Math.abs(wrapDelta(rotation));
  const aligned = heading !== null && deviation < 8;

  return (
    <div className="space-y-3">
      <section className="animate-fade-up rounded-2xl bg-gradient-to-br from-teal-deep to-emerald-az p-5 text-white shadow-md">
        <p className="text-[11px] text-white/70">Arah kiblat dari {location.name}</p>
        <p className="mt-1 text-3xl font-extrabold">
          {bearing.toFixed(1)}° <span className="text-base font-semibold text-gold-soft">{compassDirection(bearing)}</span>
        </p>
        <p className="mt-1 text-xs text-white/70">
          dari utara · {distance.toLocaleString("id-ID")} km ke Ka'bah
        </p>
      </section>

      <section className="rounded-2xl border border-border bg-card p-4 shadow-sm">
        <div className="relative mx-auto h-64 w-64">
          <div className="absolute inset-0 rounded-full border-4 border-border bg-gradient-to-b from-secondary to-card" />
          {["U", "T", "S", "B"].map((d, i) => (
            <span
              key={d}
              className="absolute text-xs font-bold text-muted-foreground"
              style={{
                top: i === 0 ? 8 : i === 2 ? undefined : "50%",
                bottom: i === 2 ? 8 : undefined,
                left: i === 3 ? 10 : i === 1 ? undefined : "50%",
                right: i === 1 ? 10 : undefined,
                transform: i === 0 || i === 2 ? "translateX(-50%)" : i === 1 || i === 3 ? "translateY(-50%)" : undefined,
              }}
            >
              {d}
            </span>
          ))}
          <div
            className="absolute inset-3 transition-transform duration-200"
            style={{ transform: `rotate(${rotation}deg)` }}
          >
            <div
              className={`absolute left-1/2 top-4 h-24 w-1.5 -translate-x-1/2 rounded-full ${
                aligned ? "bg-gold" : "bg-primary"
              }`}
              style={{ transformOrigin: "50% calc(96px + 1rem)" }}
            >
              <span className="absolute -top-2 left-1/2 h-4 w-4 -translate-x-1/2 rotate-45 rounded-sm bg-inherit" />
            </div>
            <span className="absolute left-1/2 top-2 -translate-x-1/2 text-[10px] font-black text-gold">
              KIBLAT
            </span>
          </div>
          <div className="absolute left-1/2 top-1/2 flex h-12 w-12 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border-4 border-card bg-teal-deep shadow">
            <span className="text-[9px] font-black text-gold-soft">KA'BAH</span>
          </div>
        </div>

        {!active && (
          <div className="mt-4">
            <button
              onClick={startCompass}
              className="mx-auto flex items-center gap-2 rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-primary-foreground shadow"
            >
              <Smartphone className="h-4 w-4" />
              Aktifkan kompas perangkat
            </button>
          </div>
        )}
        {active && (
          <div className="mt-4 space-y-1 text-center">
            <p className={`text-sm font-semibold ${aligned ? "text-primary" : "text-muted-foreground"}`}>
              {heading === null
                ? "Menunggu data sensor…"
                : aligned
                  ? "Sejajar: perangkat menghadap kiblat"
                  : `Arahkan perangkat hingga panah segaris dengan tanda KIBLAT (butuh ${bearing.toFixed(0)}° dari utara)`}
            </p>
            {heading !== null && (
              <p className="text-[11px] text-muted-foreground">
                Kompas: {heading.toFixed(0)}° ({compassDirection(heading)}) · selisih {deviation.toFixed(0)}°
              </p>
            )}
            <p className="text-[10px] text-muted-foreground/80">
              Sensor: {sensorAbsolute ? "kompas absolut (utara magnetik)" : "magnetometer standar"} ·{" "}
              {screenAngle() === 0 ? "orientasi tegak" : `layar diputar ${screenAngle()}° (dikoreksi)`}
            </p>
          </div>
        )}
        {error && <p className="mt-3 text-center text-xs text-destructive">{error}</p>}

        <p className="mt-4 flex items-start gap-1.5 border-t border-border pt-3 text-[11px] leading-relaxed text-muted-foreground">
          <Navigation className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          Perhitungan memakai azimut bulatan besar dari koordinat wilayah ke Ka'bah
          (21.4225°, 39.8262°). Kompas mengikuti rotasi layar (auto-rotate Android
          didukung). Akurasi magnetometer ponsel ±5–10° — bila arah tampak melenceng,
          kalibrasi dengan menggerakkan perangkat membentuk angka 8, jauhkan dari besi
          & elektronik. Utara magnetik dapat sedikit berbeda dari utara sejati
          (deklinasi). Tanpa sensor, gunakan angka derajat dengan kompas fisik.
        </p>
      </section>
    </div>
  );
}
