#!/usr/bin/env python3
"""Ambition（/gyms/ambition/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25：ブランド名＋店舗名・住所（赤坂2-16-7 カイザー赤坂／天神町63-1 ヴェラハイツ神楽坂／六本木5-16-50 六本木デュープレックスM's）でWeb検索し、紹介記事の公式リンク（https://ambition-akasaka.studio.site/）とドメイン候補を確認したが、studio.site は HTTP 404（Studio の Page not found）で、ほかに名前と住所が当サイトと一致する公式サイトを特定できない（2026-12-25）。推測で埋めない
公式の文字が無いため全店 nostore。
使い方：python3 off3_ambition.py <保存先>（取得したページは無い。引数は他ブランドと揃えるためだけ）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
L = ''
MEMO = "ブランド名＋店舗名・住所（赤坂2-16-7 カイザー赤坂／天神町63-1 ヴェラハイツ神楽坂／六本木5-16-50 六本木デュープレックスM's）でWeb検索し、紹介記事の公式リンク（https://ambition-akasaka.studio.site/）とドメイン候補を確認したが、studio.site は HTTP 404（Studio の Page not found）で、ほかに名前と住所が当サイトと一致する公式サイトを特定できない（2026-12-25）。推測で埋めない"
out = {"brand": "ambition", "list_url": L, "common": {}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/ambition.json"), encoding="utf-8"))["stores"]):
    out["stores"][p] = {"status": "nostore", "src": L, "memo": MEMO}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/ambition.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["stores"]), "stores nostore")
