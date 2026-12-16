"use client";

import { useEffect } from "react";
import { registerAzanPeriodicSync } from "@/lib/notifications/push";

/** Registrasi Service Worker PWA + Periodic Background Sync (dipasang sekali) */
export function PwaRegister() {
  useEffect(() => {
    if (typeof window === "undefined") return;
    if (!("serviceWorker" in navigator)) return;
    const register = () => {
      navigator.serviceWorker
        .register("/sw.js", { scope: "/" })
        .then(() => registerAzanPeriodicSync())
        .catch((e) => console.warn("[pwa] SW gagal didaftarkan:", e?.message ?? e));
    };
    if (document.readyState === "complete") register();
    else window.addEventListener("load", register, { once: true });
  }, []);
  return null;
}
