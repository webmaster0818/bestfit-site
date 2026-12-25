#!/usr/bin/env python3
"""Rashiku（/gyms/rashiku/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：rashikukosugi.com（1ページ。体験・料金・コース、店舗・アクセス、よくある質問）
・1回体験5,500円（カウンセリング込み75〜90分）／5回お試しプログラム33,000円／36回おまとめ296,820円（有効300日）／月額 月2回22,000円・月4回39,600円・月5回45,000円・月6回51,000円
・入会金11,000円（平日12:00〜18:00中心に通える方は本コース入会時の入会金0円）。通常セッション1回40分
・営業時間 8:00〜24:00、定休日 なし。〒211-0063 川崎市中原区小杉町3-260-9-101、武蔵小杉駅 徒歩3分
・よくある質問の回答（支払い方法・持ち物）は折りたたみ（hidden 属性）で、画面の文字（text()）に出ない → payment・rental は None（memo に事情）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "https://rashikukosugi.com/"
s = " | ".join(text(open(os.path.join(SRC, "pages", "rashikukosugi_com_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(*xs):
    for x in xs: assert x in s, x
need("1回体験", "5,500", "75〜90分", "5回お試しプログラム", "33,000", "有効期間：60日", "36回おまとめ", "296,820", "有効期間：コース開始から300日", "月2回 | 22,000", "月4回 | 39,600", "月5回 | 45,000", "月6回 | 51,000",
     "入会金 11,000円（税込）", "通常セッション 1回40分", "平日12:00〜18:00を中心に通える方は", "営業時間 | 8:00〜24:00 | 定休日 | なし", "神奈川県川崎市中原区小杉町3-260-9-101", "武蔵小杉駅 | 徒歩3分", "カード自動決済")
assert "月額コースはクレジットカード" not in s
out = {"brand": "rashiku", "list_url": T, "common": {"price_src": T,
    "plans": [{"label": "5回お試しプログラム 33,000円（税込）（有効期間60日・初回75〜90分カウンセリング込み、2回目以降1回40分）", "count": 5, "minutes": None, "price": 33000},
              {"label": "36回おまとめ 296,820円（税込）（1回あたり8,245円・有効期間300日・1回40分）", "count": 36, "minutes": 40, "price": 296820},
              {"label": "月額コース 月2回 22,000円（税込）/月（1回40分）", "count": 2, "minutes": 40, "price": 22000},
              {"label": "月額コース 月4回 39,600円（税込）/月（1回40分）", "count": 4, "minutes": 40, "price": 39600},
              {"label": "月額コース 月5回 45,000円（税込）/月（1回40分）", "count": 5, "minutes": 40, "price": 45000},
              {"label": "月額コース 月6回 51,000円（税込）/月（1回40分）", "count": 6, "minutes": 40, "price": 51000}],
    "fee": {"text": "入会金 11,000円（税込）。平日12:00〜18:00を中心に通える方は本コース入会時の入会金が無料（0円）", "prices": [11000, 0]},
    "trial": {"text": "1回体験 5,500円（税込）カウンセリング込み75〜90分", "prices": [5500], "src": T}, "trial_src": T,
    "payment": None, "payment_src": T,
    "payment_memo": "月額コースの条件に「カード自動決済」とあるのみ。よくある質問「支払い方法は何がありますか？」の回答は折りたたみ（hidden）で画面の文字に出ないため転記していない（HTML上の回答：体験・5回お試しは現金またはクレジットカード、月額コースはクレジットカード、おまとめは現金・クレジットカード・銀行振込）",
    "rental": None, "rental_src": T, "rental_memo": "レンタルの記載なし（よくある質問の持ち物の回答は折りたたみで画面の文字に出ない。HTML上は「ウェアもご自身でご用意」）"},
    "stores": {"/gyms/rashiku/musashikosugi": {"src": T, "name": "Rashiku", "address": "神奈川県川崎市中原区小杉町3-260-9-101", "access": "武蔵小杉駅 徒歩3分",
        "hours": "8:00〜24:00", "closed": "なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rashiku.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
