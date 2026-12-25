#!/usr/bin/env python3
"""PLAYGRAND（/gyms/playgrand/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：playgrand.jp（トップ・/price/・/access/ とも本文を JavaScript（renewal-top.js）で描画。curl で得た HTML の画面の文字は記事一覧のみ）
・店舗情報は HTML 内の構造化データ（JSON-LD：木月1-30-31 清田ビル2F）にしか無く、画面の文字ではないため採らない → nostore（crategym と同じ扱い）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "https://playgrand.jp/"
s = text(open(os.path.join(SRC, "pages", "playgrand_jp_.html"), encoding="utf-8", errors="ignore").read())
assert "PLAYGRAND JOURNAL" in s and "木月" not in s
out = {"brand": "playgrand", "list_url": T, "common": {}, "stores": {"/gyms/playgrand/motosumiyoshi": {"status": "nostore", "src": T,
    "memo": "公式サイト playgrand.jp はトップ・/price/・/access/ とも本文を JavaScript で描画し、curl で得た HTML の画面の文字（text()）は記事一覧（PLAYGRAND JOURNAL）だけ。住所・料金・営業時間を画面の文字で照合できない。HTML 内の構造化データ（JSON-LD）には「PLAYGRAND 元住吉」木月1-30-31 清田ビル2F（当サイトと同じ）・月水木金土日 10:00〜22:00 があるが、画面の文字ではないため転記していない。robots.txt は許可（2026-12-25）"}}}
# 2026-12-25 ブラウザで描画して読んだ（tomomi-2 1585959540984258611：robots.txt で許可・ブラウザが要るだけなら開く）。本文の写し：scratchpad b3_playgrand/pages/playgrand_jp_.txt
U = "https://playgrand.jp/"
out["stores"]["/gyms/playgrand/motosumiyoshi"] = {
    "name_memo": "公式は1店舗のサイトで店名はブランド名「PLAYGRAND」のみ（支店名の表記なし）", "address": "〒211-0025 神奈川県川崎市中原区木月1-30-31 清田ビル2F",
    "access": "東急東横線 元住吉駅 南口より徒歩約5分", "hours": "月・水〜日 10:00〜22:00", "closed": "火曜定休",
    "src": U, "price_src": U, "trial_src": U,
    "plans": [{"label": "60DAYS PROGRAM 全16回 198,000円（税別）＝税込217,800円", "count": 16, "minutes": None, "price": 217800, "memo": "公式は税別198,000円のみ表示。税込は198,000×1.1で計算"}],
    "plans_unlisted": "MONTHLY PLAN 26,000円〜/月（税別）・TICKET PLAN 1回8,000円〜（税別）は「〜」表示で回数・内訳の記載なし",
    "fee": None,
    "trial": {"text": "体験トレーニング 税込6,600円（税別6,000円）", "prices": [6600], "src": U},
    "payment": None,
    "memo": "curl では本文が取れない（JavaScript 描画）ため、ブラウザで描画して書き写した",
}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/playgrand.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["stores"])
