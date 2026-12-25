#!/usr/bin/env python3
"""lotus moon studio 下北沢（/gyms/lotusmoon/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：lotusmoonstudio.stripper.jp/shimokitazawa（/contact/ 店舗情報、/menu/ メニュー、トップ お知らせ）
・加圧コースのみ書き写す（ヨガマンツーマン・シンギングボウル・出張は除外）。メニュー表に1回の時間・税込税別の表記なし（お試しコース①の画像は「¥65,000（税込）」）
・「初回（女性専用）」の金額は初回限定価格として扱う（通常価格は別に記載）
・入会金11,000円（体験当日入会で無料：トップのお知らせ「お得なキャンペーン」）。体験単体の料金・支払い方法・レンタルの記載なし
・営業時間：平日11:00〜22:00（当サイトは21:00まで）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://lotusmoonstudio.stripper.jp/shimokitazawa/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
ct = rd("lotusmoonstudio_stripper_jp_shimokitazawa_contact_.html"); mn = rd("lotusmoonstudio_stripper_jp_shimokitazawa_menu_.html"); tp = rd("lotusmoonstudio_stripper_jp_shimokitazawa_.html")
has(ct, "店名 | lotus moon studio 下北沢", "東京都世田谷区代田6-4-19レーヴ下北沢101", "京王井の頭線→下北沢駅西口より徒歩3分 | 小田急線→下北沢駅東口より徒歩４分",
    "平日 11:00 ～ 22:00 | 土日祝日 9:00〜17:00")
has(mn, "初回（女性専用） | 美ボディダイエット | 加圧コース（食事指導付き） | 16回 | ￥136,000 | 24回 | ￥192,000 | 通常 | 16回 | ￥144,000 | 24回 | ￥204,000",
    "初回（女性専用） | ゆるりと加圧コース | 10回 | ￥65,000 | 通常 | 10回 | ￥75,000 | 15回 | ￥108,000 | 20回 | ￥140,000")
has(tp, "体験当日入会で入会金11,000円が無料！")
D = "美ボディダイエット加圧コース（食事指導付き）"; Y = "ゆるりと加圧コース"
P = [(f"{D} 通常 16回 144,000円", 16, 144000), (f"{D} 通常 24回 204,000円", 24, 204000),
     (f"{D} 初回（女性専用）16回 136,000円 ※初回限定価格（通常16回144,000円）", 16, 136000), (f"{D} 初回（女性専用）24回 192,000円 ※初回限定価格（通常24回204,000円）", 24, 192000),
     (f"{Y} 通常 10回 75,000円", 10, 75000), (f"{Y} 通常 15回 108,000円", 15, 108000), (f"{Y} 通常 20回 140,000円", 20, 140000),
     (f"{Y} 初回（女性専用）10回 65,000円 ※初回限定価格（通常10回75,000円）", 10, 65000)]
o = {"src": B + "contact/", "price_src": B + "menu/",
     "name": "lotus moon studio 下北沢", "address": "東京都世田谷区代田6-4-19レーヴ下北沢101",
     "access": "京王井の頭線→下北沢駅西口より徒歩3分／小田急線→下北沢駅東口より徒歩4分",
     "hours": "平日 11:00 ～ 22:00／土日祝日 9:00〜17:00", "closed": None,
     "plans": [{"label": l, "count": c, "minutes": None, "price": p, "memo": "メニュー表に1回の時間・税込税別の表記なし"} for l, c, p in P],
     "fee": {"text": "入会金11,000円（体験当日入会で無料）", "prices": [11000, 0], "memo": "トップのお知らせ「お得なキャンペーンのご案内」の記載"},
     "trial": None, "trial_src": B + "menu/",
     "payment": None, "payment_src": B + "menu/", "rental": None, "rental_src": B + "menu/",
     "campaign": {"text": "体験当日入会で入会金11,000円が無料", "src": B, "until": None}}
out = {"brand": "lotusmoon", "list_url": B, "common": {}, "stores": {"/gyms/lotusmoon/shimokita": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lotusmoon.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("lotusmoon ok")
