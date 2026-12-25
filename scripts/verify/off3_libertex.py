#!/usr/bin/env python3
"""身体工房LIBERTEX（/gyms/libertex/*）：公式サイトを特定できないため全店 nostore（区分③やり直し・2026-12-25）。
Web検索（「身体工房LIBERTEX」公式・神戸トアロード・西明石）で公式サイトが見つからない（第三者の紹介記事 fitmap のみ。神戸トアロード店の住所は当サイトと同じだが公式ではない）。候補ドメイン（libertex.jp 等）も該当なし
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
MEMO = 'Web検索（「身体工房LIBERTEX」公式・神戸トアロード・西明石）で公式サイトが見つからない（第三者の紹介記事 fitmap のみ。神戸トアロード店の住所は当サイトと同じだが公式ではない）。候補ドメイン（libertex.jp 等）も該当なし'
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/libertex.json"), encoding="utf-8"))
out = {"brand": "libertex", "list_url": "", "common": {}, "stores": {p: {"status": "nostore", "src": "", "memo": "公式サイトを特定できない（推測で埋めない）。" + MEMO} for p in sorted(cfg["stores"])}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/libertex.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("libertex", len(out["stores"]), "nostore")
