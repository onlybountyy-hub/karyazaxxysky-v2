#!/usr/bin/env python3
"""Segarkan data/novels.json dari halaman publik novel.

Hanya membaca halaman publik (tanpa login/token). Bab terbaru dideteksi
dari pola teks publik; bila tidak ketemu, nilai lama dipertahankan.
Pipeline novel juga boleh menulis novels.json langsung tiap rilis 13:00 WIB,
lalu workflow ini menjaga badge tetap sinkron.
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "novels.json"
WIB = timezone(timedelta(hours=7))

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 karyazaxxysky-updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")

def detect_latest(novel):
    url = novel.get("url") or ""
    if not url:
        return None
    try:
        html = fetch(url)
    except Exception as e:
        print(f"skip {novel['id']}: {e}", file=sys.stderr)
        return None
    nums = [int(x) for x in re.findall(r"[Bb]ab[\s\-]*(\d{1,3})\b", html)]
    nums = [n for n in nums if 1 <= n <= 300]
    return max(nums) if nums else None

def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    changed = False
    for novel in data["novels"]:
        latest = detect_latest(novel)
        if latest and latest > int(novel.get("latest_chapter") or 0):
            novel["latest_chapter"] = latest
            if novel.get("free"):
                novel["badge"] = f"Gratis sampai tamat · Bab 1-{latest}"
            changed = True
            print(f"{novel['id']}: bab terbaru -> {latest}")
    if changed:
        data["updated_at"] = datetime.now(WIB).isoformat()
        DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("novels.json diperbarui")
    else:
        print("tidak ada perubahan")

if __name__ == "__main__":
    main()
