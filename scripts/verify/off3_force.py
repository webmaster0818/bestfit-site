#!/usr/bin/env python3
"""FORCE（/gyms/force/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25：ブランド名＋店舗住所（西蒲田7-65-9 第三青木ビル301／上原1-18-7 第五大貴ビル502）でWeb検索し、ドメイン候補も確認したが、名前と住所が当サイトと一致する公式サイトを特定できない（比較サイト fitmap.jp の掲載のみ。2026-12-25）。推測で埋めない
公式の文字が無いため全店 nostore。
使い方：python3 off3_force.py <保存先>（取得したページは無い。引数は他ブランドと揃えるためだけ）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
L = ''
MEMO = 'ブランド名＋店舗住所（西蒲田7-65-9 第三青木ビル301／上原1-18-7 第五大貴ビル502）でWeb検索し、ドメイン候補も確認したが、名前と住所が当サイトと一致する公式サイトを特定できない（比較サイト fitmap.jp の掲載のみ。2026-12-25）。推測で埋めない'
out = {"brand": "force", "list_url": L, "common": {}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/force.json"), encoding="utf-8"))["stores"]):
    out["stores"][p] = {"status": "nostore", "src": L, "memo": MEMO}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/force.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["stores"]), "stores nostore")
