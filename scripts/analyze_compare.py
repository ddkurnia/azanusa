#!/usr/bin/env python3
"""Analisis hasil validasi: outlier + perbandingan dgn checkpoint Nov."""
import json, statistics, os

HERE = os.path.dirname(os.path.abspath(__file__))
cur = json.load(open(f"{HERE}/validate-compare.json"))
PRAYERS = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]

rows = [r for r in cur["rows"] if r.get("status") == "ok"]

print("== MESIN vs ALADHAN (koordinat sama) ==")
for k in PRAYERS:
    ds = [r[f"deltaAk_{k}"] for r in rows if r.get(f"deltaAk_{k}") is not None]
    f5 = sum(1 for x in ds if abs(x) > 5)
    print(f"{k:7s}: n={len(ds)} min={min(ds):+3d} max={max(ds):+3d} median={statistics.median(ds):+5.1f} mean={round(statistics.mean(ds),2):+5.2f} flag5={f5}")

print()
print("== OUTLIER TERBURUK vs TABEL RESMI (|delta|>=6 menit) ==")
for k in PRAYERS:
    cand = sorted((r for r in rows if abs(r.get(f"delta_{k}") or 0) >= 6),
                  key=lambda r: -abs(r[f"delta_{k}"]))
    print(f"-- {k} ({len(cand)} wilayah) --")
    for r in cand[:12]:
        ak = r.get(f"deltaAk_{k}")
        ak = f"{ak:+3d}" if ak is not None else "  ?"
        print(f"   {r['delta_'+k]:+3d} | Ak{ak} | {r['name']} ({r['prov']}) | kota={r['kota']} | match={r.get('matched_by')}")

print()
print("== WILAYAH DENGAN deltaAk besar (|>=6|, mesin vs Aladhan sama-koordinat) ==")
bad = set()
for k in PRAYERS:
    for r in rows:
        d = r.get(f"deltaAk_{k}")
        if d is not None and abs(d) >= 6:
            bad.add((r["code"], r["name"], r["prov"]))
for c in sorted(bad):
    print("  ", c)

print()
nov_path = f"{HERE}/validate-compare.json.bak-nov19"
if os.path.exists(nov_path):
    nov = json.load(open(nov_path))
    print("== PERBANDINGAN FLAG5 vs NOV ==  (Nov:", nov["summary"]["tanggal"], ")")
    for k in PRAYERS:
        n5 = nov["summary"]["resmi"]["flag5"].get(k)
        c5 = cur["summary"]["resmi"]["flag5"][k]
        print(f"{k:7s}: Nov flag5={n5}  ->  Dec flag5={c5}")
    novrows = {r["code"]: r for r in nov["rows"] if r.get("status") == "ok"}
    drift = []
    for r in rows:
        o = novrows.get(r["code"])
        if not o:
            continue
        for k in ("subuh", "magrib", "isya"):
            a, b = r.get(f"delta_{k}"), o.get(f"delta_{k}")
            if a is not None and b is not None and abs(a - b) >= 3:
                drift.append((r["name"], k, b, a))
    print(f"drift >=3 menit Nov->Dec (subuh/magrib/isya): {len(drift)}")
    for d in drift[:15]:
        print("   ", d)
