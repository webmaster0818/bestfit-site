#!/usr/bin/env python3
"""パーソナルジム Myno（/gyms/myno/*・神楽坂の1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：myno-gym.com（1ページ。店舗案内・コース料金・見学＆無料体験）
・所在地は「東京都新宿区神楽坂６丁目36−１ 神楽坂ビル 4F」（当サイトは神楽坂3-36-1。公式に3丁目の表記なし・他店舗は布田の2号店 Cloth のみ）
・コース：週1回 19,580円/月・通い放題 36,080円/月（1回60分）、入会金22,000円（いずれも税込）。上部の「週1コース17,800円～通い放題32,800円」は税抜の表記と食い違う
・無料体験トレーニング10～20分。支払い：クレカ・QR決済・SQUARE・仮想通貨。営業時間 平日10:00～23:00・土日10:00～18:00・定休日 木曜日
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://myno-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
s = rd("myno-gym_com_.html")
has(s, "店舗名　：パーソナルジム Myno | 郵便番号：162 - 0825 | 所在地　：東京都新宿区神楽坂６丁目36−１ 神楽坂ビル 4F | 最寄り　：神楽坂駅b1出口を出てすぐ右の白いビルです。",
    "営業時間：平日10：00～23：00 | 土日10：00～18：00 | 定休日　：木曜日", "神楽坂駅1b出口より徒歩30秒",
    "回数 | 週1回 | 通い放題 | 入会金 | 20,000円 | （税込22,000円） | 20,000円 | （税込22,000円） | 月価格 | 19,580円/月 | 36,080円/月 | レッスン | 1回60分 | 1回60分",
    "週１コース17,800円～通い放題32,800円", "無料体験トレーニング10～20分程度", "・クレカ、QR決済対応！・SQUARE導入・仮想通貨")
assert "神楽坂3" not in s and "神楽坂３" not in s
o = {"src": B + "#access", "price_src": B + "#plan", "trial_src": B,
     "name_memo": "公式は「パーソナルジム Myno」で店名（神楽坂店）の表記なし（2号店は調布・布田の Cloth）",
     "address": "東京都新宿区神楽坂６丁目36−１ 神楽坂ビル 4F",
     "address_memo": "公式（店舗案内・フッターの2か所）は「神楽坂６丁目36−１ 神楽坂ビル 4F」。当サイトの「神楽坂3-36-1」は公式に無い（2号店 Cloth は調布市布田で別）",
     "access": "神楽坂駅1b出口より徒歩30秒", "access_memo": "店舗案内は「神楽坂駅b1出口を出てすぐ右の白いビル」。ほかの駅の記載なし",
     "hours": "平日10：00～23：00／土日10：00～18：00", "closed": "木曜日",
     "plans": [{"label": "週1回 19,580円/月（1回60分・税込）", "count": None, "minutes": 60, "price": 19580, "memo": "上部の「週１コース17,800円～」は税込表記の料金表と食い違う"},
               {"label": "通い放題 36,080円/月（1回60分・税込）", "count": None, "minutes": 60, "price": 36080, "memo": "上部の「通い放題32,800円」は税込表記の料金表と食い違う"}],
     "fee": {"text": "入会金20,000円（税込22,000円）", "prices": [22000]},
     "trial": {"text": "見学＆無料体験（ジムの説明10～15分程度・無料体験トレーニング10～20分程度）", "prices": [0], "src": B},
     "payment": {"text": "クレカ、QR決済対応・SQUARE導入・仮想通貨（暗号資産・ビットコイン等）決済に対応", "kinds": ["クレジットカード", "QRコード決済", "仮想通貨"], "src": B + "#access"},
     "rental": None, "rental_src": B}
out = {"brand": "myno", "list_url": B, "common": {}, "stores": {"/gyms/myno/kagurazaka": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/myno.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("myno ok")
