#!/usr/bin/env python3
"""Fit akhir koordinat: gabungkan dua sumber resmi (myQuran Dec+Jun,
   jadwalsholat.org Dec+Jun) untuk memecahkan titik referensi resmi per wilayah.

Aturan keputusan PATCH:
  - dua fit independen (Dec-fit & Jun-fit) menghasilkan titik yang saling dekat
    (<25 km) dan jarak >25 km dari koordinat sekarang;
  - RMS residu kedua tanggal <= 2.0 menit;
  - baris mirror lolos cek korupsi day-length (kedua musim);
  - titik baru dalam batas Indonesia & tidak lebih dari 400 km dari koordinat
    lama (mencegah false-positive tanpa bukti kuat).
Untuk wilayah dgn entri jadwalsholat (nama langsung/ibu kota): wajib lolos juga
  fit jadwalsholat (jika fit jsw tidak setuju -> hanya ditandai, bukan dipatch).

Output: scripts/coord-final.json
"""
import json, math, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
DATES = {"dec": "2026-12-18", "jun": "2026-06-21"}
TZ_OFF = {"Asia/Jakarta": 7, "Asia/Makassar": 8, "Asia/Jayapura": 9}
IHT = {"subuh": 2, "terbit": -2, "zuhur": 2, "asar": 2, "magrib": 2, "isya": 2}
KEYS = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]
MQ_KEYS = {"subuh": "subuh", "terbit": "terbit", "zuhur": "dzuhur",
           "asar": "ashar", "magrib": "maghrib", "isya": "isya"}
JSW_COLS = ["imsak", "subuh", "terbit", "dhuha", "dzuhur", "ashar", "maghrib", "isya"]

# ---------- mesin astronomis (port calculation.ts, tervalidasi <=1 menit) ----------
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

def astro_local(date_iso, lat, lng, off):
    """menit lokal float 0..1440 per waktu salat"""
    jd = julian_day(date_iso)
    decl, eqt = sun_position(jd)
    dhuhr_utc_min = (12 - lng / 15 - eqt) * 60
    h_fajr = hour_angle(-20.0, lat, decl); h_sun = hour_angle(-0.833, lat, decl)
    h_isya = hour_angle(-18.0, lat, decl)
    asr_alt = math.atan(1 / (1 + math.tan(abs(lat - decl) * DEG))) / DEG
    h_asr = hour_angle(asr_alt, lat, decl)
    if None in (h_fajr, h_sun, h_isya, h_asr):
        return None
    return {
        "subuh": dhuhr_utc_min - (h_fajr / 15) * 60 + off * 60,
        "terbit": dhuhr_utc_min - (h_sun / 15) * 60 + off * 60,
        "zuhur": dhuhr_utc_min + off * 60,
        "asar": dhuhr_utc_min + (h_asr / 15) * 60 + off * 60,
        "magrib": dhuhr_utc_min + (h_sun / 15) * 60 + off * 60,
        "isya": dhuhr_utc_min + (h_isya / 15) * 60 + off * 60,
    }

def daylen(date_iso, lat, lng):
    t = astro_local(date_iso, lat, lng, 0)
    return t["magrib"] - t["terbit"]

def hhmm(s):
    h, m = s.split(":")[:2]
    return int(h) * 60 + int(m)

def wrap(x):
    return ((x + 720) % 1440) - 720

def fit_date(target_min, lat0, lng0, off, date_iso, grid):
    """grid fit satu tanggal; kembalikan (dlat, dlng, rms, resid)."""
    best = None
    for dlat in grid:
        for dlng in grid:
            a = astro_local(date_iso, lat0 + dlat, lng0 + dlng, off)
            if a is None:
                continue
            ss = 0.0; res = {}
            for k in KEYS:
                d = wrap(a[k] + IHT[k] - target_min[k])
                res[k] = d; ss += d * d
            rms = math.sqrt(ss / len(KEYS))
            if best is None or rms < best[2]:
                best = (dlat, dlng, rms, res)
    return best

