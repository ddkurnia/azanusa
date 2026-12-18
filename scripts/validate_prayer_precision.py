#!/usr/bin/env python3
"""Validasi presisi jadwal salat AZANUSA di seluruh 514 kabupaten/kota.

Tahap (checkpoint JSON agar bisa dilanjutkan):
  match   : petakan 514 region -> id kota myQuran (cermin jadwal resmi Kemenag)
  app     : ambil jadwal aplikasi (produksi, sumber hisab astronomis utama)
  mirror  : ambil jadwal resmi Kemenag via cermin myQuran utk tanggal sama
  compare : hitung deviasi per waktu salat + statistik + anomali

Pemakaian: python3 scripts/validate_prayer_precision.py <tahap>
"""
import json
import os
import re
import statistics
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
REGIONS = os.path.join(PROJ, "src", "data", "regions.json")
PROD = "https://azanusa.vercel.app"
TODAY = os.environ.get("VALIDATE_DATE", "2026-12-18")

PRAYERS = ["subuh", "terbit", "zuhur", "asar", "magrib", "isya"]
MIRROR_KEYS = {"subuh": "subuh", "terbit": "terbit", "zuhur": "dzuhur",
               "asar": "ashar", "magrib": "maghrib", "isya": "isya"}


def get_json(url: str, tries: int = 3, sleep: float = 0.12) -> dict | None:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                       "User-Agent": "azanusa-validation/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.load(r)
        except Exception as e:
            if i == tries - 1:
                print(f"  GAGAL {url[:80]}: {e}", file=sys.stderr)
                return None
            time.sleep(1.0 + i)


def hhmm_to_min(s: str) -> int | None:
    try:
        h, m = s.strip().split(":")[:2]
        h, m = int(h), int(m)
        if 0 <= h < 24 and 0 <= m < 60:
            return h * 60 + m
    except Exception:
        pass
    return None


