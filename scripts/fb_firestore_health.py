#!/usr/bin/env python3
"""Diagnostik kesehatan push AZANUSA via kredensial Admin (FIREBASE_* di .env).

1. Mint access token dari service account key (memverifikasi kunci baru berfungsi).
2. Baca koleksi users/{uid} di Firestore (read-only).
3. Rangkum: jumlah perangkat aktif/nonaktif, alasan penonaktifan, token/wilayah
   hilang, lastNotified terbaru. Tidak pernah mencetak token/uid penuh.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

import jwt  # PyJWT

HERE = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(os.path.dirname(HERE), ".env")


def load_env() -> dict:
    env = {}
    for line in open(ENV_PATH).read().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    # Kredensial service account tahan-recycle (ditulis fb_admin_setup.py):
    # .env bisa di-reset provisioner sandbox saat boot, salinan ini tidak.
    cred_path = os.path.join(HERE, "fb-admin-cred.json")
    if os.path.exists(cred_path):
        try:
            env.update(json.load(open(cred_path)))
        except Exception as e:
            print(f"peringatan: fb-admin-cred.json tidak terbaca ({e})")
    return env


def mint_token(client_email: str, private_key: str) -> str:
    now = int(time.time())
    payload = {
        "iss": client_email,
        "scope": "https://www.googleapis.com/auth/cloud-platform",
        "aud": "https://accounts.google.com/o/oauth2/token",
        "exp": now + 3600,
        "iat": now,
    }
    assertion = jwt.encode(payload, private_key, algorithm="RS256")
    data = ("grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer"
            f"&assertion={assertion}").encode()
    req = urllib.request.Request(
        "https://accounts.google.com/o/oauth2/token", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]


def fs_get(token: str, path: str) -> dict:
    req = urllib.request.Request(
        f"https://firestore.googleapis.com/v1/{path}",
        headers={"Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} dari Firestore:", e.read().decode()[:400])
        sys.exit(1)


def main() -> None:
    env = load_env()
    proj = env.get("FIREBASE_PROJECT_ID", "azanusa")
    email = env["FIREBASE_CLIENT_EMAIL"]
    key = env["FIREBASE_PRIVATE_KEY"].replace("\\n", "\n")

    print("KREDENSIAL:", email.split("@")[0], "@", proj, "(kunci: len", len(key), ")")
    token = mint_token(email, key)
    print("SERVICE ACCOUNT KEY: VALID — access token OK")

    docs = fs_get(token, f"projects/{proj}/databases/%28default%29/documents/users?pageSize=300")
    users = docs.get("documents", [])
    total = len(users)
    enabled, disabled, no_token, no_region = [], [], [], []
    today_keys = 0
    for d in users:
        fields = d.get("fields", {})
        uid = d["name"].rsplit("/", 1)[-1]
        short = uid[:6] + "…"

        def val(k, inner=None):
            v = fields.get(k)
            if v is None:
                return ""
            if inner:
                m = v.get("mapValue", {}).get("fields", {})
                iv = m.get(inner)
                if iv:
                    return next(iter(iv.values()))
                return ""
            return next(iter(v.values()))

        loc = fields.get("location", {}).get("mapValue", {}).get("fields", {})
        region = next(iter(loc.get("code", {}).values()), "") if loc else ""
        notified = fields.get("lastNotified", {}).get("mapValue", {}).get("fields", {})
        keys_today = [k for k in notified if k.startswith("2026-12-17:")]
        today_keys += len(keys_today)

        rec = {
            "uid": short,
            "pushEnabled": val("pushEnabled"),
            "reason": val("pushDisabledReason")[:60],
            "region": region,
            "hasToken": "pushToken" in fields,
            "sentToday": len(keys_today),
        }
        if rec["pushEnabled"] is True:
            enabled.append(rec)
        elif rec["pushEnabled"] is False:
            disabled.append(rec)
        if not rec["hasToken"]:
            no_token.append(short)
        if not rec["region"]:
            no_region.append(short)

    print(f"PERANGKAT TERDAFTAR: {total}")
    print(f"  aktif (pushEnabled=true) : {len(enabled)}")
    print(f"  nonaktif (pushEnabled=false): {len(disabled)}")
    print(f"  tanpa pushToken         : {len(no_token)}")
    print(f"  tanpa region            : {len(no_region)}")
    print(f"  notifikasi terkirim utk 2026-12-17 (Subuh dsb.): {today_keys} kunci")
    for rec in (enabled + disabled):
        flag = "AKTIF " if rec["pushEnabled"] is True else "MATI  "
        print(f"  [{flag}] {rec['uid']} region={rec['region'] or '-'} "
              f"token={'ada' if rec['hasToken'] else 'TIDAK'} "
              f"terkirimHariIni={rec['sentToday']} "
              + (f"alasan={rec['reason']}" if rec["reason"] else ""))


if __name__ == "__main__":
    main()
