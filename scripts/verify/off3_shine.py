#!/usr/bin/env python3
"""SHINE（/gyms/shine/*）：公式サイトを特定できないため全店 nostore（区分③やり直し・2026-12-25）。
Web検索（「SHINE パーソナルジム 柏 牛久 上柏田」「柏2-9-7」）で公式サイトが見つからない（比較記事のみ）。検索では柏2-9-7 は別施設（アルシェ柏）の住所として出る。候補ドメイン（shine-gym.jp 等）も該当なし
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
MEMO = 'Web検索（「SHINE パーソナルジム 柏 牛久 上柏田」「柏2-9-7」）で公式サイトが見つからない（比較記事のみ）。検索では柏2-9-7 は別施設（アルシェ柏）の住所として出る。候補ドメイン（shine-gym.jp 等）も該当なし'
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/shine.json"), encoding="utf-8"))
out = {"brand": "shine", "list_url": "", "common": {}, "stores": {p: {"status": "nostore", "src": "", "memo": "公式サイトを特定できない（推測で埋めない）。" + MEMO} for p in sorted(cfg["stores"])}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/shine.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("shine", len(out["stores"]), "nostore")
