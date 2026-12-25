#!/usr/bin/env python3
"""パーソナルランド 高田馬場（/gyms/personalland/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.personalland.site（/access/ 店舗情報、/planandplice/ プランと料金）
・月額プラン（税込）：月2回 30分9,900／60分17,600／90分24,000、月4回 19,800／33,440／43,200、月4回デイタイム（平日13〜18時）19,000／32,240／41,600、
  月8回 60分59,840／90分76,800、月8回デイタイム 57,840／74,400。4ヶ月目以降5%OFF の金額・追加トレーニングチケット・休会費は除外
・初回体験60分 通常8,800円→2,200円、当日入会で無料。入会金 通常11,000円→当日入会で無料（今だけの限定特典）
・支払い：カード決済（初月・2ヶ月目は申込時、3ヶ月目以降は毎月20日）。レンタルシューズ無料
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.personalland.site/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
ac = rd("www_personalland_site_access_.html"); pp = rd("www_personalland_site_planandplice_.html")
has(ac, "店舗 | パーソナルランド（PERSONALLAND）高田馬場 | 住所 | 〒161-0033 | 東京都新宿区下落合２丁目６−２１ | サンプロビル 2階",
    "・山手線「高田馬場駅」徒歩7分", "・西武新宿線「下落合駅」徒歩7分", "・山手線「目白駅」徒歩14分", "営業時間 | 平日10〜22時／土日祝10〜19時", "シューズは無料で | レンタルできます")
has(pp, "初回体験 | 8,800円 | → | 2,200円 | 入会金 | 11,000円 | → | 無料 | ※表示価格はすべて税込です | ※体験当日のご入会で、体験料・入会金が無料になります",
    "【月2回】ライトコース", "30分 | 高コスパ | 1回あたり | 4,950 | 円 | 9,900 | 円 | 60分 | 1回あたり | 8,800 | 円 | 17,600 | 円 | 90分 | 1回あたり | 12,000 | 円 | 24,000 | 円",
    "【月4回】スタンダードコース", "19,800 | 円", "33,440 | 円", "43,200 | 円", "【月4回】デイタイム料金はこちら", "19,000 | 円", "32,240 | 円", "41,600 | 円",
    "【月8回】プレミアムコース", "59,840 | 円", "76,800 | 円", "【月8回】デイタイム料金はこちら", "57,840 | 円", "74,400 | 円",
    "※デイタイムプランは、平日13時～18時限定でご利用いただけるお得なプランです。", "今だけの限定特典！ | 通常価格 | 11,000 | 円 | 当日入会で | 無料！", "レンタルシューズ | 無料",
    "カード決済：初月・2ヶ月目は申込時にまとめて決済、")
PL = []
for name, c, rows in (("【月2回】ライトコース", 2, ((30, 9900), (60, 17600), (90, 24000))), ("【月4回】スタンダードコース", 4, ((30, 19800), (60, 33440), (90, 43200))),
                      ("【月4回】デイタイム（平日13時～18時限定）", 4, ((30, 19000), (60, 32240), (90, 41600))), ("【月8回】プレミアムコース", 8, ((60, 59840), (90, 76800))),
                      ("【月8回】デイタイム（平日13時～18時限定）", 8, ((60, 57840), (90, 74400)))):
    for m, p in rows: PL.append({"label": f"月額プラン {name} {m}分 {p:,}円/月（税込）", "count": c, "minutes": m, "price": p})
o = {"src": B + "access/", "price_src": B + "planandplice/", "trial_src": B + "planandplice/",
     "name": "パーソナルランド（PERSONALLAND）高田馬場", "address": "東京都新宿区下落合２丁目６−２１ サンプロビル 2階",
     "access": "山手線「高田馬場駅」徒歩7分／西武新宿線「下落合駅」徒歩7分／山手線「目白駅」徒歩14分",
     "hours": "平日10〜22時／土日祝10〜19時", "closed": None,
     "plans": PL,
     "fee": {"text": "入会金 通常11,000円（税込）→体験当日のご入会で無料（今だけの限定特典）", "prices": [11000, 0]},
     "trial": {"text": "初回体験トレーニング60分（トレーニング60分＋カウンセリング30分）通常8,800円→2,200円、当日入会で無料", "prices": [8800, 2200, 0], "src": B + "planandplice/"},
     "payment": {"text": "カード決済（初月・2ヶ月目は申込時にまとめて決済、3ヶ月目以降は毎月20日に翌月分を決済）", "kinds": ["クレジットカード"], "src": B + "planandplice/"},
     "rental": {"text": "レンタルシューズ無料。ウェア・タオルの記載なし", "items": {"シューズ": "無料"}, "src": B + "planandplice/"},
     "campaign": {"text": "体験当日のご入会で体験料・入会金（通常11,000円）が無料（今だけの限定特典）", "src": B + "planandplice/", "until": None}}
out = {"brand": "personalland", "list_url": B + "access/", "common": {}, "stores": {"/gyms/personalland/takadanobaba": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/personalland.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("personalland ok")
