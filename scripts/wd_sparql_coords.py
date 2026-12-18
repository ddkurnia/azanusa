#!/usr/bin/env python3
"""Ambil koordinat Wikidata untuk seluruh kab/kota Indonesia:
   entitas regency (P625) + ibu kota via P36 -> koordinat ibu kota (P625)."""
import json, sys, time, urllib.request, urllib.parse

QUERY = """
SELECT ?reg ?regLabel ?regCoord ?cap ?capLabel ?capCoord WHERE {
  ?reg wdt:P31/wdt:P279* wd:Q10864048 ; wdt:P17 wd:Q252 .
  OPTIONAL { ?reg wdt:P625 ?regCoord . }
  OPTIONAL { ?reg wdt:P36 ?cap . ?cap wdt:P625 ?capCoord . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "id,en". }
}
"""

def run_sparql():
    last_err = None
    endpoints = [
        ("https://qlever.cs.uni-freiburg.de/api/wikidata", QUERY),
        ("https://query.wikidata.org/sparql?format=json&query=", QUERY),
    ]
    for attempt in range(4):
        for base, q in endpoints:
            url = base + urllib.parse.quote(q)
            req = urllib.request.Request(url, headers={
                "Accept": "application/sparql-results+json",
                "User-Agent": "azanusa-region-validation/1.0 (contact: dev)"})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    return json.load(r)
            except Exception as e:
                last_err = e
                print(f"  endpoint gagal ({e}); coba lainnya…", file=sys.stderr)
                time.sleep(2)
        time.sleep(10 * (attempt + 1))
    raise last_err

def pt(binding_val):
    import re
    m = re.match(r"Point\((-?[0-9.]+) (-?[0-9.]+)\)", binding_val or "")
    return (float(m.group(2)), float(m.group(1))) if m else None

out = {}
data = run_sparql()
for b in data["results"]["bindings"]:
    uri = b["reg"]["value"]
    label = b.get("regLabel", {}).get("value", "")
    reg_coord = pt(b.get("regCoord", {}).get("value"))
    cap_uri = b.get("cap", {}).get("value", "")
    cap_label = b.get("capLabel", {}).get("value", "")
    cap_coord = pt(b.get("capCoord", {}).get("value"))
    out[uri] = {"label": label, "regCoord": reg_coord,
                "cap": cap_uri.rsplit("/", 1)[-1] if cap_uri else None,
                "capLabel": cap_label, "capCoord": cap_coord}
json.dump(out, open("/home/z/my-project/scripts/wd-regency-coords.json", "w"), ensure_ascii=False)
print("entries:", len(out))
