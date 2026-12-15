/**
 * E2E NotificationHealthBanner — verifikasi deteksi dini pengingat mati:
 *  A. permission default  → banner "belum diizinkan" + tombol Aktifkan
 *  B. klik Aktifkan (headless menolak) → banner berubah "Izin notifikasi MATI"
 *     (reaktif via PermissionStatus change — tanpa reload)
 *  C. "Cara memperbaiki" → panduan per platform tampil
 *  D. tutup (X) → banner hilang
 *  E. Browser.grantPermissions → banner hilang otomatis (granted → null)
 *
 * Jalankan: node scripts/e2e_banner_test.mjs
 */
import { spawn } from "node:child_process";

const PORT = 3101;
const BASE = `http://127.0.0.1:${PORT}`;
const CDP = "http://127.0.0.1:9226";
const CHROME = "/home/z/.cache/ms-playwright/chromium-1200/chrome-linux64/chrome";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (...a) => console.log("[e2e-banner]", ...a);

const server = spawn("bun", [".next/standalone/server.js"], {
  cwd: process.cwd(),
  env: { ...process.env, PORT: String(PORT), NODE_ENV: "production", DATABASE_URL: "file:./dev.db" },
  stdio: "ignore",
});
let chrome = null;
const cleanup = () => { try { chrome?.kill("SIGKILL"); } catch {} try { server.kill("SIGKILL"); } catch {} };
process.on("exit", cleanup);
process.on("SIGINT", () => { cleanup(); process.exit(1); });

let failures = [];
try {
  let ready = false;
  for (let i = 0; i < 30; i++) {
    try { const r = await fetch(BASE + "/"); if (r.ok) { ready = true; break; } } catch {}
    await sleep(500);
  }
  if (!ready) throw new Error("server tidak mau hidup");

  chrome = spawn(
    CHROME,
    ["--headless=new", "--remote-debugging-port=9226", "--no-sandbox", "--disable-dev-shm-usage",
     `--user-data-dir=/tmp/chrome-azanusa-banner-${Date.now()}`, "--window-size=390,844", "about:blank"],
    { stdio: "ignore" }
  );
  let ver = null;
  for (let i = 0; i < 20; i++) {
    try { ver = await (await fetch(CDP + "/json/version")).json(); break; } catch { await sleep(500); }
  }
  if (!ver) throw new Error("CDP tidak mau hidup");
  const targets = await (await fetch(CDP + "/json/list")).json();
  const page = targets.find((t) => t.type === "page") ?? targets[0];
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let mid = 0; const pending = new Map();
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
  const send = (method, params = {}) => new Promise((res) => { const i = ++mid; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
  const evalJs = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.result?.exceptionDetails) throw new Error("EVAL: " + (r.result.exceptionDetails.exception?.description ?? r.result.exceptionDetails.text));
    return r.result?.result?.value;
  };
  await send("Page.enable"); await send("Runtime.enable");

  // muat BASE + set lokasi + reload
  await send("Page.navigate", { url: BASE + "/" });
  for (let i = 0; i < 30; i++) { if (await evalJs("document.readyState") === "complete") break; await sleep(300); }
  await sleep(1200);
  await evalJs(`localStorage.setItem('azanusa-settings', JSON.stringify({state:{location:{code:'3171',name:'Jakarta Pusat',prov:'DKI Jakarta',lat:-6.1823,lng:106.8296,tz:'Asia/Jakarta'}},version:1}))`);
  await send("Page.navigate", { url: BASE + "/" });
  for (let i = 0; i < 30; i++) { if (await evalJs("document.readyState") === "complete") break; await sleep(300); }
  await sleep(2000);

  // ---------- A: default → banner "belum diizinkan" ----------
  const permA = await evalJs("Notification.permission");
  const bannerA = await evalJs(`(() => {
    const el = [...document.querySelectorAll('p')].find(p => p.textContent.includes('Notifikasi belum diizinkan'));
    return el ? 'TAMPIL' : 'TIDAK';
  })()`);
  log("A. perm:", permA, "| banner:", bannerA);
  if (bannerA !== "TAMPIL") failures.push("banner default tidak tampil");

  // ---------- B: klik Aktifkan → headless menolak → denied reaktif ----------
  const clicked = await evalJs(`(() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Aktifkan notifikasi')); if (b) { b.click(); return true; } return false; })()`);
  await sleep(1500);
  const permB = await evalJs("Notification.permission");
  const bannerB = await evalJs(`(() => {
    const el = [...document.querySelectorAll('p')].find(p => p.textContent.includes('Izin notifikasi MATI'));
    return el ? 'TAMPIL' : 'TIDAK';
  })()`);
  log("B. klik aktifkan:", clicked, "| perm:", permB, "| banner:", bannerB);
  if (permB !== "denied") failures.push("permission tidak berubah denied (headless auto-dismiss?)");
  if (bannerB !== "TAMPIL") failures.push("banner denied tidak tampil tanpa reload");

  // ---------- C: panduan pemulihan ----------
  const openHelp = await evalJs(`(() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Cara memperbaiki')); if (b) { b.click(); return true; } return false; })()`);
  await sleep(600);
  const help = await evalJs(`(() => {
    const ol = document.querySelector('ol');
    return ol && ol.textContent.includes('Notifikasi') ? 'TAMPIL' : 'TIDAK';
  })()`);
  log("C. panduan:", openHelp, "| daftar:", help);
  if (help !== "TAMPIL") failures.push("panduan pemulihan tidak tampil");

  // ---------- D: tutup banner ----------
  const closed = await evalJs(`(() => { const b = document.querySelector('button[aria-label="Tutup peringatan notifikasi"]'); if (b) { b.click(); return true; } return false; })()`);
  await sleep(600);
  const gone = await evalJs(`(() => { const el = [...document.querySelectorAll('p')].find(p => p.textContent.includes('Izin notifikasi MATI')); return el ? 'MASIH' : 'HILANG'; })()`);
  log("D. tutup:", closed, "| banner:", gone);
  if (gone !== "HILANG") failures.push("banner tidak hilang setelah ditutup");

  // ---------- E: grant → banner tetap hilang; reload → tidak muncul lagi ----------
  await send("Browser.grantPermissions", { permissions: ["notifications"], origin: BASE });
  await sleep(800);
  const permE = await evalJs("Notification.permission");
  await send("Page.navigate", { url: BASE + "/" });
  for (let i = 0; i < 30; i++) { if (await evalJs("document.readyState") === "complete") break; await sleep(300); }
  await sleep(2000);
  const bannerE = await evalJs(`(() => {
    const el = [...document.querySelectorAll('p')].find(p => p.textContent.includes('Izin notifikasi MATI') || p.textContent.includes('Notifikasi belum diizinkan'));
    return el ? 'MASIH' : 'HILANG';
  })()`);
  log("E. perm:", permE, "| banner setelah reload:", bannerE);
  if (permE !== "granted") failures.push("grant gagal");
  if (bannerE !== "HILANG") failures.push("banner muncul padahal permission granted");

  console.log("RESULT=" + (failures.length ? "FAIL: " + failures.join("; ") : "BANNER_OK"));
} catch (e) {
  console.log("[e2e-banner] GAGAL:", e.message);
  console.log("RESULT=E2E_ERROR");
} finally {
  cleanup();
}
