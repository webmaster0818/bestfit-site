#!/usr/bin/env python3
"""MPトレーニング（/gyms/mp/*）：公式サイトを特定できないため全店 nostore（区分③やり直し・2026-12-25）。
Web検索（「MPトレーニング」「MP TRANING」福島・伊達・南福島・鳥谷野字舘）で公式サイトが見つからない（求人情報・比較記事のみ）。候補ドメイン（mp-training.jp 等）も該当なし（mp-training.com はドイツの別事業者）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
MEMO = 'Web検索（「MPトレーニング」「MP TRANING」福島・伊達・南福島・鳥谷野字舘）で公式サイトが見つからない（求人情報・比較記事のみ）。候補ドメイン（mp-training.jp 等）も該当なし（mp-training.com はドイツの別事業者）'
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/mp.json"), encoding="utf-8"))
out = {"brand": "mp", "list_url": "", "common": {}, "stores": {p: {"status": "nostore", "src": "", "memo": "公式サイトを特定できない（推測で埋めない）。" + MEMO} for p in sorted(cfg["stores"])}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/mp.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("mp", len(out["stores"]), "nostore")
