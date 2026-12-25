#!/usr/bin/env python3
"""Rprecious 春日部店（/gyms/rpresious/*：当サイトのブランドslugが綴り違い）の公式の値を書き写す（区分③やり直し・batch5）。
公式：rprecious.com/kasukabe/（春日部店ページ）。/gyms/rprecious/*（7店）は照合済みで、春日部店はそちらに無い別の店舗 → 重複ではないので照合する
・クイックコース87,120円（50分/8回・1ヶ月・入会金22,000円）／ダイエット174,240円（50分/16回・2ヶ月）／ボディメイク251,240円（50分/24回・3ヶ月）
・カウンセリング＆体験トレーニング 料金5,000円（当日入会で無料）。同じページの予約フォーム見出しは「¥5,500」→ memo
・支払い：銀行振込、クレジットカード（VISA、masterのみ、分割も可能）、ローン分割。ウェア・タオルレンタル500円/回・3,000円/月
・〒344-0061 埼玉県春日部市粕壁1-7-6 Gran Cordon 501、春日部駅東口徒歩1分、営業時間 9:00〜23:00
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://rprecious.com/kasukabe/"
s = " | ".join(text(open(os.path.join(SRC, "pages", "rprecious_com_kasukabe_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(*xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
need("Rprecious 春日部店 | 〒344-0061 | 埼玉県春日部市粕壁1-7-6 | Gran Cordon 501 | 春日部駅東口徒歩1分 | 営業時間 : 9:00〜23:00",
     "クイックコース", "87,120 | 50分/8回(1ヶ月)", "174,240 | 50分/16回(2ヶ月)", "251,240 | 50分/24回(3ヶ月)", "※1.クイックコース【50分/8回（一ヶ月）】には入会金22,000円がかかります。",
     "お支払い方法は銀行振込、クレジットカード(VISA、masterのみ、分割も可能)またはローン分割となっております。", "ウェア・タオルレンタル | 500円/回　3,000円/月",
     "料金5,000円（当日入会で無料）", "無料カウンセリング&体験トレーニング(¥5,500/所要時間2時間程度)", "春日部店入会キャンペーン")
out = {"brand": "rpresious", "list_url": "https://rprecious.com/", "common": {"price_src": U,
    "plans": [{"label": "クイックコース 87,120円（50分/8回・1ヶ月。入会金22,000円が別途）", "count": 8, "minutes": 50, "price": 87120},
              {"label": "ダイエットコース 174,240円（50分/16回・2ヶ月・リバウンドサポート3ヶ月付き）", "count": 16, "minutes": 50, "price": 174240},
              {"label": "ボディメイクコース 251,240円（50分/24回・3ヶ月・リバウンドサポート3ヶ月付き）", "count": 24, "minutes": 50, "price": 251240}],
    "plans_memo": "税込／税別の表記なし（rprecious 照合と同じ金額）",
    "fee": {"text": "クイックコースは入会金22,000円。ダイエット・ボディメイクコースは入会金の記載なし（「春日部店入会キャンペーン 入会金」の見出しのみで金額は画面の文字に無い）", "prices": [22000]},
    "trial": {"text": "カウンセリング＆体験トレーニング（所要時間2時間）料金5,000円（当日入会で無料）", "prices": [5000, 0], "src": U,
              "memo": "同じページの予約フォーム見出しは「無料カウンセリング&体験トレーニング(¥5,500/所要時間2時間程度)」で金額が食い違う"},
    "payment": {"text": "銀行振込、クレジットカード（VISA、masterのみ、分割も可能）、ローン分割", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"]},
    "rental": {"text": "ウェア・タオルレンタル 500円/回・3,000円/月（シューズの記載なし）", "items": {"ウェア": "有料", "タオル": "有料"}}},
    "stores": {"/gyms/rpresious/kasukabe": {"src": U, "name": "Rprecious 春日部店", "address": "埼玉県春日部市粕壁1-7-6 Gran Cordon 501", "access": "春日部駅東口徒歩1分",
        "hours": "9:00〜23:00", "closed": None, "hours_memo": "公式に定休日の記載なし",
        "name_memo": "当サイトのブランドslug「rpresious」は綴り違い（公式 Rprecious）。/gyms/rprecious/* の7店に春日部店は無く、重複ではない"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rpresious.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
