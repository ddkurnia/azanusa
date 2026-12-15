/**
 * E2E jalur NOTIFIKASI LOKAL AZANUSA (app terbuka) — tanpa menyentuh produksi.
 *
 * Skenario (mereplikasi keluhan "notifikasi tidak muncul saat menjelang azan
 * dan saat azan tiba"):
 *  1. Chrome headless + Browser.grantPermissions(notifications) via CDP.
 *  2. Suntik localStorage:
 *     - azanusa-settings (lokasi Jakarta Pusat 3171, mode azan, before 10 mnt)
 *     - azanusa-schedule-cache = jadwal PALSU: zuhur = now+3 mnt, magrib =
 *       now+2 mnt (keduanya "menjelang"/tepat selama uji berlangsung).
 *  3. Muat ulang dengan request /api/prayer-times DIBLOKIR (CDP Fetch) —
 *     aplikasi jatuh ke cache offline yang disuntik (jalur persis dipakai
 *     NotificationTicker: schedule → checkAndNotify tiap 15 dtk).
 *  4. Patch reg.showNotification → rekaman __notifLog.
 *  5. Tunggu maks ~4,5 menit; verifikasi:
 *     - notifikasi "before" (zuhur/magrib N menit lagi)
 *     - notifikasi "main" (Waktunya salat Zuhur / Magrib)
 *     - localStorage azanusa-fired memuat key main+audio
 *
 * Jalankan: node scripts/e2e_local_alarm_test.mjs
 */
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";

const PORT = 3100;
const BASE = `http://127.0.0.1:${PORT}`;
const CDP = "http://127.0.0.1:9224";
const CHROME = "/home/z/.cache/ms-playwright/chromium-1200/chrome-linux64/chrome";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (...a) => console.log("[e2e-local]", ...a);

const server = spawn("bun", [".next/standalone/server.js"], {
  cwd: process.cwd(),
  env: { ...process.env, PORT: String(PORT), NODE_ENV: "production", DATABASE_URL: "file:./dev.db" },
  stdio: "ignore",
});
let chrome = null;
const cleanup = () => { try { chrome?.kill("SIGKILL"); } catch {} try { server.kill("SIGKILL"); } catch {} };
process.on("exit", cleanup);
process.on("SIGINT", () => { cleanup(); process.exit(1); });

const deadline = Date.now() + 320_000; // batas total uji ~5,5 menit
let failures = [];

