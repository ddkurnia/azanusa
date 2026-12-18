#!/usr/bin/env python3
"""Terapkan patch koordinat terverifikasi ke src/data/regions.json.
Juga tulis COORD_OVERRIDES ke scripts/coord-overrides.json (untuk gen-regions.py)."""
import json

PROJ = "/home/z/my-project"
patches = json.load(open(f"{PROJ}/scripts/coord-patch.json"))
targets = {x["code"]: (x["target"]["lat"], x["target"]["lng"], x["decision"]) for x in patches if x.get("target")}

data = json.load(open(f"{PROJ}/src/data/regions.json"))
changed = 0
for r in data["regencies"]:
    if r["code"] in targets:
        lat, lng, dec = targets[r["code"]]
        r["lat"] = round(lat, 4)
        r["lng"] = round(lng, 4)
        changed += 1
assert changed == len(targets), f"changed={changed} targets={len(targets)}"

with open(f"{PROJ}/src/data/regions.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

overrides = {code: [round(t[0], 4), round(t[1], 4)] for code, t in targets.items()}
json.dump(overrides, open(f"{PROJ}/scripts/coord-overrides.json", "w"), ensure_ascii=False, indent=1)
print(f"OK: {changed} koordinat diperbarui; overrides -> scripts/coord-overrides.json")

# validasi jangkauan + duplikat ulang
codes = [r["code"] for r in data["regencies"]]
assert len(codes) == len(set(codes)) == 514
for r in data["regencies"]:
    assert -11.5 <= r["lat"] <= 6.5 and 94.0 <= r["lng"] <= 141.5, r
print("validasi struktur regions.json: OK")
