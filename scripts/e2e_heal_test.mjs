/**
 * E2E uji pulih-otomatis (anti-deadlock) push AZANUSA di produksi.
 *
 * Skenario = replika persis regresi nyata:
 *  1. Perangkat push aktif (profil persisten dari e2e_push_test2).
 *  2. Server "mematikan" perangkat: pushEnabled=false + pushDisabledReason
 *     (ditulis via Firestore REST memakai token auth aplikasi di localStorage,
 *     mematuhi firestore.rules: hanya pemilik dokumen yang boleh menulis).
 *  3. Aplikasi dibuka ulang → refreshPushToken otomatis harus menyalakan ulang
 *     perangkat (pushEnabled=true, reason terhapus).
 *  4. Verifikasi akhir: dokumen kembali aktif.
 * Jalankan: NODE_PATH=$(npm root -g) node scripts/e2e_heal_test.mjs
 */
import { chromium } from "playwright";

const BASE = "https://azanusa.vercel.app";
const API_KEY = "AIzaSyBlfeY4i5IpUnF9sj04EUrBdQ7krIltypg"; // config publik client (sw.js/client.ts)
const PROJECT = "azanusa";
const log = (...a) => console.log("[heal-e2e]", ...a);

const context = await chromium.launchPersistentContext("/tmp/pw-profile-azanusa-e2e", {
  headless: true,
  channel: "chromium",
  viewport: { width: 412, height: 915 },
  isMobile: true,
  hasTouch: true,
});
await context.grantPermissions(["notifications"], { origin: BASE });
const page = context.pages()[0] ?? (await context.newPage());
page.on("pageerror", (e) => log("pageerror:", String(e).slice(0, 200)));

/** Ambil uid + ID token dari sesi auth Firebase aplikasi (IndexedDB v10/v11) */
async function getAuth(page) {
  return page.evaluate((apiKey) => {
    const readIdb = () =>
      new Promise((resolve, reject) => {
        const req = indexedDB.open("firebaseLocalStorageDb", 1);
        req.onsuccess = () => {
          try {
            const db = req.result;
            const tx = db.transaction("firebaseLocalStorage", "readonly");
            const store = tx.objectStore("firebaseLocalStorage");
            const getAll = store.getAll();
            getAll.onsuccess = () => resolve(getAll.result ?? []);
            getAll.onerror = () => reject(getAll.error);
          } catch (e) {
            reject(e);
          }
        };
        req.onerror = () => reject(req.error);
      });
    return readIdb().then((rows) => {
      for (const r of rows) {
        const v = r?.value;
        if (v && v.stsTokenManager?.accessToken && v.uid) {
          return { uid: v.uid, token: v.stsTokenManager.accessToken };
        }
      }
      // fallback SDK v8 (localStorage)
      const raw = localStorage.getItem(`firebase:authUser:${apiKey}:[DEFAULT]`);
      if (raw) {
        const j = JSON.parse(raw);
        if (j.uid && j.stsTokenManager?.accessToken) return { uid: j.uid, token: j.stsTokenManager.accessToken };
      }
      return null;
    });
  }, API_KEY);
}

/** Baca/Tulis dokumen users/{uid} via Firestore REST (Bearer = ID token) */
async function restDoc(page, method, patchFields) {
  const auth = await getAuth(page);
  if (!auth?.token) throw new Error("token auth tidak ditemukan di localStorage");
  const url = `https://firestore.googleapis.com/v1/projects/${PROJECT}/databases/(default)/documents/users/${auth.uid}`;
  const body = patchFields
    ? {
        fields: Object.fromEntries(
          Object.entries(patchFields).map(([k, v]) => [
            k,
            v === null ? { nullValue: null } : typeof v === "boolean" ? { booleanValue: v } : { stringValue: v },
          ])
        ),
      }
    : undefined;
  const res = await page.evaluate(
    async ({ url, method, body, token }) => {
      const r = await fetch(url, {
        method,
        headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
        body: body ? JSON.stringify(body) : undefined,
      });
      const text = await r.text();
      return { status: r.status, text: text.slice(0, 20000) };
    },
    { url, method, body, token: auth.token }
  );
  return res;
}

// --- 0. Buka aplikasi: pastikan profil masih terdaftar push -------------------
await page.goto(BASE, { waitUntil: "domcontentloaded" });
await page.waitForTimeout(5000);
const boot = await restDoc(page, "GET");
if (boot.status !== 200) throw new Error(`dokumen awal tidak terbaca: ${boot.status} ${boot.text}`);
const enabled0 = boot.text.includes('"pushEnabled"') && boot.text.includes("true");
log("dokumen awal terbaca — pushEnabled=true:", enabled0);
if (!enabled0) throw new Error("profil uji tidak dalam keadaan push aktif — jalankan e2e_push_test2.mjs dulu");

// --- 1. Simulasi server mematikan token (persis disableDeadDevice) ------------
const dis = await restDoc(page, "PATCH", {
  pushEnabled: false,
  pushDisabledReason: "Token FCM tidak valid — buka aplikasi dan nyalakan ulang Push notifikasi.",
});
log("simulasi disable:", dis.status, dis.status === 200 ? "OK" : dis.text);

// --- 2. Muat ulang aplikasi; refreshPushToken harus pulih dalam ±10 dtk -------
await page.goto(BASE, { waitUntil: "domcontentloaded" });
log("aplikasi dimuat ulang — menunggu pulih otomatis (maks 30 dtk)…");
let healed = false;
for (let i = 0; i < 10; i++) {
  await page.waitForTimeout(3000);
  const now = await restDoc(page, "GET");
  const on = now.text.includes('"pushEnabled"') && now.text.includes("true");
  const noReason = !now.text.includes("pushDisabledReason");
  if (on && noReason) {
    healed = true;
    log(`pulih terdeteksi pada detik ~${(i + 1) * 3}: pushEnabled=true, reason terhapus`);
    break;
  }
  log(`detik ~${(i + 1) * 3}: enabled=${on} reasonTerhapus=${noReason}`);
}

// --- 3. Kesimpulan -------------------------------------------------------------
const msg = await page.evaluate(() => document.body.innerText.match(/Push [^\n]{0,90}/)?.[0] ?? "-");
log("teks status di UI:", msg);
log(healed ? "E2E LOLOS: perangkat pulih otomatis (anti-deadlock bekerja)" : "E2E GAGAL: perangkat TIDAK pulih otomatis");
await page.screenshot({ path: "/tmp/render/e2e-heal.png" });
await context.close();
process.exit(healed ? 0 : 1);
