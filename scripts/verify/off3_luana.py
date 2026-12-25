#!/usr/bin/env python3
"""luana fitness（/gyms/luana/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：luana-fitness.com（/price 料金、/studio 所在地、トップ 体験・支払い・営業時間、/news/post-367/ 店舗移転のお知らせ）
・料金（税込・1回50分）：2ヶ月16回191,400／3ヶ月24回251,900／4ヶ月32回313,500／6ヶ月48回431,200。入会金33,000円（当日入会で無料）
・無料体験トレーニング（新規限定）。支払い：銀行振込・クレジット決済（トップ：分割2〜12回手数料無料／料金ページ：分割回数に応じて利息）
・公式の中で所在地が食い違う：2023.03.03「店舗移転のお知らせ」＝3月より移転・川越駅東口から徒歩4分／スタジオページ・トップ＝新富町1-9-3・川越駅から徒歩15分
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://luana-fitness.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
pr = rd("luana-fitness_com_price.html"); sd = rd("luana-fitness_com_studio.html"); tp = rd("luana-fitness_com_.html"); nw = rd("luana-fitness_com_news_post-367_.html")
has(pr, "表示価格は全て税込みとなっています | 入会金33,000円", "2ヶ月コース | ¥191,400 | 16回 | *1回のトレーニング時間 50分", "3ヶ月コース | ¥251,900 | 24回",
    "4ヶ月コース | ¥313,500 | 32回", "6ヶ月コース | ¥431,200 | 48回", "タオル無料貸出し", "分割回数に応じて別途利息が発生いたします。")
has(sd, "〒350-0043 川越市新富町1-9-3 | リジエールエフビル3F2号室", "本川越駅から徒歩5分、川越市駅から徒歩10分、川越駅から徒歩15分")
has(tp, "〒350-0043 川越市新富町1-9-3 リジエールエフビル3F2号室 | 本川越駅から徒歩5分,川越市駅から徒歩10分,川越駅から徒歩15分 | 営業時間:9:00~23:00",
    "コース料金のお支払いは銀行振込、クレジット決済がご利用いただけます。分割の場合は2回〜12回まで手数料無料で対応可能です。", "新規のお客様限定 | 無料体験トレーニング | 当日入会で入会金33,000円が無料")
has(nw, "luana fitnessは3月より店舗の場所が変わりました！", "川越駅東口からなんと徒歩4分")
P = [("2ヶ月コース 16回 191,400円", 16, 191400), ("3ヶ月コース 24回 251,900円", 24, 251900), ("4ヶ月コース 32回 313,500円", 32, 313500), ("6ヶ月コース 48回 431,200円", 48, 431200)]
o = {"src": B + "studio", "price_src": B + "price", "trial_src": B,
     "name_memo": "公式は「luana fitness」の1店のみで、店名（川越店）の表記なし",
     "address": "埼玉県川越市新富町1-9-3 リジエールエフビル3F2号室",
     "address_memo": "公式の中で食い違う：スタジオページ・トップは「川越市新富町1-9-3 リジエールエフビル3F2号室（川越駅から徒歩15分）」、2023.03.03「店舗移転のお知らせ」は「3月より店舗の場所が変わりました・川越駅東口から徒歩4分」（移転先の住所の記載なし）。どちらが現住所か公式で決められない",
     "hold": "公式の中で所在地が食い違う（スタジオページ＝新富町1-9-3・川越駅徒歩15分／2023.03.03 店舗移転のお知らせ＝川越駅東口徒歩4分）",
     "access": "本川越駅から徒歩5分／川越市駅から徒歩10分／川越駅から徒歩15分",
     "hours": "9:00~23:00", "closed": None,
     "plans": [{"label": l + "（税込・1回50分）", "count": c, "minutes": 50, "price": p} for l, c, p in P],
     "fee": {"text": "入会金33,000円（新規のお客様限定 無料体験トレーニングの当日入会で無料）", "prices": [33000, 0]},
     "trial": {"text": "無料体験トレーニング（新規のお客様限定・ヒアリング／姿勢分析・体組織測定／トレーニング体験）", "prices": [0], "src": B},
     "payment": {"text": "銀行振込・クレジット決済。分割は2回〜12回まで手数料無料（トップ）※料金ページは「分割回数に応じて別途利息が発生」", "kinds": ["銀行振込", "クレジットカード"], "src": B},
     "rental": {"text": "タオル無料貸出し（各コースのservice欄）。ウェア・シューズの記載なし", "items": {"タオル": "無料"}, "src": B + "price"}}
out = {"brand": "luana", "list_url": B + "studio", "common": {}, "stores": {"/gyms/luana/kawagoe": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/luana.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("luana ok")
