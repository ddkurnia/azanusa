#!/usr/bin/env python3
"""Bandingkan koordinat produksi (API) vs regions.json lokal -> daftar selisih."""
import json, math, os, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
STATE = f"{HERE}/validate-prodcoords.json"

regs = {r["code"]: r for r in json.load(open(f"{PROJ}/src/data/regions.json"))["regencies"]}

def get_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               "User-Agent": "azanusa-validation/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

state = json.load(open(STATE)) if os.path.exists(STATE) else {}
todo = [c for c in regs if c not in state]
print(f"prodcoords: {len(regs) - len(todo)}/{len(regs)} sudah, ambil {len(todo)}…")
for i, code in enumerate(todo):
    try:
        j = get_json(f"https://azanusa.vercel.app/api/prayer-times?code={code}&sumber=calc")
        s = j.get("schedule", {})
        r = s.get("region", {})
        state[code] = {"lat": r.get("lat"), "lng": r.get("lng"), "tz": s.get("timezone")}
    except Exception as e:
        state[code] = {"error": str(e)[:100]}
    if (i + 1) % 100 == 0:
        json.dump(state, open(STATE, "w"))
        print(f"  {i + 1}/{len(todo)}")
    time.sleep(0.12)
json.dump(state, open(STATE, "w"))
ok = sum(1 for v in state.values() if "lat" in v)
print(f"prodcoords: {ok}/{len(regs)} ok")

print()
print("== SELISIH KOORDINAT PRODUKSI vs LOKAL (>= 0.15 derajat) ==")
diffs = []
for code, r in regs.items():
    p = state.get(code, {})
    if "lat" not in p:
        continue
    dlat = round(p["lat"], 3) - r["lat"]
    dlng = round(p["lng"], 3) - r["lng"]
    if abs(dlat) >= 0.15 or abs(dlng) >= 0.15:
        km = math.hypot(dlat * 111, dlng * 111 * math.cos(math.radians(r["lat"])))
        diffs.append((km, code, r["name"], r["prov"], (r["lat"], r["lng"]), (p["lat"], p["lng"])))
diffs.sort(reverse=True)
print(f"{len(diffs)} wilayah beda koordinat:")
for km, code, name, prov, loc, prod in diffs:
    print(f"  {km:6.0f} km  {code} {name} ({prov})  lokal={loc}  produksi={prod}")

minor = sum(1 for code, r in regs.items() if code in state and "lat" in state[code]
            and (abs(round(state[code]["lat"], 3) - r["lat"]) < 0.15
                 and abs(round(state[code]["lng"], 3) - r["lng"]) < 0.15))
print(f"\nidentik (<0.15 derajat): {minor}/{ok}")
