#!/usr/bin/env python3
"""re:)Raise（/gyms/reraise/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：reraisepersonal.com（1ページ。料金プラン・入会特典・店舗情報）
・クイックコース（1回30分）月4回19,000円・月8回35,000円・月12回55,000円／スタンダードコース（1回60分）月4回35,000円・月8回65,000円・月12回95,000円
・ペア・出張コース（1回60分）月4回40,000円・月8回80,000円・月12回120,000円／メンテナンスコース 30分・60分 × 月1〜3回
・通常入会金20,000円（体験当日の入会で0円）。初回体験トレーニング2,500円。営業時間・支払い・レンタルの記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "http://reraisepersonal.com/"
s = re.sub(r"(\s*\|\s*)+", " | ", " | ".join(text(open(os.path.join(SRC, "pages", "reraisepersonal_com_.html"), encoding="utf-8", errors="ignore").read()).split("\n")))
def need(*xs):
    for x in xs: assert x in s, x
need("クイックコース | 1回30分", "スタンダードコース | 1回60分", "月4回 | 19,000円 | 月8回 | 35,000円 | 月12回 | 55,000円", "月4回 | 35,000円 | 月8回 | 65,000円 | 月12回 | 95,000円",
     "ペア・出張コース（1回60分） | 月4回 | 40,000円 | 月8回 | 80,000円 | 月12回 | 120,000円", "月1回 | 5,000円 | 10,000円 | 月2回 | 10,000円 | 20,000円 | 月3回 | 15,000円 | 30,000円",
     "通常入会金 20,000円（税込）", "体験当日のご入会で | 入会金 0円", "初回体験トレーニング | 2,500円", "表示価格はすべて税込です。",
     "〒064-0915 | 北海道札幌市中央区南15条西7丁目2-11 | ラフィナート山鼻102", "静修学園前停留場から徒歩2分", "幌平橋駅から徒歩7分", "美骨格パーソナルジム re:)Raise【リレイズ】札幌店")
PL = []
for lab, mins, vals in (("クイックコース", 30, [(4, 19000), (8, 35000), (12, 55000)]), ("スタンダードコース", 60, [(4, 35000), (8, 65000), (12, 95000)]), ("ペア・出張コース", 60, [(4, 40000), (8, 80000), (12, 120000)])):
    for c, p in vals: PL.append({"label": f"{lab} 月{c}回 {p:,}円（税込）（1回{mins}分・利用期限1ヶ月）", "count": c, "minutes": mins, "price": p})
for c, p30, p60 in ((1, 5000, 10000), (2, 10000, 20000), (3, 15000, 30000)):
    PL.append({"label": f"メンテナンスコース 月{c}回 30分 {p30:,}円（税込）（食事サポートなし）", "count": c, "minutes": 30, "price": p30})
    PL.append({"label": f"メンテナンスコース 月{c}回 60分 {p60:,}円（税込）（食事サポートなし）", "count": c, "minutes": 60, "price": p60})
out = {"brand": "reraise", "list_url": T, "common": {"price_src": T, "plans": PL,
    "fee": {"text": "通常入会金 20,000円（税込）。体験当日のご入会で入会金0円", "prices": [20000, 0]},
    "trial": {"text": "初回体験トレーニング 2,500円（税込）", "prices": [2500], "src": T}, "trial_src": T,
    "payment": None, "payment_src": T, "rental": None, "rental_src": T},
    "stores": {"/gyms/reraise/sapporo": {"src": T, "name": "美骨格パーソナルジム re:)Raise【リレイズ】札幌店", "address": "北海道札幌市中央区南15条西7丁目2-11 ラフィナート山鼻102",
        "access": "市電：静修学園前停留場から徒歩2分／地下鉄南北線：幌平橋駅から徒歩7分", "hours": None, "closed": None, "hours_memo": "公式に営業時間・定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/reraise.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
