#!/usr/bin/env python3
"""Dekomposisi residu (tabel Kemenag vs hisab aplikasi) menjadi vektor posisi
   titik referensi Kemenag implisit per wilayah — tanpa overfit grid.

Langkah:
  resid_k = astro_app(lat,lng) + iht_k + off*60 - table_k   (menit, dgn wrap)
  bias_k  = median(resid_k) di seluruh region               (bias model global)
  resid'_k= resid_k - bias_k                                (sinyal posisi murni)
  dλ = -resid'_zuhur / 4  derajat   (1 menit = 0.25° ≈ 27.8 km di ekuator)
  D  = -(resid'_magrib - resid'_terbit) = daylen_kem - daylen_app
  dφ = D / (dL/dφ)                  (dL/dφ dihitung numerik)
  titik implisit Kemenag = (lat + dφ, lng + dλ)
"""
import json, math, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
TODAY = "2026-12-18"
DEG = math.pi / 180
TZ_OFF = {"Asia/Jakarta": 7, "Asia/Makassar": 8, "Asia/Jayapura": 9}
IHT = {"subuh": 2, "terbit": -2, "zuhur": 2, "asar": 2, "magrib": 2, "isya": 2}
KEYS = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]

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
    jd = julian_day(date_iso)
    decl, eqt = sun_position(jd)
    dhuhr_utc_min = (12 - lng / 15 - eqt) * 60
    h = lambda alt: hour_angle(alt, lat, decl)
    h_fajr, h_sun, h_isya = h(-20.0), h(-0.833), h(-18.0)
    asr_alt = math.atan(1 / (1 + math.tan(abs(lat - decl) * DEG))) / DEG
    h_asr = h(asr_alt)
    if None in (h_fajr, h_sun, h_isya, h_asr):
        return None
    return {
        "subuh": dhuhr_utc_min - (h_fajr / 15) * 60,
        "terbit": dhuhr_utc_min - (h_sun / 15) * 60,
        "zuhur": dhuhr_utc_min,
        "asar": dhuhr_utc_min + (h_asr / 15) * 60,
        "magrib": dhuhr_utc_min + (h_sun / 15) * 60,
        "isya": dhuhr_utc_min + (h_isya / 15) * 60,
    }

def daylen_min(date_iso, lat, lng):
    t = astro_times(date_iso, lat, lng)
    return t["magrib"] - t["terbit"]

def hhmm_to_min(s):
    h, m = s.split(":")[:2]
    return int(h) * 60 + int(m)

def main():
    regions = {r["code"]: r for r in json.load(open(f"{PROJ}/src/data/regions.json"))["regencies"]}
    mirror = json.load(open(f"{HERE}/validate-mirror.json"))
    match = json.load(open(f"{HERE}/validate-match.json"))["map"]
    mk = {"subuh": "subuh", "terbit": "terbit", "zuhur": "dzuhur",
          "asar": "ashar", "magrib": "maghrib", "isya": "isya"}

    data = []
    for code, r in regions.items():
        m = mirror.get(code, {})
        if "jadwal" not in m or not match.get(code, {}).get("kotaId"):
            continue
        table, ok = {}, True
        for k in KEYS:
            v = m["jadwal"].get(mk[k])
            if not v: ok = False; break
            table[k] = hhmm_to_min(v)
        if not ok: continue
        astro = astro_times(TODAY, r["lat"], r["lng"])
        if astro is None: continue
        off = TZ_OFF[r["tz"]]
        resid = {k: ((astro[k] + off * 60 + IHT[k] - table[k] + 720) % 1440) - 720 for k in KEYS}
        data.append({"code": code, "name": r["name"], "lat": r["lat"], "lng": r["lng"],
                     "off": off, "table": table, "resid": resid})

    bias = {k: statistics.median(d["resid"][k] for d in data) for k in KEYS}
    print("bias global (menit):", {k: round(v, 2) for k, v in bias.items()})

    out = []
    for d in data:
        rp = {k: d["resid"][k] - bias[k] for k in KEYS}
        dlng_deg = -rp["zuhur"] / 4.0  # pos-kanan: kemenag di barat jika resid' negatif? cek tanda:
        # resid'_zuhur = astro_app - astro_kem (lng) = -(lng_kem - lng_app)*4/60*60... dari turunan:
        # astro(lng) = 12h - lng/15 - eot => astro_app - astro_kem = -(lng_app-lng_kem)/15*60 min
        # => resid'_zuhur = (lng_kem - lng_app)*4  => dlng = lng_kem - lng_app = resid'_zuhur/4
        dlng_deg = rp["zuhur"] / 4.0
        D = -(rp["magrib"] - rp["terbit"])  # daylen_kem - daylen_app (menit)
        # dL/dphi numerik (Dec: selatan lebih panjang)
        h0 = daylen_min(TODAY, d["lat"], d["lng"])
        h1 = daylen_min(TODAY, d["lat"] - 0.5, d["lng"])
        slope = (h1 - h0) / (-0.5)  # menit per derajat lintang
        dphi_deg = D / slope if abs(slope) > 1e-6 else 0.0
        km = math.hypot(dphi_deg * 111.32, dlng_deg * 111.32 * math.cos(math.radians(d["lat"])))
        # cross-check: prediksi resid' subuh/asar/isya dari (dphi, dlng)
        pred_astro = astro_times(TODAY, d["lat"] + dphi_deg, d["lng"] + dlng_deg)
        pred_res = {k: ((pred_astro[k] + d["off"] * 60 + IHT[k] - d["table"][k] + 720) % 1440) - 720 - bias[k] for k in KEYS}
        chk = max(abs(pred_res[k] - rp[k]) for k in ("subuh", "asar", "isya"))
        out.append({"code": d["code"], "name": d["name"], "lat": d["lat"], "lng": d["lng"],
                    "dphi": round(dphi_deg, 3), "dlng": round(dlng_deg, 3),
                    "dist_km": round(km, 1), "kem_lat": round(d["lat"] + dphi_deg, 4),
                    "kem_lng": round(d["lng"] + dlng_deg, 4),
                    "residp": {k: round(v, 1) for k, v in rp.items()},
                    "crosscheck": round(chk, 2)})
    out.sort(key=lambda x: -x["dist_km"])
    json.dump({"bias": bias, "rows": out}, open(f"{HERE}/coord-decomp.json", "w"), ensure_ascii=False)

    big = [x for x in out if x["dist_km"] > 25 and x["crosscheck"] < 3.0]
    print(f"wilayah dgn titik implisit Kemenag >25 km (crosscheck <3 min): {len(big)}")
    for x in big[:40]:
        print(f"  {x['code']} {x['name'][:36]:36s} jarak={x['dist_km']:6.1f} km dphi={x['dphi']:+.2f} dlng={x['dlng']:+.2f} kem=({x['kem_lat']},{x['kem_lng']}) resid'={x['residp']}")
    print()
    print("10 teratas semua (tanpa filter crosscheck):")
    for x in out[:10]:
        print(f"  {x['code']} {x['name'][:36]:36s} jarak={x['dist_km']:6.1f} km crosscheck={x['crosscheck']}")

if __name__ == "__main__":
    main()
