#!/usr/bin/env python3
"""NINE（/gyms/nine/hamamatsu）の公式の値を書き写す（区分①やり直し）。
公式：www.ninegym.online。トップの店舗一覧は 浜松高林店・浜松葵東店・浜松大平台店・浜松蒲店 の4店（各店ページも取得）。
当サイトの「浜松店（静岡県浜松市中区西浅田2-6-25）」と同じ店名・住所の店は公式に無い → closed
使い方：python3 scripts/verify/off1_nine.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://www.ninegym.online/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
L = [l for l in text(open(os.path.join(SRC, "pages", fn(U) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]
ST = []
for i, l in enumerate(L):
    if l == "パーソナルトレーニングジム NINE" and i + 4 < len(L) and L[i + 2].replace("　", "") == "住所":
        ST.append(f"{L[i + 1]}（{L[i + 4]}）")
assert len(ST) == 4, ST
allt = " ".join(text(open(f, encoding="utf-8").read()) for f in glob.glob(os.path.join(SRC, "pages", "*.html")))
assert "西浅田" not in allt
o = {"status": "closed", "src": U, "evidence": "公式の店舗一覧（トップ）：" + "・".join(ST),
     "memo": "公式の店舗は浜松の4店で、当サイトの「浜松店（西浅田2-6-25）」と同じ店名・住所の店は無い（公式の全取得ページに「西浅田」の記載なし）"}
out = {"brand": "nine", "checked": "2026-12-25", "list_url": U, "common": {}, "stores": {"/gyms/nine/hamamatsu": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/nine.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o["evidence"])