try {
  // ---------- tunggu server & CDP ----------
  let ready = false;
  for (let i = 0; i < 30; i++) {
    try { const r = await fetch(BASE + "/"); if (r.ok) { ready = true; break; } } catch {}
    await sleep(500);
  }
  if (!ready) throw new Error("server standalone tidak mau hidup");
  log("server siap di", BASE);

  chrome = spawn(
    CHROME,
    ["--headless=new", "--remote-debugging-port=9224", "--no-sandbox", "--disable-dev-shm-usage",
     `--user-data-dir=/tmp/chrome-azanusa-local-${Date.now()}`, "--window-size=390,844",
     "--autoplay-policy=no-user-gesture-required", "about:blank"],
    { stdio: "ignore" }
  );

  let ver = null;
  for (let i = 0; i < 20; i++) {
    try { ver = await (await fetch(CDP + "/json/version")).json(); break; } catch { await sleep(500); }
  }
  if (!ver) throw new Error("CDP tidak mau hidup");
  log("Chrome", ver.Browser);

  const targets = await (await fetch(CDP + "/json/list")).json();
  const page = targets.find((t) => t.type === "page") ?? targets[0];
  if (!page?.webSocketDebuggerUrl) throw new Error("target page tidak ditemukan: " + JSON.stringify(targets.map((t) => t.url)));
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let mid = 0; const pending = new Map(); const eventWaiters = [];
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method) for (const w of eventWaiters) w(m);
  };
  const send = (method, params = {}) => new Promise((res) => { const i = ++mid; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
  const evalJs = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error("EVAL: " + (r.result.exceptionDetails.exception?.description ?? r.result.exceptionDetails.text));
    return r.result?.result?.value;
  };
  await send("Page.enable"); await send("Runtime.enable");

  // ---------- muat halaman BASE dulu (origin yang di-grant) ----------
  await send("Page.navigate", { url: BASE + "/" });
  for (let i = 0; i < 30; i++) { if (await evalJs("document.readyState") === "complete") break; await sleep(300); }
  await sleep(1200);

  // ---------- grant notifications (session dulu, fallback browser context) ----------
  const g = await send("Browser.grantPermissions", { permissions: ["notifications"], origin: BASE });
  await sleep(400);
  let perm = await evalJs("Notification.permission");
  log("grant page-session:", g.error ? JSON.stringify(g.error) : "ok", "| perm:", perm);
  if (perm !== "granted") {
    const bws = new WebSocket(ver.webSocketDebuggerUrl);
    await new Promise((res, rej) => { bws.onopen = res; bws.onerror = rej; });
    const tgt = await new Promise((res) => {
      bws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id === 1) res(m); };
      bws.send(JSON.stringify({ id: 1, method: "Target.getTargets", params: {} }));
    });
    const me = tgt.result?.targetInfos?.find((t) => t.targetId === page.targetId);
    const ctxId = me?.browserContextId;
    const ok = await new Promise((res) => {
      bws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id === 2) res(m); };
      bws.send(JSON.stringify({ id: 2, method: "Browser.grantPermissions",
        params: { permissions: ["notifications"], origin: BASE, ...(ctxId ? { browserContextId: ctxId } : {}) } }));
    });
    bws.close();
    await sleep(400);
    perm = await evalJs("Notification.permission");
    log("grant fallback (ctx " + (ctxId ?? "-") + "):", ok.error ? JSON.stringify(ok.error) : "ok", "| perm:", perm);
  }
  if (perm !== "granted") throw new Error("permission notifications tidak granted: " + perm);
  log("permission:", perm);

  // ---------- tunggu SW aktif ----------
  await send("Page.navigate", { url: BASE + "/" });
  for (let i = 0; i < 30; i++) { if (await evalJs("document.readyState") === "complete") break; await sleep(300); }
  for (let i = 0; i < 20; i++) {
    const reg = await evalJs(`!!navigator.serviceWorker.controller || (navigator.serviceWorker.getRegistration ? 'checking' : 'none')`);
    const has = await evalJs(`(async () => { const r = await navigator.serviceWorker.getRegistration('/'); return r ? 'yes' : 'no'; })()`);
    if (has === "yes") { log("SW ter-install"); break; }
    await sleep(500);
  }

  // ---------- sunting localStorage: settings + cache jadwal palsu ----------
  const injected = await evalJs(`(() => {
    const now = Date.now();
    const mk = (offsetMin) => new Date(now + offsetMin * 60000).toISOString();
    const disp = (offsetMin, tzOff) => {
      const d = new Date(now + offsetMin * 60000 + tzOff * 3600000);
      return String(d.getUTCHours()).padStart(2,'0') + ':' + String(d.getUTCMinutes()).padStart(2,'0');
    };
    const dToday = new Date(now + 7 * 3600000).toISOString().slice(0, 10);  // WIB = UTC+7
    const dTomor = new Date(now + 7 * 3600000 + 86400000).toISOString().slice(0, 10);
    const region = { code: '3171', name: 'Jakarta Pusat', provCode: '31', prov: 'DKI Jakarta', lat: -6.1823, lng: 106.8296, tz: 'Asia/Jakarta' };
    const sched = (date, zMin, mMin) => ({
      region, date, timezone: 'Asia/Jakarta',
      times: [
        { key: 'subuh',  utcISO: mk(zMin + 300), display: disp(zMin + 300, 7) },
        { key: 'zuhur',  utcISO: mk(zMin),       display: disp(zMin, 7) },
        { key: 'asar',   utcISO: mk(zMin + 100), display: disp(zMin + 100, 7) },
        { key: 'magrib', utcISO: mk(mMin),       display: disp(mMin, 7) },
        { key: 'isya',   utcISO: mk(mMin + 80),  display: disp(mMin + 80, 7) },
      ],
      extras: [
        { key: 'imsak',  utcISO: mk(zMin - 10),  display: disp(zMin - 10, 7) },
        { key: 'terbit', utcISO: mk(zMin + 85),  display: disp(zMin + 85, 7) },
      ],
      source: { id: 'astronomical', label: 'Uji lokal', official: false, verified: false, note: 'cache palsu e2e' },
      syncedAt: new Date(now).toISOString(),
      cache: 'none',
    });
    const cache = {};
    cache['3171|' + dToday] = sched(dToday, 3, 2);        // zuhur +3 mnt, magrib +2 mnt
    cache['3171|' + dTomor] = sched(dTomor, 300, 360);    // jauh — tidak memicu
    localStorage.setItem('azanusa-schedule-cache', JSON.stringify(cache));
    localStorage.setItem('azanusa-settings', JSON.stringify({
      state: { location: region, dataSource: 'auto', pushEnabled: false, volume: 0.8,
        notifications: Object.fromEntries(['subuh','zuhur','asar','magrib','isya'].map(k => [k, { mode: 'azan', beforeMinutes: 10 }])) },
      version: 1,
    }));
    localStorage.removeItem('azanusa-fired');
    return JSON.stringify({ dToday, dTomor, zuhur: disp(3, 7), magrib: disp(2, 7) });
  })()`);
  log("injeksi:", injected);

  // ---------- blokir /api/prayer-times DI HALAMAN (override fetch sebelum app jalan).
  // Catatan: request API diteruskan sw.js (network-first) sehingga intersepsi CDP
  // Fetch di sesi halaman TIDAK melihatnya — override window.fetch memangkas SW.
  await send("Page.addScriptToEvaluateOnNewDocument", { source: `
    const __of = window.fetch.bind(window);
    window.fetch = (input, init) => {
      const u = typeof input === 'string' ? input : (input && input.url) || '';
      if (u.includes('/api/prayer-times')) return Promise.reject(new TypeError('blocked-by-e2e'));
      return __of(input, init);
    };
  ` });
  await send("Page.navigate", { url: BASE + "/" });
  for (let i = 0; i < 30; i++) { if (await evalJs("document.readyState") === "complete") break; await sleep(300); }
  await sleep(2000);

  // ---------- verifikasi cache palsu benar-benar dipakai (jam magrib palsu tampil) ----------
  const usesCache = await evalJs(`(() => {
    const all = JSON.parse(localStorage.getItem('azanusa-schedule-cache') || '{}');
    const dToday = Object.keys(all).sort()[0];
    const m = all[dToday]?.times?.find((t) => t.key === 'magrib')?.display ?? '';
    return JSON.stringify({ display: m, tampil: document.body.innerText.includes(m) });
  })()`);
  const uc = JSON.parse(usesCache);
  if (!uc.tampil) throw new Error("API jadwal tidak terblokir — cache palsu tidak dipakai (uji tidak valid)");
  log("cache palsu dipakai (Magrib", uc.display, "tampil)");

  // ---------- splash ----------
  const splash = await evalJs(`(() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Mulai Sekarang')); if (b) { b.click(); return true; } return false; })()`);
  log("splash 'Mulai Sekarang':", splash);
  await sleep(1500);

  // ---------- verifikasi jadwal dari cache dipakai ----------
  const schedInfo = await evalJs(`(() => {
    const all = JSON.parse(localStorage.getItem('azanusa-schedule-cache') || '{}');
    const keys = Object.keys(all);
    return JSON.stringify({ keys, sumber: 'cache' });
  })()`);
  log("cache:", schedInfo);

  // ---------- patch showNotification ----------
  const patched = await evalJs(`navigator.serviceWorker.ready.then(reg => {
    if (!window.__notifLog) { window.__notifLog = []; const o = reg.showNotification.bind(reg);
      reg.showNotification = (...a) => { window.__notifLog.push(a[0] + ' || ' + (a[1]?.body ?? '')); return o(...a); }; }
    return 'patched';
  })`);
  log("patch showNotification:", patched);

  // ---------- poll sampai magrib palsu + 1 menit ----------
  const zuhurAt = Date.now() + 3 * 60000;
  const magribAt = Date.now() + 2 * 60000;
  let notifLog = []; let fired = null; let permNow = null;
  while (Date.now() < deadline && Date.now() < zuhurAt + 90_000) {
    await sleep(5000);
    notifLog = JSON.parse((await evalJs("JSON.stringify(window.__notifLog || [])")) ?? "[]");
    fired = await evalJs("localStorage.getItem('azanusa-fired')");
    permNow = await evalJs("Notification.permission");
    if (notifLog.filter((t) => t.includes("Waktunya")).length >= 2) break;
  }
  log("permission akhir:", permNow);
  log("__notifLog:", JSON.stringify(notifLog, null, 1));
  log("azanusa-fired:", fired);

  // ---------- screenshot ----------
  const shot = await send("Page.captureScreenshot", { format: "png" });
  if (shot.result?.data) { writeFileSync("/tmp/e2e-local-alarm.png", Buffer.from(shot.result.data, "base64")); log("screenshot: /tmp/e2e-local-alarm.png"); }

  // ---------- hentikan intersepsi lalu penilaian ----------
  const hasBeforeMagrib = notifLog.some((t) => t.includes("Pengingat") && t.includes("Magrib"));
  const hasBeforeZuhur  = notifLog.some((t) => t.includes("Pengingat") && t.includes("Zuhur"));
  const hasMainMagrib = notifLog.some((t) => t.includes("Waktunya salat Magrib"));
  const hasMainZuhur  = notifLog.some((t) => t.includes("Waktunya salat Zuhur"));
  const firedObj = JSON.parse(fired ?? "{}");
  const firedKeys = Object.keys(firedObj);
  log("ringkasan: before(Magrib)=" + hasBeforeMagrib, "before(Zuhur)=" + hasBeforeZuhur,
      "main(Magrib)=" + hasMainMagrib, "main(Zuhur)=" + hasMainZuhur,
      "firedKey=" + firedKeys.length);
  if (!hasBeforeMagrib) failures.push("notifikasi BEFORE magrib tidak muncul");
  if (!hasMainMagrib) failures.push("notifikasi MAIN magrib tidak muncul");
  if (!hasBeforeZuhur) failures.push("notifikasi BEFORE zuhur tidak muncul");
  if (!hasMainZuhur) failures.push("notifikasi MAIN zuhur tidak muncul");
  if (!firedKeys.some((k) => k.endsWith(":main"))) failures.push("azanusa-fired tidak memuat key main");
  if (!firedKeys.some((k) => k.endsWith(":audio"))) failures.push("azanusa-fired tidak memuat key audio (playAzan/playChime dipanggil?)");

  console.log("RESULT=" + (failures.length ? "FAIL: " + failures.join("; ") : "LOCAL_ALARM_OK"));
} catch (e) {
  console.log("[e2e-local] GAGAL:", e.message);
  console.log("RESULT=E2E_ERROR");
  failures.push(e.message);
} finally {
  cleanup();
}