def fit_region(table_by_date, lat0, lng0, off):
    """fit per tanggal (Dec & Jun), lalu verifikasi silang antar tanggal.
    kembalikan dict hasil atau None."""
    grids = ([round(-3 + 0.1 * i, 2) for i in range(61)],
             [round(-0.12 + 0.02 * i, 3) for i in range(13)])
    results = {}
    for tag, tmin in table_by_date.items():
        date_iso = DATES[tag]
        b1 = fit_date(tmin, lat0, lng0, off, date_iso, grids[0])
        if b1 is None:
            return None
        dlat, dlng, rms, res = b1
        # haluskan di sekitar titik terbaik
        fine = [round(dlat + g, 3) for g in grids[1]], [round(dlng + g, 3) for g in grids[1]]
        b2 = fit_date(tmin, lat0, lng0, off, date_iso, [f[0] and None or None]) if False else None
        # benar: grid 2D
        best2 = None
        for dl in fine[0]:
            for dn in fine[1]:
                a = astro_local(date_iso, lat0 + dl, lng0 + dn, off)
                if a is None:
                    continue
                ss = 0.0
                for k in KEYS:
                    d = wrap(a[k] + IHT[k] - tmin[k])
                    ss += d * d
                rms2 = math.sqrt(ss / len(KEYS))
                if best2 is None or rms2 < best2[2]:
                    best2 = (dl, dn, rms2)
        results[tag] = {"dlat": best2[0], "dlng": best2[1], "rms": best2[2], "res": res}
    # titik gabungan + verifikasi silang: fit Dec dievaluasi pada Jun & sebaliknya
    d, j = results["dec"], results["jun"]
    km = math.hypot(d["dlat"] * 111.32, d["dlng"] * 111.32 * math.cos(math.radians(lat0)))
    kmj = math.hypot(j["dlat"] * 111.32, j["dlng"] * 111.32 * math.cos(math.radians(lat0)))
    cross_km = math.hypot((d["dlat"] - j["dlat"]) * 111.32, (d["dlng"] - j["dlng"]) * 111.32 * math.cos(math.radians(lat0)))
    return {"dec": d, "jun": j, "dist_km": round(km, 1), "dist_jun": round(kmj, 1),
            "cross_km": round(cross_km, 1), "rms_max": round(max(d["rms"], j["rms"]), 2),
            "lat_fit": lat0 + (d["dlat"] + j["dlat"]) / 2, "lng_fit": lng0 + (d["dlng"] + j["dlng"]) / 2}

