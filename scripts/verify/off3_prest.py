#!/usr/bin/env python3
"""PREST（/gyms/prest/*）の公式の値を書き写す（区分③やり直し・batch5）。
当サイトの味噌天神店（大江5丁目3-33 シティネットビル2F A号室）。公式候補 prest-fit.com は 2026-12-25 時点で lamua-fit.com/kumamoto
（LAMUA 水前寺・大江店：大江3丁目2-40 ゆめマート大江1階）へ転送され、PREST・味噌天神・大江5-3-33 の記載なし → 公式を特定できず nostore
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]
s = text(open(os.path.join(SRC, "pages", "prest-fit_com_.html"), encoding="utf-8", errors="ignore").read())
assert "LAMUA水前寺・大江店" in s and "大江3丁目2-40" in s and "PREST" not in s.upper() and "味噌天神" not in s
out = {"brand": "prest", "list_url": "https://prest-fit.com/", "common": {}, "stores": {"/gyms/prest/misotenjin": {"status": "nostore", "src": "https://prest-fit.com/",
    "memo": "公式候補 prest-fit.com は https://lamua-fit.com/kumamoto へ転送され、表示は「LAMUA水前寺・大江店」（熊本市中央区大江3丁目2-40 ゆめマート大江1階）。PREST・味噌天神店・当サイトの住所（大江5丁目3-33 シティネットビル2F A号室）の記載が無く、店名・住所の一致する公式ページを特定できない。移転・ブランド変更の告知も画面の文字には無い（2026-12-25）。値は転記していない"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/prest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["stores"])
