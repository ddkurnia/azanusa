#!/usr/bin/env python3
"""Ambil SEMUA tabel jadwalsholat.org (536 kota) utk Des 2026 + Juni 2026.
Output: scripts/jsw-tables.json  {id: {"nama":..., "dec": {...}, "jun": {...}}}
Kolom halaman: imsak, subuh, terbit, dhuha, dzuhur, ashar, maghrib, isya."""
import json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://jadwalsholat.org/jadwal-sholat/monthly.php?id={id}&m={m}&y={y}"

def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (azanusa-validation/1.0)"})
            return urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "replace")
        except Exception:
            if i == tries - 1:
                return None
            time.sleep(1.5 + i)

def parse(html):
    title = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    title = re.sub(r"<[^>]+>", "", title.group(1)).strip() if title else ""
    out = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if not cells:
            continue
        clean = [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in cells]
        if re.match(r"^\d{1,2}$", clean[0] or ""):
            out[clean[0]] = clean[1:9]  # imsak..isya
    return title, out

def main():
    cities = json.load(open(f"{HERE}/jsw-cities.json"))
    out = {}
    if os.path.exists(f"{HERE}/jsw-tables.json"):
        out = json.load(open(f"{HERE}/jsw-tables.json"))
    total = len(cities)
    for i, (val, name) in enumerate(cities):
        rec = out.setdefault(val, {"nama": name})
        if "dec" in rec and "jun" in rec:
            continue
        hd = fetch(BASE.format(id=val, m=12, y=2026))
        if hd:
            _, d = parse(hd)
            if d:
                rec["dec"] = d
        time.sleep(0.12)
        hj = fetch(BASE.format(id=val, m=6, y=2026))
        if hj:
            _, j = parse(hj)
            if j:
                rec["jun"] = j
        time.sleep(0.12)
        if (i + 1) % 50 == 0:
            print(f"  {i + 1}/{total}")
            json.dump(out, open(f"{HERE}/jsw-tables.json", "w"), ensure_ascii=False)
    json.dump(out, open(f"{HERE}/jsw-tables.json", "w"), ensure_ascii=False)
    okd = sum(1 for v in out.values() if "dec" in v)
    okj = sum(1 for v in out.values() if "jun" in v)
    print(f"jsw: dec {okd}/{total}, jun {okj}/{total}")

if __name__ == "__main__":
    main()
