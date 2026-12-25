#!/usr/bin/env python3
"""Body Make Studio Salus（/gyms/salus/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25：FitMap の特集記事「Body make studio salus」に載る公式リンク http://studiovif.com/ はドメイン売買サイト（hugedomains.com）へ転送され失効している。Web検索・ドメイン候補でも名前と住所が当サイトと一致する公式サイトを特定できない（2026-12-25）。推測で埋めない
公式の文字が無いため全店 nostore。
使い方：python3 off3_salus.py <保存先>（取得したページは無い。引数は他ブランドと揃えるためだけ）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
L = ''
MEMO = 'FitMap の特集記事「Body make studio salus」に載る公式リンク http://studiovif.com/ はドメイン売買サイト（hugedomains.com）へ転送され失効している。Web検索・ドメイン候補でも名前と住所が当サイトと一致する公式サイトを特定できない（2026-12-25）。推測で埋めない'
out = {"brand": "salus", "list_url": L, "common": {}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/salus.json"), encoding="utf-8"))["stores"]):
    out["stores"][p] = {"status": "nostore", "src": L, "memo": MEMO}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/salus.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["stores"]), "stores nostore")