def load_state(name: str) -> dict:
    p = os.path.join(HERE, f"validate-{name}.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def save_state(name: str, obj: dict) -> None:
    p = os.path.join(HERE, f"validate-{name}.json")
    json.dump(obj, open(p, "w"), ensure_ascii=False)


def norm(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalnum())


# Nama lama/alias wilayah yang berganti nama (myQuran/Kemenag memakai nama lama)
ALIAS = {"tanimbar": "Maluku Tenggara Barat", "toba": "Toba Samosir",
         "pasangkayu": "Mamuju Utara"}


def keywords_for(name: str) -> list[str]:
    full = name
    for pre in ("Kabupaten Administrasi ", "Kota Administrasi ", "Kabupaten ", "Kota "):
        if full.startswith(pre):
            full = full[len(pre):]
            break
    if "Administrasi" in full:
        full = full.replace("Administrasi ", "")
    full = full.replace("Kep. ", "Kepulauan ").replace("Kep ", "Kepulauan ")
    for k, v in ALIAS.items():
        if norm(k) in norm(full):
            full = v
    words = full.split()
    kws = [full]
    if len(words) > 1:
        kws.append(" ".join(words[:-1]))
        kws.append(words[0])
    return list(dict.fromkeys(kws))


# ---------------- Tahap 1: pemetaan wilayah ----------------

def match_regions() -> dict:
    state = load_state("match")
    if state.get("done"):
        print("match: sudah ada (skip)")
        return state
    regs = json.load(open(REGIONS))["regencies"]
    kota = get_json("https://api.myquran.com/v1/sholat/kota/semua")
    if not kota or not kota.get("status"):
        sys.exit("GAGAL ambil daftar kota myQuran")
    data = kota["data"]
    print(f"kota myQuran: {len(data)}")
    out = {}
    for r in regs:
        full = (r["name"].replace("Kabupaten ", "").replace("Kota ", "").strip())
        want_type = "kota" if r["name"].lower().startswith("kota") else "kab"
        keywords = keywords_for(r["name"])
        best, best_score = None, 0
        best_kw = None
        for k in data:
            loc = norm(k["lokasi"])
            loc_alt = loc
            for pre in ("kabupaten", "kotamadya", "kota", "kab"):
                if loc.startswith(pre):
                    loc_alt = loc[len(pre):]
                    break
            is_kota_loc = k["lokasi"].lower().startswith(("kota", "kotamadya"))
            for kw_i, kw in enumerate(keywords):
                t = norm(kw)
                score = 0
                if loc == t or loc_alt == t:
                    score = 100
                elif len(t) >= 5 and (loc_alt.startswith(t) or loc.startswith(t)):
                    score = 80
                elif len(t) >= 5 and (t in loc_alt or t in loc):
                    score = 60
                elif len(t) >= 5 and loc_alt in t:
                    score = 50
                if score == 0:
                    continue
                if (want_type == "kota" and is_kota_loc) or (want_type == "kab" and not is_kota_loc):
                    score += 5
                if score > best_score or (score == best_score and best is not None and kw_i < (best_kw if best_kw is not None else 99)):
                    best, best_score, best_kw = k, score, kw_i
        out[r["code"]] = {
            "name": r["name"], "prov": r["prov"], "tz": r["tz"],
            "lat": r.get("lat"), "lng": r.get("lng"),
            "kotaId": best["id"] if best else None,
            "kotaLokasi": best["lokasi"] if best else None,
            "score": best_score,
            "matched_by": best_kw if best else None,  # 0=nama penuh eksak; >0=kata induk/alias
        }
    matched = sum(1 for v in out.values() if v["kotaId"])
    # Wilayah yang TIDAK ADA di cermin resmi (pencadang aplikasi -> Aladhan):
    # padanannya kota lain (KOTA PADANG ≠ Padangsidimpuan/Padang Panjang) — buang.
    for k, v in out.items():
        if "padangsidimpuan" in norm(v["name"]) or norm(v["name"]).endswith("padangpanjang"):
            v["kotaId"] = None
            v["kotaLokasi"] = None
            v["score"] = 0
            v["matched_by"] = None
            v["note"] = "tidak ada di cermin myQuran; pencadang aplikasi: Aladhan metode Kemenag"
            matched -= 1
    weak = {k: v for k, v in out.items() if v["kotaId"] and v["score"] < 100}
    print(f"terpetakan: {matched}/{len(regs)}; skor non-eksak (<100): {len(weak)}")
    for k, v in list(weak.items())[:30]:
        print(f"  [lemah] {v['name']} -> {v['kotaLokasi']} (skor {v['score']})")
    for k, v in out.items():
        if not v["kotaId"]:
            print(f"  [TANPA MATCH] {v['name']}")
    state = {"done": True, "map": out}
    save_state("match", state)
    return state


# ---------------- Tahap 2: jadwal aplikasi (produksi) ----------------

def fetch_app() -> dict:
    state = load_state("app")
    regs = json.load(open(REGIONS))["regencies"]
    todo = [r["code"] for r in regs if r["code"] not in state]
    print(f"app: {len(regs) - len(todo)}/{len(regs)} sudah, ambil {len(todo)}…")
    for i, code in enumerate(todo):
        j = get_json(f"{PROD}/api/prayer-times?code={code}&date={TODAY}")
        if not j or not j.get("ok"):
            j = get_json(f"{PROD}/api/prayer-times?code={code}") or {}
        if j.get("ok"):
            sched = j["schedule"]
            times = {t["key"]: t["utcISO"] for t in sched["times"]}
            extras = {t["key"]: t["utcISO"] for t in sched.get("extras", [])}
            state[code] = {"times": times, "extras": extras,
                           "source": sched["source"]["id"]}
        else:
            state[code] = {"error": str(j)[:200]}
        if (i + 1) % 50 == 0:
            print(f"  app {i + 1}/{len(todo)}")
            save_state("app", state)
        time.sleep(0.12)
    save_state("app", state)
    ok = sum(1 for v in state.values() if "times" in v)
    print(f"app: {ok}/{len(regs)} sukses")
    return state


# ---------------- Tahap 3: jadwal resmi Kemenag (cermin) ----------------

def fetch_mirror(match: dict) -> dict:
    state = load_state("mirror")
    todo = [(c, m["kotaId"]) for c, m in match["map"].items()
            if m["kotaId"] and c not in state]
    print(f"mirror: {len(todo)} permintaan baru…")
    y, m_, d = TODAY.split("-")
    for i, (code, kota_id) in enumerate(todo):
        j = get_json(f"https://api.myquran.com/v1/sholat/jadwal/{kota_id}/{int(y)}/{int(m_)}/{int(d)}")
        if j and j.get("status") and j.get("data", {}).get("jadwal"):
            state[code] = {"jadwal": j["data"]["jadwal"], "lokasi": j["data"].get("lokasi")}
        else:
            state[code] = {"error": str(j)[:200] if j else "gagal"}
        if (i + 1) % 50 == 0:
            print(f"  mirror {i + 1}/{len(todo)}")
            save_state("mirror", state)
        time.sleep(0.12)
    save_state("mirror", state)
    ok = sum(1 for v in state.values() if "jadwal" in v)
    print(f"mirror: {ok} sukses")
    return state


# ---------------- Tahap 3b: Aladhan metode 20 (validasi mesin independen) ----------------

def fetch_aladhan() -> dict:
    state = load_state("akadhan")
    regs = json.load(open(REGIONS))["regencies"]
    todo = [r for r in regs if r["code"] not in state]
    print(f"aladhan: {len(regs) - len(todo)}/{len(regs)} sudah, ambil {len(todo)}…")
    d, m, y = TODAY.split("-")[2], TODAY.split("-")[1], TODAY.split("-")[0]
    for i, r in enumerate(todo):
        url = (f"https://api.aladhan.com/v1/timings/{d}-{m}-{y}"
               f"?latitude={r['lat']}&longitude={r['lng']}&method=20&school=0")
        j = get_json(url)
        t = (j or {}).get("data", {}).get("timings") or {}
        if t:
            state[r["code"]] = {"timings": t}
        else:
            state[r["code"]] = {"error": str(j)[:200] if j else "gagal"}
        if (i + 1) % 50 == 0:
            print(f"  aladhan {i + 1}/{len(todo)}")
            save_state("akadhan", state)
        time.sleep(0.1)
    save_state("akadhan", state)
    ok = sum(1 for v in state.values() if "timings" in v)
    print(f"aladhan: {ok} sukses")
    return state


def _aladhan_min(t: dict, key: str) -> int | None:
    v = t.get(key)
    if not v:
        return None
    m = re.match(r"(\d{1,2}):(\d{2})", v.strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


# ---------------- Tahap 4: bandingkan ----------------

def compare(match: dict, app: dict, mirror: dict, akadhan: dict | None = None) -> dict:
    AK_KEYS = {"subuh": "Fajr", "terbit": "Sunrise", "zuhur": "Dhuhr",
               "asar": "Asr", "magrib": "Maghrib", "isya": "Isha"}
    rows = []
    for code, m in match["map"].items():
        a, mi = app.get(code, {}), mirror.get(code, {})
        row = {"code": code, "name": m["name"], "prov": m["prov"], "tz": m["tz"],
               "kota": m["kotaLokasi"], "app_source": a.get("source"),
               "matched_by": m.get("matched_by")}
        if "times" not in a:
            row["status"] = f"app gagal: {a.get('error', '?')[:80]}"
            rows.append(row)
            continue
        row["status"] = "ok"
        TZ_OFF = {"Asia/Jakarta": 7, "Asia/Makassar": 8, "Asia/Jayapura": 9}
        off = TZ_OFF[m["tz"]]
        app_utc = {**a["times"], **a["extras"]}
        app_min = {}
        for k, iso in app_utc.items():
            utc_min = int(iso[11:13]) * 60 + int(iso[14:16])
            app_min[k] = (utc_min + off * 60) % 1440  # menit lokal hari itu
        row["official_status"] = (
            "tanpa tabel" if not m.get("kotaId") else
            ("padanan-induk" if m.get("matched_by", 0) and m.get("matched_by") is not None else "eksak"))
        if "jadwal" in mi and m.get("kotaId"):
            for key in PRAYERS:
                mv = mi["jadwal"].get(MIRROR_KEYS[key])
                am, km = app_min.get(key), hhmm_to_min(mv) if mv else None
                row[f"app_{key}"] = f"{am // 60:02d}:{am % 60:02d}" if am is not None else ""
                row[f"kemenag_{key}"] = mv or ""
                row[f"delta_{key}"] = (am - km) if (am is not None and km is not None) else None
        else:
            row["mirror_error"] = mi.get("error", "tanpa pemetaan")[:60]
        # Validasi mesin: aplikasi vs Aladhan metode 20 (kriteria + koordinat sama)
        ak = (akadhan or {}).get(code, {})
        if "timings" in ak:
            for key in PRAYERS:
                km = _aladhan_min(ak["timings"], AK_KEYS[key])
                am = app_min.get(key)
                row[f"akadhan_{key}"] = f"{km // 60:02d}:{km % 60:02d}" if km is not None else ""
                row[f"deltaAk_{key}"] = (am - km) if (am is not None and km is not None) else None
        else:
            row["akadhan_error"] = ak.get("error", "tanpa data")[:60]
        rows.append(row)

    summary = {"tanggal": TODAY, "n": len(rows),
               "klasifikasi": {"eksak": 0, "padanan-induk": 0, "tanpa tabel": 0},
               "resmi": {"per_prayer": {}, "flag3": {}, "flag5": {}},
               "mesin_vs_aladhan": {"per_prayer": {}, "flag3": {}, "flag5": {}},
               "errors": []}
    for row in rows:
        if row["status"] != "ok":
            summary["errors"].append({"name": row["name"], "status": row["status"]})
            continue
        summary["klasifikasi"][row["official_status"]] += 1
    for key in PRAYERS:
        ds = [r[f"delta_{key}"] for r in rows if r.get(f"delta_{key}") is not None]
        if ds:
            summary["resmi"]["per_prayer"][key] = {
                "n": len(ds), "min": min(ds), "max": max(ds),
                "mean": round(statistics.mean(ds), 2),
                "median": statistics.median(ds),
                "p95": sorted(ds)[int(len(ds) * 0.95) - 1]}
            summary["resmi"]["flag3"][key] = sum(1 for x in ds if abs(x) > 3)
            summary["resmi"]["flag5"][key] = sum(1 for x in ds if abs(x) > 5)
        ds2 = [r[f"deltaAk_{key}"] for r in rows if r.get(f"deltaAk_{key}") is not None]
        if ds2:
            summary["mesin_vs_aladhan"]["per_prayer"][key] = {
                "n": len(ds2), "min": min(ds2), "max": max(ds2),
                "mean": round(statistics.mean(ds2), 2),
                "median": statistics.median(ds2),
                "p95": sorted(ds2)[int(len(ds2) * 0.95) - 1]}
            summary["mesin_vs_aladhan"]["flag3"][key] = sum(1 for x in ds2 if abs(x) > 3)
            summary["mesin_vs_aladhan"]["flag5"][key] = sum(1 for x in ds2 if abs(x) > 5)
    out = {"summary": summary, "rows": rows}
    save_state("compare", out)
    print(json.dumps(summary, ensure_ascii=False, indent=1)[:2400])
    return out


def main() -> None:
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("all", "match"):
        match = match_regions()
    else:
        match = load_state("match")
    if stage in ("all", "app"):
        fetch_app()
    if stage in ("all", "mirror"):
        fetch_mirror(match)
    if stage in ("all", "akadhan"):
        fetch_aladhan()
    if stage in ("all", "compare"):
        compare(match, load_state("app"), load_state("mirror"), load_state("akadhan"))


if __name__ == "__main__":
    main()
