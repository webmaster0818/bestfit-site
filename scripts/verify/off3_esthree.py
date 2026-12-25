#!/usr/bin/env python3
"""es three（/gyms/esthree/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25：旧公式とみられる esthree.jp は無関係の整体紹介サイト（seitai-osusume-select.com）へ転送され、esthree.com はドメイン駐車ページ（/lander）。Web検索でも名前と住所が当サイトと一致する公式サイトを特定できない（比較サイトの掲載のみ。2026-12-25）。推測で埋めない
公式の文字が無いため全店 nostore。
使い方：python3 off3_esthree.py <保存先>（取得したページは無い。引数は他ブランドと揃えるためだけ）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
L = ''
MEMO = '旧公式とみられる esthree.jp は無関係の整体紹介サイト（seitai-osusume-select.com）へ転送され、esthree.com はドメイン駐車ページ（/lander）。Web検索でも名前と住所が当サイトと一致する公式サイトを特定できない（比較サイトの掲載のみ。2026-12-25）。推測で埋めない'
out = {"brand": "esthree", "list_url": L, "common": {}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/esthree.json"), encoding="utf-8"))["stores"]):
    out["stores"][p] = {"status": "nostore", "src": L, "memo": MEMO}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/esthree.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["stores"]), "stores nostore")
