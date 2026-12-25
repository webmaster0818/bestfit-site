#!/usr/bin/env python3
"""MILES／MILES WOMANS（/gyms/miles/*・/gyms/mileswoman/*・同じ施設の1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.miles-life.jp（Studio.Design 製。curl では本文が空のため、chrome-headless-shell で描画した HTML を <SRC>/rendered/ に保存して読む）
・トップ「サービス内容・プラン料金」：入会金30,000円、60min トレーニングコース ￥12,100～／ピラティスコース ￥12,100～／トレーニング/ピラティスコース ￥13,200～（キッズは除外）。税込税別の表記なし
  回数ごとの金額は画面に出ていない（各コースの詳細はクリックで開く表示で、描画直後の画面の文字に無い）
・住所「東京都港区南青山7丁目10-9 2・3F」（MILES と MILES WOMANS を同じ住所で案内）。営業時間・最寄駅の記載なし（特商法の TEL 受付 10:00-20:00 のみ）
・支払い（特商法）：銀行振り込み・現金一括・クレジットカード決済。体験レッスンは WEB 予約（料金の記載なし）
使い方：python3 off3_miles.py <SRC> [miles|mileswoman]（引数なしは両方）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.miles-life.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "rendered", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
tp = rd("top.html"); lw = rd("law.html")
has(tp, "入会金30,000円 | 60min：トレーニングコース | トレーニング50分 + 着替え10分 | play_arrow | ￥12,100～", "60min：ピラティスコース | トレーニング50分 ＋ 着替え10分 | play_arrow | ￥12,100～",
    "60min：トレーニング/ピラティスコース | トレーニング50分 ＋ 着替え10分 | play_arrow | ￥13,200～", "パーソナルトレーニングジム | MILES | MILES WOMANS | 〒107-0062 | 東京都港区南青山7丁目10-9　2・3F")
has(lw, "銀行振り込み・現金一括・クレジットカード決済")
M = "税込・税別の表記なし。回数ごとの金額は画面の文字に無い"
C = {"price_src": B + "#service",
     "plans": [{"label": "60min：トレーニングコース（トレーニング50分＋着替え10分）￥12,100～", "count": None, "minutes": 60, "price": 12100, "memo": M},
               {"label": "60min：ピラティスコース（トレーニング50分＋着替え10分）￥12,100～", "count": None, "minutes": 60, "price": 12100, "memo": M},
               {"label": "60min：トレーニング/ピラティスコース（トレーニング50分＋着替え10分）￥13,200～", "count": None, "minutes": 60, "price": 13200, "memo": M}],
     "fee": {"text": "入会金30,000円", "prices": [30000], "memo": "税込・税別の表記なし"},
     "trial": None, "trial_src": B + "#contact",
     "payment": {"text": "銀行振り込み・現金一括・クレジットカード決済（特定商取引法に基づく表記）", "kinds": ["銀行振込", "現金", "クレジットカード"], "src": B + "law"},
     "rental": None, "rental_src": B + "#service"}
for b, p, nm in (("miles", "/gyms/miles/aoyama", "公式は「MILES」（MILES と MILES WOMANS を同じページ・同じ住所で案内）で、店名（南青山店）の表記なし"),
                 ("mileswoman", "/gyms/mileswoman/aoyama", "公式は MILES の中で「MILES WOMANS」を同じページ・同じ住所で案内。MILES WOMANS 単独の料金・営業時間の記載なし（料金は MILES と共通の表）")):
    if len(sys.argv) > 2 and b not in sys.argv[2:]: continue
    o = {"src": B + "#access", "name_memo": nm, "address": "東京都港区南青山7丁目10-9 2・3F", "address_memo": "公式は建物名なし・「2・3F」。1Fはカフェ（LAIDBACKSCOFFEE・バルビゾン54ビル1F）",
         "access": "", "access_memo": "公式に最寄駅・徒歩分数の記載なし（Google Map のみ）", "hours": "", "closed": None,
         "hours_memo": "公式に営業時間の記載なし（特商法の電話受付 10:00-20:00 のみ）"}
    out = {"brand": b, "list_url": B, "common": C, "stores": {p: o}}
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official3/{b}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(b, "ok")
