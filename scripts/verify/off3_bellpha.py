#!/usr/bin/env python3
"""BELLPHA（/gyms/bellpha/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：bellpha.com。/about/（スタジオ概要・住所）、/price/（会員登録費・お試しトレーニング）。
・コース料金の記載なし（「お客様ごとの完全オリジナルプログラム…値段は変わります」）。会員登録費30,000円、お試しトレーニング10,000円（料金は全て税込）
・営業時間・定休日・支払い方法・レンタルの記載なし。ページ題名は「出張・オンライントレーニングジム」、お知らせの最新は2021/10/26
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://bellpha.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ab = rd("bellpha_com_about_.html"); pr = rd("bellpha_com_price_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
need(pr, "カウンセリングの結果、内容、値段は変わりますのでコース決定の際ご相談ください。", "会員登録費（年会費、更新費はかかりません） | 30,000円", "お試しトレーニング（カウンセリング有り） | 10,000円", "※料金は全て税込になります")
need(ab, "牛込柳町駅の東南口を出て")
m = re.search(r"所在地 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| TEL", ab)
o = {"src": B + "about/", "name": None, "name_memo": "公式は1スタジオのみで店名（薬王寺町店）の表記なし。屋号は「BELLPHA（ベルファ）」",
     "address": m.group(1) + " " + m.group(2), "access": "", "access_memo": "公式は「牛込柳町駅の東南口を出て…歩くこと３〜５分」「市ヶ谷駅や曙橋駅、バスの薬王寺町駅からのアクセスもよく」の文章のみ（駅ごとの徒歩分数の記載なし）",
     "hours": "", "closed": None, "hours_memo": "営業時間・定休日の記載なし",
     "address_memo": "ページ題名は「出張・オンライントレーニングジムBELLPHA」、カウンセリングは「お客様ご指定の場所」。スタジオ住所は掲載されているが、お知らせの最新は2021/10/26"}
out = {"brand": "bellpha", "list_url": B + "about/", "common": {"price_src": B + "price/", "plans": [],
    "plans_unlisted": "公式の料金表にコース料金の記載なし（お客様ごとの完全オリジナルプログラム。内容・値段はカウンセリングの結果で変わる）",
    "fee": {"text": "会員登録費（年会費、更新費はかかりません）30,000円（税込）", "prices": [30000]},
    "trial": {"text": "お試しトレーニング（カウンセリング有り・１回限り）10,000円（税込）。カウンセリングは初回無料", "prices": [10000], "src": B + "price/"}, "trial_src": B + "price/",
    "payment": None, "payment_src": B + "price/", "rental": None},
    "stores": {"/gyms/bellpha/shinjuku": o}}
for _p, _o in out["stores"].items():
    _o["hold"] = "営業しているか確かめられない：公式の題名が「出張・オンライントレーニングジム」で、お知らせの最新が2021年（tomomi-2 1585959540984258611）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bellpha.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
