#!/usr/bin/env python3
"""Pindai seluruh 514 kab/kota: pecahkan titik referensi Kemenag implisit
   dari selisih (tabel resmi via myQuran mirror) vs hisab aplikasi.

Metode:
  - Port mesin astronomis src/lib/prayer/calculation.ts ke Python (identik).
  - Untuk tiap region, grid-search offset (dlat, dlng) di sekeliling koordinat
    regions.json; prediksi tabel = astro(lat+dlat, lng+dlng) + ihtiyat Kemenag
    (subuh/terbit/zuhur/asar/magrib/isya = +2/-2/+2/+2/+2/+2 menit).
  - Titik prediksi terbaik (min RMS residu) = titik referensi Kemenag implisit.
  - Jarak titik implisit vs koordinat regions.json besar => koordinat salah.

Output: scripts/coord-scan.json
"""
import json, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
TODAY = "2026-12-18"

DEG = math.pi / 180

def julian_day(date_iso):
    y, m, d = map(int, date_iso.split("-"))
    if m <= 2:
        y -= 1; m += 12
    a = math.floor(y / 100)
    b = 2 - a + math.floor(a / 4)
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5

def sun_position(jd):
    d = jd - 2451545.0
    g = (357.529 + 0.98560028 * d) % 360
    q = (280.459 + 0.98564736 * d) % 360
    l = (q + 1.915 * math.sin(g * DEG) + 0.02 * math.sin(2 * g * DEG)) % 360
    e = 23.439 - 0.00000036 * d
    decl = math.asin(math.sin(e * DEG) * math.sin(l * DEG)) / DEG
    ra = math.atan2(math.cos(e * DEG) * math.sin(l * DEG), math.cos(l * DEG)) / DEG
    eqt = (q - ra) / 15
    if eqt > 12: eqt -= 24
    if eqt < -12: eqt += 24
    return decl, eqt

def hour_angle(alt, lat, decl):
    cos_h = (math.sin(alt * DEG) - math.sin(lat * DEG) * math.sin(decl * DEG)) / (
        math.cos(lat * DEG) * math.cos(decl * DEG))
    if cos_h < -1 or cos_h > 1:
        return None
    return math.acos(cos_h) / DEG

def astro_times(date_iso, lat, lng):
    """Detik-ke-menit lokal: kembalikan dict waktu (menit lokal 0..1440, float)."""
    jd = julian_day(date_iso)
    decl, eqt = sun_position(jd)
    y, mo, d = map(int, date_iso.split("-"))
    dhuhr_utc_h = 12 - lng / 15 - eqt
    dhuhr_min = dhuhr_utc_h * 60  # menit "UTC-solar" dari tengah malam UT
    h = lambda alt: hour_angle(alt, lat, decl)
    h_fajr = h(-20.0); h_sun = h(-0.833); h_isya = h(-18.0)
    asr_alt = math.atan(1 / (1 + math.tan(abs(lat - decl) * DEG))) / DEG
    h_asr = h(asr_alt)
    if None in (h_fajr, h_sun, h_isya, h_asr):
        return None
    return {
        "subuh": dhuhr_min - (h_fajr / 15) * 60,
        "terbit": dhuhr_min - (h_sun / 15) * 60,
        "zuhur": dhuhr_min,
        "asar": dhuhr_min + (h_asr / 15) * 60,
        "magrib": dhuhr_min + (h_sun / 15) * 60,
        "isya": dhuhr_min + (h_isya / 15) * 60,
    }

TZ_OFF = {"Asia/Jakarta": 7, "Asia/Makassar": 8, "Asia/Jayapura": 9}
IHT = {"subuh": 2, "terbit": -2, "zuhur": 2, "asar": 2, "magrib": 2, "isya": 2}
KEYS = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]

def hhmm_to_min(s):
    h, m = s.split(":")[:2]
    return int(h) * 60 + int(m)

