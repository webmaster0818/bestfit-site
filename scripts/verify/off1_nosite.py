#!/usr/bin/env python3
"""区分①：公式サイトを特定できないブランド（exe・triplem・baysfit・linou・racine・vase）を status "nostore" で書き出す。
2026-12-25 にブランド名・店名・住所で検索したが、出てくるのは比較サイト・口コミサイト・レンタルスペース予約サイトだけで、公式サイトを特定できなかった
（比較サイト等は出典に使わない）。
出力：docs/verify-2026/official1/<brand>.json
使い方：python3 scripts/verify/off1_nosite.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
NS = {
 "exe": (["komazawadaigaku", "toritsuuniv"], "公式サイトを特定できない（2026-12-25 検索。結果は比較サイト・口コミサイトのみ）"),
 "triplem": (["omotesando", "roppongi"], "公式サイトを特定できない（2026-12-25 検索。結果は比較サイト・口コミサイトのみ）"),
 "baysfit": (["yokohama"], "公式サイトを特定できない（2026-12-25 検索。結果は比較サイトのみで、比較サイトの間でも所在地が野毛町・元町など食い違う）"),
 "linou": (["esaka"], "公式サイトを特定できない（2026-12-25 検索。結果は比較サイトのみ）"),
 "racine": (["shijokarasuma"], "公式サイトを特定できない（2026-12-25 検索。結果は比較サイト・紹介記事のみで、公式HPのURLを確認できない）"),
 "vase": (["fujisawa"], "公式サイトを特定できない（2026-12-25 検索。同じ住所の施設はレンタルスペース予約サイトに時間貸しのレンタルジムとして掲載されているのみ）"),
}
for b, (ss, m) in NS.items():
    out = {"brand": b, "checked": "2026-12-25", "list_url": "", "common": {}, "stores": {f"/gyms/{b}/{s}": {"status": "nostore", "src": "", "memo": m} for s in ss}}
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official1/{b}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(b, len(ss))
