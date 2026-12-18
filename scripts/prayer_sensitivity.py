#!/usr/bin/env python3
"""Sensitivitas waktu salat terhadap posisi geografis (pertanyaan presisi
kecamatan): berapa menit waktu berubah per 0,5° (~55 km) di tiap zona waktu.
"""
import json
import re
import urllib.request

REGIONS = "/home/z/my-project/src/data/regions.json"
SAMPLE = {"3171": "Jakarta Pusat (WIB)", "1410": "Kepulauan Meranti (WIB timur)",
          "7471": "Kota Makassar (WITA)", "9171": "Kota Jayapura (WIT)"}
AK = {"subuh": "Fajr", "terbit": "Sunrise", "zuhur": "Dhuhr",
      "asar": "Asr", "magrib": "Maghrib", "isya": "Isha"}


def fetch(lat: float, lng: float) -> dict | None:
    url = (f"https://api.aladhan.com/v1/timings/18-12-2026?latitude={lat}"
           f"&longitude={lng}&method=20&school=0")
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               "User-Agent": "azanusa-validation/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.load(r)["data"]["timings"]
    except Exception as e:
        print("gagal:", e)
        return None


def mins(v: str) -> int | None:
    m = re.match(r"(\d{1,2}):(\d{2})", v or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def main() -> None:
    regs = {r["code"]: r for r in json.load(open(REGIONS))["regencies"]}
    out = {}
    for code, label in SAMPLE.items():
        r = regs[code]
        lat, lng = r["lat"], r["lng"]
        base = fetch(lat, lng)
        if not base:
            continue
        shifts = {}
        for dlat, dlng, nama in [(0.5, 0, "utara+0,5"), (-0.5, 0, "selatan-0,5"),
                                 (0, 0.5, "timur+0,5"), (0, -0.5, "barat-0,5")]:
            t = fetch(lat + dlat, lng + dlng)
            if not t:
                continue
            for key, ak in AK.items():
                b, s = mins(base.get(ak)), mins(t.get(ak))
                if b is None or s is None:
                    continue
                shifts.setdefault(key, {})[nama] = s - b
        out[code] = {"nama": label, "lat": lat, "lng": lng, "shift": shifts}
        print(f"== {label} ==")
        for key, sh in shifts.items():
            parts = ", ".join(f"{n} {v:+d}'" for n, v in sh.items())
            print(f"  {key:7s}: {parts}")
        print()
    json.dump(out, open("/home/z/my-project/scripts/validate-sensitivity.json", "w"),
              ensure_ascii=False, indent=1)
    print("tersimpan: scripts/validate-sensitivity.json")


if __name__ == "__main__":
    main()