def fit_offset(astro_app, table_min, lat0, lng0, off):
    """Grid search offset relatif; kembalikan (dlat, dlng, rms, residu)."""
    best = None
    # kisi: -2.0..2.0 derajat langkah 0.05 (~5.5 km) — cukup utk salah-entitas besar
    steps = [round(-2.0 + 0.05 * i, 2) for i in range(81)]
    for dlat in steps:
        for dlng in steps:
            cand = astro_times(TODAY, lat0 + dlat, lng0 + dlng)
            if cand is None:
                continue
            ss = 0.0
            res = {}
            for k in KEYS:
                pred = (cand[k] + off * 60 + IHT[k]) % 1440
                diff = ((pred - table_min[k] + 720) % 1440) - 720
                res[k] = diff
                ss += diff * diff
            rms = math.sqrt(ss / len(KEYS))
            if best is None or rms < best[2]:
                best = (dlat, dlng, rms, res)
    return best

def main():
    regions = {r["code"]: r for r in json.load(open(f"{PROJ}/src/data/regions.json"))["regencies"]}
    app = json.load(open(f"{HERE}/validate-app.json"))
    mirror = json.load(open(f"{HERE}/validate-mirror.json"))
    match = json.load(open(f"{HERE}/validate-match.json"))["map"]

    # verifikasi port mesin: bandingkan astro() dgn jadwal produksi (sumber astronomical)
    bad_port = []
    for code, r in list(regions.items()):
        a = app.get(code, {})
        if "times" not in a or a.get("source") != "astronomical":
            continue
        off = TZ_OFF[r["tz"]]
        local = {}
        for k in KEYS:
            iso = a["times"].get(k) or a["extras"].get(k)
            utc_min = int(iso[11:13]) * 60 + int(iso[14:16])
            local[k] = (utc_min + off * 60) % 1440
        mine = astro_times(TODAY, r["lat"], r["lng"])
        worst = max(abs(((mine[k] + off * 60 - local[k] + 720) % 1440) - 720) for k in KEYS)
        if worst > 1.01:
            bad_port.append((code, r["name"], worst))
    print(f"verifikasi port mesin: {len(bad_port)} deviasi >1 menit")
    for c, n, w in bad_port[:8]:
        print(f"  {c} {n} worst={w:.2f}")

    out, n_ok = [], 0
    for code, r in regions.items():
        m = mirror.get(code, {})
        mm = match.get(code, {})
        if "jadwal" not in m or not mm.get("kotaId"):
            continue
        table = {}
        mk = {"subuh": "subuh", "terbit": "terbit", "zuhur": "dzuhur",
              "asar": "ashar", "magrib": "maghrib", "isya": "isya"}
        ok = True
        for k in KEYS:
            v = m["jadwal"].get(mk[k])
            if not v:
                ok = False; break
            table[k] = hhmm_to_min(v)
        if not ok:
            continue
        astro_app = astro_times(TODAY, r["lat"], r["lng"])
        if astro_app is None:
            continue
        off = TZ_OFF[r["tz"]]
        resid0 = {k: ((astro_app[k] + off * 60 + IHT[k] - table[k] + 720) % 1440) - 720 for k in KEYS}
        rms0 = math.sqrt(sum(resid0[k] ** 2 for k in KEYS) / 6)
        dlat, dlng, rms, res = fit_offset(astro_app, table, r["lat"], r["lng"], off)
        km = math.hypot(dlat * 111.32, dlng * 111.32 * math.cos(math.radians(r["lat"])))
        out.append({
            "code": code, "name": r["name"], "lat": r["lat"], "lng": r["lng"],
            "dlat": dlat, "dlng": dlng, "dist_km": round(km, 1),
            "rms0": round(rms0, 2), "rms_fit": round(rms, 2),
            "kem_lat": round(r["lat"] - dlat, 4), "kem_lng": round(r["lng"] - dlng, 4),
            "off": off,
            "residu": {k: round(v, 1) for k, v in res.items()},
        })
        n_ok += 1
    out.sort(key=lambda x: -x["dist_km"])
    json.dump(out, open(f"{HERE}/coord-scan.json", "w"), ensure_ascii=False)
    print(f"selesai: {n_ok} region di-fit")
    big = [x for x in out if x["dist_km"] > 25 and x["rms_fit"] <= 2.0]
    print(f"titik implisit Kemenag >25 km & residu fit kecil: {len(big)}")
    for x in big[:30]:
        print(f"  {x['code']} {x['name'][:36]:36s} jarak={x['dist_km']:6.1f} km  dlat={x['dlat']:+.2f} dlng={x['dlng']:+.2f}  rms_fit={x['rms_fit']}")

if __name__ == "__main__":
    main()
