#!/usr/bin/env python3
"""FIT STUDIO PULSE（/gyms/pulse/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.fit-studio-pulse.com（Shift_JIS）。トップ・フッターに住所、/price.html コース・料金、/access.html、/flow.html
・入会金11,000円。短期ボディメイク集中コース143,100円（60分×16回）、5回チケット42,000円、11回チケット88,000円、有酸素コース24,000円（30分×5回）、ビジター30分5,000円／60分9,500円
・体験トレーニング60分4,400円。トップに「体験・カウンセリング当日の御入会で入会金無料or各種コースに1セッションプラス」「SNS投稿で体験トレーニングが無料」
・営業時間・最寄駅・支払い・レンタルの記載なし
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.fit-studio-pulse.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="cp932", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
top = rd("www_fit-studio-pulse_com_.html"); pr = rd("www_fit-studio-pulse_com_price_html.html")
need(top, "神奈川県横浜市港北区菊名4-2-8　菊名ビル２階", "体験・カウンセリング当日の御入会で入会金無料or各種コースに1セッションプラスでサービスさせていただきます。", "SNS投稿で体験トレーニングが無料に")
need(pr, "入会金 | 11,000円", "短期ボディメイク集中コース | 143,100円", "１回60分×16回分", "５回チケットコース | 42,000円", "１回60分×５回分", "11回チケットコース | 88,000円", "１回60分×11回分",
     "有酸素コース | 24,000円", "１回30分×５回分", "30分：5,000円", "60分：9,500円", "体験トレーニング | 60分：4,400円")
P = B + "price.html"
out = {"brand": "pulse", "list_url": B, "common": {"price_src": P,
    "plans": [{"label": "短期ボディメイク集中コース 143,100円（税込）（1回60分×16回）", "count": 16, "minutes": 60, "price": 143100},
              {"label": "５回チケットコース 42,000円（税込）（1回60分×5回）", "count": 5, "minutes": 60, "price": 42000},
              {"label": "11回チケットコース 88,000円（税込）（1回60分×11回）", "count": 11, "minutes": 60, "price": 88000},
              {"label": "有酸素コース 24,000円（税込）（1回30分×5回・有酸素トレーニングのみ）", "count": 5, "minutes": 30, "price": 24000},
              {"label": "ビジタートレーニング（入会金なし）30分 5,000円（税込）", "count": 1, "minutes": 30, "price": 5000},
              {"label": "ビジタートレーニング（入会金なし）60分 9,500円（税込）", "count": 1, "minutes": 60, "price": 9500}],
    "fee": {"text": "入会金11,000円（税込）。体験・カウンセリング当日の入会で入会金無料or各種コースに1セッションプラス", "prices": [11000, 0]},
    "trial": {"text": "体験トレーニング60分 4,400円（税込）。SNS投稿で体験トレーニングが無料", "prices": [4400, 0], "src": P}, "trial_src": P,
    "payment": None, "payment_src": P, "rental": None, "rental_src": P},
    "stores": {"/gyms/pulse/yokohama": {"src": B, "name": "FIT STUDIO PULSE", "address": "神奈川県横浜市港北区菊名4-2-8 菊名ビル２階",
        "access": None, "hours": None, "closed": None, "access_memo": "公式に最寄駅・徒歩分数の記載なし（/access.html は住所・電話・LINE・Instagramのみ）",
        "hours_memo": "公式に営業時間の記載なし", "address_memo": "/access.html は「菊名4-2-8　2F」（ビル名なし）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/pulse.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
