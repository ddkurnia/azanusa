#!/usr/bin/env python3
"""Forensik outlier: bandingkan app vs tabel Kemenag vs Aladhan per wilayah kunci."""
import json, os, statistics
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
cur = json.load(open(f"{HERE}/validate-compare.json"))
app = json.load(open(f"{HERE}/validate-app.json"))
mir = json.load(open(f"{HERE}/validate-mirror.json"))
ak = json.load(open(f"{HERE}/validate-akadhan.json"))
match = json.load(open(f"{HERE}/validate-match.json"))["map"]
regs = {r["code"]: r for r in json.load(open("/home/z/my-project/src/data/regions.json"))["regencies"]}

MK = {"subuh": "subuh", "terbit": "terbit", "zuhur": "dzuhur", "asar": "ashar",
      "magrib": "maghrib", "isya": "isya"}
AKK = {"subuh": "Fajr", "terbit": "Sunrise", "zuhur": "Dhuhr", "asar": "Asr",
       "magrib": "Maghrib", "isya": "Isha"}
PK = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]
TZ_OFF = {"Asia/Jakarta": 7, "Asia/Makassar": 8, "Asia/Jayapura": 9}

def app_local(code, key):
    v = app[code]
    iso = v.get("times", {}).get(key) or v.get("extras", {}).get(key)
    if not iso:
        return None
    off = TZ_OFF[regs[code]["tz"]]
    m = (int(iso[11:13]) * 60 + int(iso[14:16]) + off * 60) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"

def to_min(s):
    h, m = s.split(":")[:2]
    return int(h) * 60 + int(m)

def code_by_name(*frags):
    for c, r in regs.items():
        if all(f.lower() in r["name"].lower() for f in frags):
            return c
    return None

FOCUS = [code_by_name(*f) for f in
         [("Tanimbar",), ("Bukittinggi",), ("Bener Meriah",), ("Timor Tengah Selatan",),
          ("Siau",), ("Toba",), ("Pegunungan Arfak",), ("Sukabumi",),
          ("Meranti",), ("Jakarta Pusat",)]]
print("== WILAYAH FOKUS: app | Kemenag(resmi) | Aladhan(m20, koord kita) ==")
hdr = f"{'code':5s} {'wilayah':38s} {'lat,lng':>18s}  " + " ".join(f"{k:>14s}" for k in PK)
print(hdr)
for code in FOCUS:
    r = regs[code]
    m = match.get(code, {})
    j = mir.get(code, {}).get("jadwal", {})
    a = ak.get(code, {}).get("timings", {})
    cols = []
    for k in PK:
        ap = app_local(code, k) or "-"
        mv = j.get(MK[k], "-")
        av = a.get(AKK[k], "-")[:5]
        cols.append(f"{ap}>{mv}>{av}")
    print(f"{code:5s} {r['name'][:38]:38s} {r['lat']:7.3f},{r['lng']:7.3f}  " + " ".join(cols))

print()
print("== TERBIT: implikasi koordinat (dlng dari zuhur, dlblink) ==")
rows = [r for r in cur["rows"] if r.get("status") == "ok" and r.get("delta_terbit") is not None]
bad = [r for r in rows if abs(r["delta_terbit"]) >= 6 and abs(r.get("deltaAk_terbit") or 0) < 3]
print(f"terbit flag5 dgn deltaAk kecil (<3): {len(bad)} wilayah — mesin oke, selisih murni vs tabel resmi")
prov_count = Counter(r["prov"] for r in bad)
for p, c in prov_count.most_common(12):
    print(f"   {p}: {c}")

print()
print("== MAGRIB: distribusi per provinsi (|delta|>5, deltaAk<3) ==")
badm = [r for r in rows if abs(r.get("delta_magrib") or 0) >= 6 and abs(r.get("deltaAk_magrib") or 0) < 3]
print(f"magrib flag5 dgn deltaAk kecil: {len(badm)} wilayah")
prov_count_m = Counter(r["prov"] for r in badm)
for p, c in prov_count_m.most_common(15):
    print(f"   {p}: {c}")

print()
print("== Pasangan terbit/magrib dgn |delta|>=6 (hari resmi lebih panjang?) ==")
both = [r for r in rows if r.get("delta_terbit") is not None and r.get("delta_magrib") is not None
        and abs(r["delta_terbit"]) >= 6 and abs(r.get("deltaAk_terbit") or 0) < 3]
lens = []
for r in both:
    t, mg = r["delta_terbit"], r["delta_magrib"]
    day = (mg - t)  # resmi lebih panjang sebanyak (delta_terbit - delta_magrib)? terbit resmi lebih awal (t>0) & maghrib resmi lebih akhir (mg<0)
    lens.append(t - mg)
print(f"n={len(lens)} | perpanjangan hari resmi: min={min(lens)} max={max(lens)} median={statistics.median(lens)} mean={round(statistics.mean(lens),1)}")

print()
print("== Meranti & Jakarta (perangkat pengguna) ==")
for code in ("1410", "3171"):
    j = mir.get(code, {}).get("jadwal", {})
    ds = {k: cur["rows"] and None for k in ()}
    row = next(r for r in cur["rows"] if r["code"] == code)
    print(f"{code} {row['name']}: " + "  ".join(f"{k}: app={row.get(f'app_{k}','-')} resmi={row.get(f'kemenag_{k}','-')} d={row.get(f'delta_{k}')}" for k in PK))
