#!/usr/bin/env python3
"""Halle（/gyms/halle/*）：公式サイトを特定できないため全店 nostore（区分③やり直し・2026-12-25）。
Web検索（「Halle/ハレ パーソナルジム 四ツ谷 三栄町 萬寿ビル」「天神町77-1」）と候補ドメイン（halle-gym.com 等）で探したが、当サイトの店名・住所（四ツ谷三栄町2-1 萬寿ビル102／天神町77-1 Jビル1階）と一致する公式サイトなし。検索で出た「PersonalstudioHalle」は四谷4-3-1 ワールド四谷ビルB1F で住所が一致しないため採らない
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
MEMO = 'Web検索（「Halle/ハレ パーソナルジム 四ツ谷 三栄町 萬寿ビル」「天神町77-1」）と候補ドメイン（halle-gym.com 等）で探したが、当サイトの店名・住所（四ツ谷三栄町2-1 萬寿ビル102／天神町77-1 Jビル1階）と一致する公式サイトなし。検索で出た「PersonalstudioHalle」は四谷4-3-1 ワールド四谷ビルB1F で住所が一致しないため採らない'
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/halle.json"), encoding="utf-8"))
out = {"brand": "halle", "list_url": "", "common": {}, "stores": {p: {"status": "nostore", "src": "", "memo": "公式サイトを特定できない（推測で埋めない）。" + MEMO} for p in sorted(cfg["stores"])}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/halle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("halle", len(out["stores"]), "nostore")
