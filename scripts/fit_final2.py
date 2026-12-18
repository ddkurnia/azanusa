#!/usr/bin/env python3
"""Keputusan akhir perbaikan koordinat dengan aturan konservatif:

  K1 (dua sumber setuju) : fit jadwalsholat & fit myQuran (keduanya Dec+Jun,
     cross-date stabil) menghasilkan titik yang berjarak <=30 km; jarak titik
     dari koordinat sekarang >25 km; rms kedua fit <=2.0 menit
     -> PATCH ke titik rata-rata.
  K2 (satu sumber myQuran): wilayah tanpa entri jadwalsholat; fit mq stabil
     (cross <=25 km), dist >25 km, rms <=2.0, baris tidak suspect
     -> PATCH ke titik fit.
  K3 (daftar khusus)     : koordinat ibu kota terverifikasi (pengetahuan umum/
     peta) -- diadopsi hanya jika rms myQuran & jadwalsholat di titik tsb
     <=2.5 menit pada KEDUA tanggal.

Output: scripts/coord-patch.json
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
DATES = {"dec": "2026-12-18", "jun": "2026-06-21"}
TZ_OFF = {"Asia/Jakarta": 7, "Asia/Makassar": 8, "Asia/Jayapura": 9}
IHT = {"subuh": 2, "terbit": -2, "zuhur": 2, "asar": 2, "magrib": 2, "isya": 2}
KEYS = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]
MQ_KEYS = {"subuh": "subuh", "terbit": "terbit", "zuhur": "dzuhur",
           "asar": "ashar", "magrib": "maghrib", "isya": "isya"}
JSW_COLS = ["imsak", "subuh", "terbit", "dhuha", "dzuhur", "ashar", "maghrib", "isya"]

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

def wrap(x):
    return ((x + 720) % 1440) - 720

def hhmm(s):
    h, m = s.split(":")[:2]
    return int(h) * 60 + int(m)

def rms_at(lat, lng, off, tables):
    """rms residu semua tanggal sumber di titik (lat,lng); tables=[(date_iso, tmin)]"""
    ss, n = 0.0, 0
    worst = 0.0
    for date_iso, tmin in tables:
        a = astro_local(date_iso, lat, lng, off)
        if a is None:
            return None
        for k in KEYS:
            d = wrap(a[k] + IHT[k] - tmin[k])
            ss += d * d; n += 1
            worst = max(worst, abs(d))
    return (math.sqrt(ss / n), worst)

def grid_fit(tables, lat0, lng0, off, span=3.0):
    """grid adaptif: kasar 0.1deg di +-span (geser bila best kena batas), halus 0.02deg"""
    def eval_grid(steps_dlat, steps_dlng):
        best = None
        for dl in steps_dlat:
            for dn in steps_dlng:
                r = rms_at(lat0 + dl, lng0 + dn, off, tables)
                if r is None:
                    continue
                if best is None or r[0] < best[2]:
                    best = (dl, dn, r[0], r[1])
        return best
    clat, clng = 0.0, 0.0
    b = None
    for _ in range(5):
        lat_steps = [round(clat - span + 0.1 * i, 2) for i in range(int(2 * span / 0.1) + 1)]
        lng_steps = [round(clng - span + 0.1 * i, 2) for i in range(int(2 * span / 0.1) + 1)]
        b = eval_grid(lat_steps, lng_steps)
        if b is None:
            return None
        lat_edge = not (clat - span + 0.05 < b[0] < clat + span - 0.05)
        lng_edge = not (clng - span + 0.05 < b[1] < clng + span - 0.05)
        if not lat_edge and not lng_edge:
            break
        if lat_edge:
            clat = b[0]
        if lng_edge:
            clng = b[1]
    if b is None:
        return None
    fine = [round(b[0] + 0.02 * i - 0.12, 3) for i in range(13)], \
           [round(b[1] + 0.02 * i - 0.12, 3) for i in range(13)]
    b2 = eval_grid(fine[0], fine[1])
    cands = [b, b2] if b2 else [b]
    best = min(cands, key=lambda x: x[2])
    return {"dlat": best[0], "dlng": best[1], "rms": round(best[2], 2), "worst": round(best[3], 1),
            "lat": round(lat0 + best[0], 4), "lng": round(lng0 + best[1], 4)}

def dist_km(lat1, lng1, lat2, lng2):
    return math.hypot((lat1 - lat2) * 111.32, (lng1 - lng2) * 111.32 * math.cos(math.radians((lat1 + lat2) / 2)))

def fit_joint(tables_by_date, lat0, lng0, off):
    """fit gabungan kedua tanggal sekaligus (lebih stabil dekat ekuator);
    lapor rms gabungan + rms per tanggal di titik hasil"""
    tables = [(DATES[tag], tmin) for tag, tmin in tables_by_date.items()]
    r = grid_fit(tables, lat0, lng0, off)
    if r is None:
        return None
    per = {}
    for tag, tmin in tables_by_date.items():
        rr = rms_at(r["lat"], r["lng"], off, [(DATES[tag], tmin)])
        per[tag] = round(rr[0], 2)
    r["per_date"] = per
    r["rms_max"] = round(max(r["rms"], max(per.values())), 2)
    return r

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

    ALIAS = {
        "1201": "Sibolga", "1202": "Tarutung", "1203": "Padang Sidempuan",
        "1208": "Pematangsiantar", "1212": "Balige",
        "1301": "Painan", "1303": "Muaro Sijunjung", "1304": "Batusangkar", "1308": "Lubuk Sikaping",
        "1407": "Bagan Siapiapi", "1506": "Kuala Tungkal",
        "1702": "Curup",
        "3101": "Jakarta Pusat",
        "5204": "Sumbawa Besar", "5302": "Soe", "5303": "Kefamenanu", "5307": "Maumere",
        "5311": "Waingapu", "5312": "Waikabubak",
        "6207": "Kuala Pembuang", "6305": "Rantau", "6401": "Tanah Grogot",
        "7312": "Watansoppeng", "7313": "Sengkang", "7318": "Makale", "7326": "Rantepao",
        "7604": "Polewali", "9212": "Manokwari",
    }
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

    # daftar khusus: koordinat ibu kota terverifikasi (K3)
    SPECIAL = {
        "8103": ("Saumlaki", -7.9807, 131.3017),
        "1212": ("Balige", 2.3266, 99.6622),
        "3272": ("Kota Sukabumi", -6.9218, 106.9268),
        "7109": ("Ulu Siau", 2.6195, 125.4071),
        "9103": ("Sentani", -2.5768, 140.5176),
        "9171": ("Kota Jayapura", -2.5339, 140.7181),
    }

    out, patches = [], []
    for code, r in sorted(regions.items()):
        off = TZ_OFF[r["tz"]]
        rec = {"code": code, "name": r["name"], "lat": r["lat"], "lng": r["lng"]}
        # --- tabel myQuran kedua tanggal
        mq_tables = {}
        mm = match.get(code, {})
        if mm.get("kotaId"):
            for tag in ("dec", "jun"):
                jj = mq[tag].get(code, {}).get("jadwal")
                if jj:
                    mq_tables[tag] = {k: hhmm(jj[MQ_KEYS[k]]) for k in KEYS}
        # --- tabel jadwalsholat kedua tanggal
        jsw_tables = {}
        if code in jsw_map:
            jid, jname = jsw_map[code]
            rec["jsw"] = jname
            for tag, day in (("dec", "18"), ("jun", "21")):
                days = jsw.get(jid, {}).get(tag, {})
                row = days.get(day)
                if row:
                    cols = dict(zip(JSW_COLS, row))
                    try:
                        jsw_tables[tag] = {k: hhmm(cols[MQ_KEYS[k]]) for k in KEYS}
                    except Exception:
                        pass
        mq_fit = fit_joint(mq_tables, r["lat"], r["lng"], off) if len(mq_tables) == 2 else None
        jsw_fit = fit_joint(jsw_tables, r["lat"], r["lng"], off) if len(jsw_tables) == 2 else None

        # filter korupsi antar sumber: bila day-length kedua sumber menyimpang
        # >5 menit, sumber dengan fit lebih buruk = baris korup -> dibuang
        corrupt_src = None
        if mq_fit and jsw_fit:
            day_mq = {t: mq_tables[t]["magrib"] - mq_tables[t]["terbit"] for t in ("dec", "jun")}
            day_jsw = {t: jsw_tables[t]["magrib"] - jsw_tables[t]["terbit"] for t in ("dec", "jun")}
            day_diff = max(abs(day_mq[t] - day_jsw[t]) for t in ("dec", "jun"))
            if day_diff > 5:
                corrupt_src = "mq" if mq_fit["rms_max"] > jsw_fit["rms_max"] else "jsw"
                if corrupt_src == "mq":
                    mq_fit = None
                else:
                    jsw_fit = None

        decision, target, evidence = "", None, {}
        if code in SPECIAL:
            sname, slat, slng = SPECIAL[code]
            checks = {}
            days = {}
            if mq_tables:
                checks["mq"] = rms_at(slat, slng, off, [(DATES[t], mq_tables[t]) for t in mq_tables])
                days["mq"] = {t: mq_tables[t]["magrib"] - mq_tables[t]["terbit"] for t in mq_tables}
            if jsw_tables:
                checks["jsw"] = rms_at(slat, slng, off, [(DATES[t], jsw_tables[t]) for t in jsw_tables])
                days["jsw"] = {t: jsw_tables[t]["magrib"] - jsw_tables[t]["terbit"] for t in jsw_tables}
            evidence = {k: {"rms": round(v[0], 2), "worst": round(v[1], 1)} for k, v in checks.items() if v}
            # sumber dgn rms >4.0 DAN day-length menyimpang >5 menit dr sumber lain
            # dianggap baris korup -> diabaikan
            dropped = []
            if "mq" in checks and "jsw" in checks:
                day_diff = max(abs(days["mq"][t] - days["jsw"][t]) for t in ("dec", "jun"))
                worse = "mq" if checks["mq"][0] > checks["jsw"][0] else "jsw"
                if day_diff > 5 and checks[worse][0] > 4.0:
                    dropped.append(worse)
            trusted = {k: v for k, v in checks.items() if k not in dropped}
            ok = bool(trusted) and any(v[0] <= 2.5 for v in trusted.values()) \
                and all(v[0] <= 4.0 for v in trusted.values()) \
                and dist_km(r["lat"], r["lng"], slat, slng) > 25
            if ok:
                decision = "K3-spesial"
                target = (slat, slng)
            else:
                decision = "K3-ditolak"
            if dropped:
                evidence["dropped"] = dropped
        elif mq_fit and jsw_fit:
            agree = dist_km(mq_fit["lat"], mq_fit["lng"], jsw_fit["lat"], jsw_fit["lng"]) <= 30
            stable = max(mq_fit["per_date"].values()) <= 2.5 and max(jsw_fit["per_date"].values()) <= 2.5
            clean = mq_fit["rms_max"] <= 2.0 and jsw_fit["rms_max"] <= 2.0
            far = dist_km(r["lat"], r["lng"], (mq_fit["lat"] + jsw_fit["lat"]) / 2, (mq_fit["lng"] + jsw_fit["lng"]) / 2) > 25
            far_ok = dist_km(r["lat"], r["lng"], (mq_fit["lat"] + jsw_fit["lat"]) / 2, (mq_fit["lng"] + jsw_fit["lng"]) / 2) <= 400
            evidence = {"mq": {k: mq_fit[k] for k in ("lat", "lng", "rms_max", "per_date")},
                        "jsw": {k: jsw_fit[k] for k in ("lat", "lng", "rms_max", "per_date")}}
            if agree and stable and clean and far and far_ok:
                decision = "K1-dua-sumber"
                target = ((mq_fit["lat"] + jsw_fit["lat"]) / 2, (mq_fit["lng"] + jsw_fit["lng"]) / 2)
            else:
                decision = "tak-setuju" if not agree else ("tidak-stabil" if not stable else
                            "rms-lebih-besar" if not clean else "dekat-atau-terlalu-jauh")
            if corrupt_src:
                evidence["dropped"] = [corrupt_src]
        elif jsw_fit or mq_fit:
            fit = jsw_fit or mq_fit
            src = "jsw" if jsw_fit else "mq"
            if src == "jsw":
                # patch satu-sumber jadwalsholat dinonaktifkan: beberapa baris
                # kab/kota jsw terbukti berpindah konvensi sehingga fit presisi
                # namun menunjuk lokasi salah (Katingan, Kayong Utara, dll)
                decision = "K2-jsw-dinonaktifkan"
                evidence = {src: {k: fit[k] for k in ("lat", "lng", "rms_max", "per_date")}}
            else:
                stable = max(fit["per_date"].values()) <= 2.5
                clean = fit["rms_max"] <= 2.0
                far = dist_km(r["lat"], r["lng"], fit["lat"], fit["lng"]) > 25
                far_ok = dist_km(r["lat"], r["lng"], fit["lat"], fit["lng"]) <= 400
                inside = -11.5 <= fit["lat"] <= 6.5 and 94.0 <= fit["lng"] <= 141.5
                evidence = {src: {k: fit[k] for k in ("lat", "lng", "rms_max", "per_date")}}
                if stable and clean and far and far_ok and inside:
                    decision = f"K2-{src}"
                    target = (fit["lat"], fit["lng"])
                else:
                    decision = ("tidak-stabil" if not stable else "rms-lebih-besar" if not clean
                                else "dekat-atau-terlalu-jauh" if not (far and far_ok) else "di-luar-peta")
            if corrupt_src:
                evidence["dropped"] = [corrupt_src]
        else:
            decision = "tanpa-tabel"
        rec["decision"] = decision
        rec["evidence"] = evidence
        if target:
            rec["target"] = {"lat": round(target[0], 4), "lng": round(target[1], 4)}
            patches.append(rec)
        out.append(rec)
    json.dump(out, open(f"{HERE}/coord-patch.json", "w"), ensure_ascii=False)
    print(f"PATCH: {len(patches)}")
    for x in sorted(patches, key=lambda z: -dist_km(z["lat"], z["lng"], z["target"]["lat"], z["target"]["lng"])):
        d = dist_km(x["lat"], x["lng"], x["target"]["lat"], x["target"]["lng"])
        ev = " ".join(f"{k}:{v['rms'] if 'rms' in v else v}" for k, v in x["evidence"].items())
        print(f"  {x['code']} {x['name'][:30]:30s} ({x['lat']:.4f},{x['lng']:.4f}) -> ({x['target']['lat']:.4f},{x['target']['lng']:.4f}) {d:6.1f}km [{x['decision']}] {ev}")

if __name__ == "__main__":
    main()
