#!/usr/bin/env python3
"""Deat-workout（/gyms/deatworkout/umeda）の公式の値を書き写す（区分①やり直し）。
公式：deatworkout.com。店舗情報 /access/（SHOP INFO：店名・駅・所在地・営業時間・定休日）、メニュー /menu/（体験メニューのみ。コース料金の記載なし）、
よくある質問 /faq/（支払い方法）。
使い方：python3 scripts/verify/off1_deatworkout.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://deatworkout.com"; U = B + "/access/"; MENU = B + "/menu/"; FAQ = B + "/faq/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return [l for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]
L = lines(U); s = " | ".join(L); MS = " | ".join(lines(MENU)); FS = " | ".join(lines(FAQ))
k = L.index("SHOP INFO")
assert L[k + 2] == "ディートワークアウト パーソナルトレーニングジム 梅田店【女性専用】"
for x in ("3回トライアル体験 | 入会を決める前に、3回まで試せます。複数回パーソナルトレーニングを体験してみたい方へ。 | ¥36,000 | ¥9,980 | 税込",
          "パーソナルトレーニング体験 | 会員さまの9割が初心者のパーソナルジムです。お悩みをお聞かせください。 | ¥6,000 | ¥2,980 | 税込", "表示はすべて税込です。"):
    assert x in MS, x
assert "現金・クレジット払い(一括･分割)がお選びいただけます。(VISA、JCB、Master Card、American Express など)" in FS
a = L.index("所在地", k)
o = {"src": U, "price_src": MENU, "trial_src": MENU, "name": "梅田店",
     "name_memo": "SHOP INFO の店名は「ディートワークアウト パーソナルトレーニングジム 梅田店【女性専用】」",
     "address": L[a + 2] if L[a + 1].startswith("〒") else L[a + 1], "access": "／".join(L[k + 3:k + 5]),
     "hours": L[L.index("営業時間", a) + 1], "closed": L[L.index("定休日", a) + 1],
     "access_memo": "SHOP INFO の見出しは「" + L[k + 1] + "」",
     "plans": [], "plans_unlisted": "公式のメニュー /menu/ はカウンセリングと体験メニューのみ。短期プラン・長期プランの説明はあるがコース料金の記載なし",
     "fee": None,
     "trial": {"text": "パーソナルトレーニング体験 1回60分 ¥6,000→¥2,980（税込）／期間限定 3回トライアル体験 1回60分 ¥36,000→¥9,980（税込）／ご新規 30分カウンセリング 無料", "prices": [6000, 2980], "src": MENU},
     "payment": {"text": "現金・クレジット払い(一括･分割)がお選びいただけます。(VISA、JCB、Master Card、American Express など)（よくある質問）", "kinds": ["現金", "クレジットカード", "分割・ローン"], "src": FAQ},
     "rental": {"text": "ウェアは無料レンタル。トレーニングウエアやタオル、シャワールーム、パウダールームなどは無料でご用意（店舗情報）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": U}}
out = {"brand": "deatworkout", "checked": "2026-12-25", "list_url": B + "/", "common": {}, "stores": {"/gyms/deatworkout/umeda": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/deatworkout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o["address"], "|", o["access"], "|", o["hours"], o["closed"])