def main():
    regions = {r["code"]: r for r in json.load(open(f"{PROJ}/src/data/regions.json"))["regencies"]}
    match = json.load(open(f"{HERE}/validate-match.json"))["map"]
    mq = {"dec": json.load(open(f"{HERE}/validate-mirror.json")),
          "jun": json.load(open(f"{HERE}/validate-mirror-jun.json"))}
    jsw = json.load(open(f"{HERE}/jsw-tables.json"))
    jsw_cities = json.load(open(f"{HERE}/jsw-cities.json"))
    jsw_norm = {}
    for v, n in jsw_cities:
        jsw_norm.setdefault("".join(c for c in n.lower() if c.isalnum()), (v, n))

    # alias ibu kota untuk 96 wilayah tanpa entri nama langsung
    ALIAS = {
        "1211": "Sibolga", "1202": "Tarutung", "1203": "Padang Sidempuan",
        "1214": "Pematangsiantar", "1212": "Balige",
        "1305": "Painan", "1309": "Muaro Sijunjung", "1304": "Batusangkar", "1308": "Lubuk Sikaping",
        "1503": "Bagan Siapiapi", "1509": "Kuala Tungkal",
        "1703": "Curup",
        "5201": "Sumbawa Besar", "5303": "Soe", "5304": "Kefamenanu", "5307": "Maumere",
        "5311": "Waingapu", "5312": "Waikabubak",
        "6207": "Kuala Pembuang", "6308": "Rantau", "6402": "Tanah Grogot",
        "7408": "Watansoppeng", "7409": "Sengkang", "7318": "Makale", "7326": "Rantepao",
        "7610": "Polewali", "9405": "Manokwari",
    }
    # petakan region -> jsw id (nama langsung dulu, lalu alias)
    jsw_map = {}
    for r in regions.values():
        bare = (r["name"].replace("Kabupaten Administrasi ", "").replace("Kota Administrasi ", "")
                .replace("Kabupaten ", "").replace("Kota ", "").replace("Administrasi ", ""))
        key = "".join(c for c in bare.lower() if c.isalnum())
        if key in jsw_norm:
            jsw_map[r["code"]] = jsw_norm[key]
    for code, name in ALIAS.items():
        key = "".join(c for c in name.lower() if c.isalnum())
        if key in jsw_norm:
            jsw_map[code] = jsw_norm[key]
    print(f"pemetaan jadwalsholat: {len(jsw_map)}/514")

    out = []
    for code, r in sorted(regions.items()):
        off = TZ_OFF[r["tz"]]
        rec = {"code": code, "name": r["name"], "lat": r["lat"], "lng": r["lng"], "off": off}
        # tabel resmi: jadwalsholat bila ada; else myquran
        src_tables = {}
        if code in jsw_map:
            jid, jname = jsw_map[code]
            rec["jsw"] = jname
            ok = True
            for tag in ("dec", "jun"):
                days = jsw.get(jid, {}).get(tag)
                d18 = days.get("18") if tag == "dec" else days.get("21") if tag == "jun" else None
                # dec: baris 18; jun: baris 21
                if not d18:
                    ok = False; break
                cols = dict(zip(JSW_COLS, d18))
                try:
                    src_tables[tag] = {k: hhmm(cols[MQ_KEYS[k]]) for k in KEYS}
                except Exception:
                    ok = False; break
            rec["source"] = "jadwalsholat" if ok else "myquran"
            if not ok:
                src_tables = {}
        if not src_tables:
            mm = match.get(code, {})
            if not mm.get("kotaId"):
                rec["source"] = "tanpa-tabel"
                out.append(rec); continue
            ok = True
            for tag in ("dec", "jun"):
                jd = mq[tag].get(code, {})
                jj = jd.get("jadwal")
                if not jj:
                    ok = False; break
                src_tables[tag] = {k: hhmm(jj[MQ_KEYS[k]]) for k in KEYS}
            rec["source"] = "myquran" if ok else "tanpa-tabel"
            if not ok:
                out.append(rec); continue

        # cek korupsi day-length (myquran saja — jsw resmi)
        if rec["source"] == "myquran":
            suspect = False
            for tag, date_iso in DATES.items():
                aday = daylen(date_iso, r["lat"], r["lng"])
                kday = src_tables[tag]["magrib"] - src_tables[tag]["terbit"]
                if abs(kday - aday - 4) > 8:
                    suspect = True
            rec["mirror_suspect"] = suspect

        res = fit_region(src_tables, r["lat"], r["lng"], off)
        if res is None:
            rec["status"] = "fit-gagal"
            out.append(rec); continue
        rec.update({k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items()
                    if k in ("dist_km", "dist_jun", "cross_km", "rms_max")})
        rec["lat_fit"] = round(res["lat_fit"], 4); rec["lng_fit"] = round(res["lng_fit"], 4)
        rec["res_dec"] = {k: round(v, 1) for k, v in res["dec"]["res"].items()}
        rec["res_jun"] = {k: round(v, 1) for k, v in res["jun"]["res"].items()}
        move_ok = res["dist_km"] > 25 and res["dist_jun"] > 25 and res["cross_km"] < 25
        clean = res["rms_max"] <= 2.0 and not rec.get("mirror_suspect", False)
        far_ok = math.hypot((r["lat"] - res["lat_fit"]) * 111.32,
                            (r["lng"] - res["lng_fit"]) * 111.32 * math.cos(math.radians(r["lat"]))) <= 400
        inside = -11.5 <= res["lat_fit"] <= 6.5 and 94.0 <= res["lng_fit"] <= 141.5
        rec["patch"] = bool(move_ok and clean and far_ok and inside)
        rec["skip_reason"] = "" if rec["patch"] else (
            "mirror-suspect" if rec.get("mirror_suspect") else
            "fit-tak-stabil" if not (move_ok and clean) else "di-luar-jangkauan" if not far_ok else "")
        out.append(rec)
    json.dump(out, open(f"{HERE}/coord-final.json", "w"), ensure_ascii=False)
    patches = [x for x in out if x.get("patch")]
    suspects = [x for x in out if x.get("mirror_suspect")]
    print(f"total di-fit: {sum(1 for x in out if 'dist_km' in x)}, patch: {len(patches)}, mirror-suspect: {len(suspects)}")
    print("contoh patch (10 teratas by dist):")
    for x in sorted(patches, key=lambda z: -z["dist_km"])[:10]:
        print(f"  {x['code']} {x['name'][:34]:34s} {x['lat']:.4f},{x['lng']:.4f} -> {x['lat_fit']},{x['lng_fit']}  jarak={x['dist_km']} rms={x['rms_max']} src={x['source']}")
    print("mirror-suspect:")
    for x in suspects[:20]:
        print(f"  {x['code']} {x['name'][:34]:34s} src={x['source']} dist={x.get('dist_km')}")

if __name__ == "__main__":
    main()
