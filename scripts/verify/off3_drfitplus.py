#!/usr/bin/env python3
"""Dr.Fit Plus（/gyms/drfitplus/kakogawa）の公式の値を書き写す（区分③やり直し）。
公式：drfit-plus.com。/access/・トップ（所在地・営業時間・定休日）、/price/（料金・体験）、/question/（持ち物）。
・公式の中で住所・営業時間が食い違う：/access/ 本文とトップは「粟津819-1」・平日午前10:00〜14:00、フッターは「粟津819-5-1」・午前10:00〜15:00。
  当サイトは「粟津819-5」。自分では決めず address_memo / hours_memo に両方書き、hold（要確認）
・料金（税込）：ダイエットコース255,000円（回数・時間の記載なし）／月会費制 45分/月2回13,200円〜・30分/月2回8,400円〜／動作向上プログラム 30分/8回29,800円／回数券6枚15,300円〜
・初回体験 キャンペーン中につき0円（通常価格の記載なし）。ウェア・タオルは持参（レンタルなし）。支払い方法の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://drfit-plus.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("drfit-plus_com_access_.html"); pr = rd("drfit-plus_com_price_.html"); q = rd("drfit-plus_com_question_.html")
a1 = re.search(r"住所 \| 〒[\d-]+ \| (.+?) \|", ac).group(1)
a2 = re.search(r"Dr\.Fit Plus（ドクターフィットプラス） \| 〒[\d-]+ \| (.+?) \|", ac).group(1)
h1 = re.search(r"営業時間 \| (.+?) \| 定休日：(.+?) \|", ac)
h2 = re.search(r"079-440-8800 \| (月・火・水・木・金 / .+?) \| 定休日", ac[ac.find("ドクターフィットプラス"):]).group(1).replace(" | ", " ")
assert "初回体験 | ただいまキャンペーン中につき→0円" in pr and "トレーニングウェア・タオル類はご持参いただくようにお願い致します" in q
PL = [{"label": "ダイエットコース 255,000円（回数・時間の記載なし）", "count": None, "minutes": None, "price": 255000},
      {"label": "月会費制トレーニング 45分/月2回 13,200円〜", "count": 2, "minutes": 45, "price": 13200},
      {"label": "月会費制トレーニング 30分/月2回 8,400円〜", "count": 2, "minutes": 30, "price": 8400},
      {"label": "動作向上プログラム 30分/8回 29,800円", "count": 8, "minutes": 30, "price": 29800},
      {"label": "回数券 6枚 15,300円〜（有効期限あり・時間の記載なし）", "count": 6, "minutes": None, "price": 15300}]
for lab in ("¥255,000", "45分/月2回 ¥13,200〜", "30分/月2回 ¥8,400〜", "30分/8回 ¥29,800", "回数券 6枚/￥15,300～"): assert lab in pr, lab
o = {"src": B + "access/", "name_memo": "公式は1店舗のみで店名は「Dr.Fit Plus」（支店名なし）。店名の照合はしない",
     "address": a1, "access": "JR加古川駅より車で5分", "hours": h1.group(1).replace(" | ", " "), "closed": h1.group(2),
     "address_memo": f"公式の中で番地が食い違う：アクセスページ本文・トップ「{a1}」／フッター「{a2}」。当サイトは819-5",
     "hours_memo": f"公式の中で平日午前の時間が食い違う：アクセスページ本文・トップ「10:00〜14:00」／フッター「{h2}」",
     "address_fix": "要確認（公開しない）：公式の中で番地が食い違う（819-1／819-5-1）。地図・予約ページ等で2つ以上の根拠がそろった住所を採用する",
     "hold": "公式の中で住所（819-1／819-5-1）と平日午前の営業時間（〜14:00／〜15:00）が食い違う"}
out = {"brand": "drfitplus", "list_url": B, "common": {"price_src": B + "price/", "plans": PL, "fee": None,
    "trial": {"text": "初回体験（90分）ただいまキャンペーン中につき0円（通常価格の記載なし）", "prices": [0], "src": B + "price/"},
    "payment": None, "payment_src": B + "price/",
    "rental": {"text": "トレーニングウェア・タオル類はご持参（よくある質問）。室内用シューズは不要", "items": {"ウェア": "レンタル不可", "タオル": "レンタル不可"}, "src": B + "question/"},
    "campaign": {"text": "初回体験 キャンペーン中につき0円", "src": B + "price/", "until": None}},
    "stores": {"/gyms/drfitplus/kakogawa": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/drfitplus.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
