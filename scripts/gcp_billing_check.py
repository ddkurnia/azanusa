#!/usr/bin/env python3
"""Cek billing project azanusa memakai token OAuth user (dari configstore CLI).
Hanya mencetak status billingEnabled — tidak ada data sensitif lain.
"""
import json
import os
import sys
import urllib.error
import urllib.request

CONFIGSTORE = os.path.expanduser("~/.config/configstore/firebase-tools.json")
CLIENT_ID = "563584335869-fgrhgmd47bqnekij5i8b5pr03ho849e6.apps.googleusercontent.com"
CLIENT_SECRET = "j9iVZfS8kkCEFUPaAeJV0sAi"


def main() -> None:
    cfg = json.load(open(CONFIGSTORE))
    refresh = cfg["tokens"]["refresh_token"]
    data = (f"client_id={CLIENT_ID}&client_secret={CLIENT_SECRET}"
            f"&refresh_token={refresh}&grant_type=refresh_token").encode()
    req = urllib.request.Request(
        "https://accounts.google.com/o/oauth2/token", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        token = json.load(r)["access_token"]

    req = urllib.request.Request(
        "https://cloudbilling.googleapis.com/v1/projects/azanusa/billingInfo",
        headers={"Authorization": "Bearer " + token, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            info = json.load(r)
        print("billingEnabled =", info.get("billingEnabled"))
        name = info.get("billingAccountName", "")
        print("billingAccount  =", name.rsplit("/", 1)[-1] if name else "(tidak terhubung)")
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, ":", e.read().decode()[:300])


if __name__ == "__main__":
    main()
