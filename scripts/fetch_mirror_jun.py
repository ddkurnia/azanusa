#!/usr/bin/env python3
"""Ambil jadwal myQuran utk tanggal Juni (solstice) semua kota yang terpetakan.
Output: scripts/validate-mirror-jun.json"""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATE = "2026/6/21"
KEY = "2026-06-21"

def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                       "User-Agent": "azanusa-validation/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.load(r)
        except Exception:
            if i == tries - 1:
                return None
            time.sleep(1.0 + i)

def main():
    match = json.load(open(f"{HERE}/validate-match.json"))
    todo = [(c, m["kotaId"]) for c, m in match["map"].items() if m.get("kotaId")]
    print(f"mirror-jun: {len(todo)} kota")
    out = {}
    if os.path.exists(f"{HERE}/validate-mirror-jun.json"):
        out = json.load(open(f"{HERE}/validate-mirror-jun.json"))
    for i, (code, kid) in enumerate(todo):
        if code in out:
            continue
        j = get(f"https://api.myquran.com/v1/sholat/jadwal/{kid}/{DATE}")
        if j and j.get("status") and j.get("data", {}).get("jadwal"):
            out[code] = {"jadwal": j["data"]["jadwal"], "lokasi": j["data"].get("lokasi")}
        else:
            out[code] = {"error": str(j)[:120] if j else "gagal"}
        if (i + 1) % 100 == 0:
            print(f"  {i + 1}/{len(todo)}")
            json.dump(out, open(f"{HERE}/validate-mirror-jun.json", "w"), ensure_ascii=False)
        time.sleep(0.12)
    json.dump(out, open(f"{HERE}/validate-mirror-jun.json", "w"), ensure_ascii=False)
    ok = sum(1 for v in out.values() if "jadwal" in v)
    print(f"mirror-jun: {ok} sukses")

if __name__ == "__main__":
    main()
