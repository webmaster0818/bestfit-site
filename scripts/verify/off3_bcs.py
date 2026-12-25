#!/usr/bin/env python3
"""BCS（ビークス）（/gyms/bcs/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：bcs-gym.com。トップ・各ページ下の店舗情報（住所・営業時間・定休日）、/system/（コース・料金）、/qa/（持ち物）。
・スタンダードコース 全24回198,000円／ライトコース 全12回128,000円（税込）、入会金25,000円（税込）
・ボディメイクプラン（食事指導なしの回数券）1回8,000円〜16回96,000円（税込・税別の表記なし）。オンラインダイエットプランは来店なしのため除外
・1回の時間・最寄駅の記載なし。決済は「上記ブランドの決済を受け付けております」でブランドは画像のみ
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://bcs-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
tp = rd("bcs-gym_com_.html"); sy = rd("bcs-gym_com_system_.html"); qa = rd("bcs-gym_com_qa_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
need(sy, "スタンダードコース | Standard Course", "入会金 | 25,000円 | (税込) | 全24回 | 198,000円 | (税込)", "ライトコース | Light Course", "入会金 | 25,000円 | (税込) | 全12回 | 128,000円 | (税込)", "上記ブランドの決済を受け付けております。")
PL = [{"label": "スタンダードコース 全24回 198,000円（税込）（週2回・3ヶ月目安）", "count": 24, "minutes": None, "price": 198000},
      {"label": "ライトコース 全12回 128,000円（税込）（週1回）", "count": 12, "minutes": None, "price": 128000}]
seg = sy[sy.find("ボディメイクプラン | 食事指導なしの回数券プランです。"):sy.find("オンラインダイエットプラン")]
for c, yen in re.findall(r"\| (\d+)回 \| (?:★人気★ \| )?([\d,]+)円", seg):
    PL.append({"label": f"ボディメイクプラン（食事指導なしの回数券） {c}回 {yen}円（税込か税別かの表記なし）", "count": int(c), "minutes": None, "price": int(yen.replace(",", "")), "memo": "税込・税別の表記なし"})
assert len(PL) == 7, PL
need(qa, "運動出来る服装、タオル、ドリンクをお持ちください。 | ※室内シューズは任意です。")
m = re.search(r"住　所　： \| 〒[\d\-]+ (福岡県.+?) \| (.+?) \[ \| 地図 \| \] \| 営業時間： \| (.+?) \| 定休日：(.+?) \| ", tp)
o = {"src": B, "name": None, "name_memo": "公式は1店舗のみで店名（博多店）の表記なし。屋号は「福岡博多のパーソナルトレーニングジム「BCS(ビークス)」」",
     "address": m.group(1) + " " + m.group(2), "access": "", "access_memo": "最寄駅・徒歩分数の記載なし",
     "hours": m.group(3), "closed": m.group(4)}
out = {"brand": "bcs", "list_url": B, "common": {"price_src": B + "system/", "plans": PL,
    "plans_memo": "1回あたりの時間の記載なし。オンラインダイエットプラン（来店なし・1ヶ月18,900円）は除外",
    "fee": {"text": "入会金25,000円(税込)（スタンダード・ライトコース）", "prices": [25000]},
    "trial": {"text": "無料体験&カウンセリング", "prices": [0], "src": B}, "trial_src": B,
    "payment": None, "payment_src": B + "system/", "payment_memo": "「上記ブランドの決済を受け付けております」とあるがブランドは画像のみ。「分割のお支払も出来ます」はオンラインダイエットプランの欄",
    "rental": {"text": "運動出来る服装、タオル、ドリンクをお持ちください（室内シューズは任意）。レンタルの記載なし", "items": {}, "src": B + "qa/"}},
    "stores": {"/gyms/bcs/hakata": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bcs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(PL); print(o)
