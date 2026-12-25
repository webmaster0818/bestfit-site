#!/usr/bin/env python3
"""RDC GYM（/gyms/rdcgym/*）：公式サイトを特定できないため全店 nostore（区分③やり直し・2026-12-25）。
Web検索（「RDC GYM」目黒・神田小川町・OUTDOOR PLAZA・低酸素）で公式サイトが見つからない（地域情報サイト・紹介記事のみ）。候補ドメイン（rdc-gym.com 等）も該当なし
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
MEMO = 'Web検索（「RDC GYM」目黒・神田小川町・OUTDOOR PLAZA・低酸素）で公式サイトが見つからない（地域情報サイト・紹介記事のみ）。候補ドメイン（rdc-gym.com 等）も該当なし'
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/rdcgym.json"), encoding="utf-8"))
out = {"brand": "rdcgym", "list_url": "", "common": {}, "stores": {p: {"status": "nostore", "src": "", "memo": "公式サイトを特定できない（推測で埋めない）。" + MEMO} for p in sorted(cfg["stores"])}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rdcgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rdcgym", len(out["stores"]), "nostore")
