#!/usr/bin/env python3
"""シアルズ（/gyms/shials/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.shials.net（1ページ。ページタイトルは「シアルズ｜パーソナルジム LP プレビュー」だが公式ドメインのトップとして公開中）
・都度払い9,900円／回、月4回プラン35,200円／月、月8回プラン66,400円／月。入会金22,000円（無料カウンセリング・体験当日の入会で0円）
・セッション時間はプランごとの記載なし（「週1回50分から」の呼びかけのみ）→ minutes None
・シューズ無料レンタル。営業時間 7:00〜23:00。大阪メトロ心斎橋駅から徒歩5分、長堀橋駅から徒歩3分。支払い・体験料金の記載なし（無料カウンセリング「費用は一切かかりません」）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "https://www.shials.net/"
s = " | ".join(text(open(os.path.join(SRC, "pages", "www_shials_net_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(*xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
need("都度払い | 9,900円 | ／回", "月4回プラン | 35,200円 | ／月", "月8回プラン | 66,400円 | ／月", "入会金 | 22,000円 | 無料カウンセリング・体験当日のご入会で入会金0円。", "シューズも無料レンタルできる",
     "大阪府大阪市中央区東心斎橋1-9-6　藤和シティコープ105", "大阪メトロ心斎橋駅から徒歩5分、長堀橋駅から徒歩3分", "営業時間 7:00〜23:00", "週1回50分から", "所要30分・費用は一切かかりません")
out = {"brand": "shials", "list_url": T, "common": {"price_src": T,
    "plans": [{"label": "都度払い 9,900円／回", "count": 1, "minutes": None, "price": 9900},
              {"label": "月4回プラン 35,200円／月（1回あたり8,800円）", "count": 4, "minutes": None, "price": 35200},
              {"label": "月8回プラン 66,400円／月（1回あたり8,300円）", "count": 8, "minutes": None, "price": 66400}],
    "plans_memo": "税込／税別の表記なし。セッション時間はプランごとの記載なし（「週1回50分から始めてみませんか？」のみ）",
    "fee": {"text": "入会金22,000円。無料カウンセリング・体験当日のご入会で入会金0円", "prices": [22000, 0]},
    "trial": None, "trial_src": T, "trial_memo": "体験トレーニングの料金の記載なし（無料カウンセリングは所要30分・費用は一切かからない）",
    "payment": None, "payment_src": T,
    "rental": {"text": "シューズも無料レンタル（私服のままで大丈夫）", "items": {"シューズ": "無料"}}, "rental_src": T},
    "stores": {"/gyms/shials/shinsaibashi": {"src": T, "name": "シアルズ／パーソナルジム", "address": "大阪府大阪市中央区東心斎橋1-9-6 藤和シティコープ105",
        "access": "大阪メトロ心斎橋駅から徒歩5分／長堀橋駅から徒歩3分", "hours": "7:00〜23:00", "closed": None, "hours_memo": "公式に定休日の記載なし",
        "name_memo": "公式のページタイトルは「シアルズ｜パーソナルジム LP プレビュー」（プレビュー版の可能性）"}}}
# tomomi-2 1585966832647413781：公式ページの題名が「LP プレビュー」で仮のページの可能性
for _o in out["stores"].values(): _o["hold"] = "公式ページの題名が「LP プレビュー」で、仮のページかもしれない"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/shials.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
