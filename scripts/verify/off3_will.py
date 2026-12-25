#!/usr/bin/env python3
"""Privategym WiLL（/gyms/will/befu）の公式の値を書き写す（区分③やり直し・batch5）。
公式：will-pg.com（/company/ 所在地、/menu-price/ 料金・入会金・体験、/faq/ 最寄駅、/facility-flow/ レンタル）
・営業時間・定休日の記載なし。支払い方法はFAQの折りたたみ（display:none）内のみ → 採らない
・ピラティスコースは除く
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://will-pg.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
co = rd("will-pg_com_company_.html"); mp = rd("will-pg_com_menu-price_.html"); fq = rd("will-pg_com_faq_.html"); ff = rd("will-pg_com_facility-flow_.html")
a = re.search(r"オフィス名 \| (.+?) \| 住所 \| (.+?) \| (.+?) \|", co)
o = {"src": B + "company/", "name": a.group(1), "address": a.group(2) + " " + a.group(3), "hours": None, "closed": None, "hours_memo": "公式に営業時間・定休日の記載なし"}
o["access"] = re.search(r"最寄駅は(地下鉄七隈線「別府駅」で、駅から徒歩\d+分)です。", fq).group(1)
o["address_memo"] = "FAQの表記は「福岡県福岡市城南区別府3丁目3-14 第2三勇ビル2F」"
need(fq, "住所は福岡県福岡市城南区別府3丁目3-14 第2三勇ビル2Fです。")
PL = []
dseg = mp[mp.find("01　ダイエットコース"):mp.find("02　月額コース")]
for mo, p, c in re.findall(r"(\d)ヶ月コース \| ¥([\d,]+) \| （税込） \| トレーニング \| (\d+)回", dseg):
    PL.append({"label": f"ダイエットコース {mo}ヶ月コース トレーニング{c}回（55分・食事サポート付き）{p}円（税込）", "count": int(c), "minutes": 55, "price": int(p.replace(",", ""))})
mseg = mp[mp.find("02　月額コース"):mp.find("03　チケットコース")]
for c, p in re.findall(r"月(\d)回 \| 月額 \| ¥([\d,]+) \| （税込）", mseg):
    PL.append({"label": f"月額コース 月{c}回（1回55分・食事サポートなし）{p}円（税込）", "count": int(c), "minutes": 55, "price": int(p.replace(",", ""))})
tseg = mp[mp.find("03　チケットコース"):mp.find("04　ピラティスコース")]
pi = tseg.find("ペアチケット")
for pre, seg in (("通常チケット", tseg[:pi]), ("ペアチケット（2名1組・1人あたり）", tseg[pi:])):
    for c, mn, p in re.findall(r"(\d)回×(\d+)分 \| ¥([\d,]+) \| （税込）", seg):
        PL.append({"label": f"チケットコース {pre} {c}回×{mn}分 {p}円（税込・有効期限1年）", "count": int(c), "minutes": int(mn), "price": int(p.replace(",", ""))})
need(mp, "体験トレーニング：5,500円（税込）／入会金：22,000円（税込）", "※ダイエットコース限定｜入会金無料", "入会金22,000円（税込） | → | 入会金11,000円（税込）")
need(ff, "ウェア・タオルの無料レンタルあり。手ぶらでお越しいただけます。")
out = {"brand": "will", "list_url": B, "common": {"price_src": B + "menu-price/", "plans": PL, "plans_memo": "ピラティスコース（5回チケット44,000円）は除外",
    "fee": {"text": "入会金22,000円（税込）。体験当日のご入会でダイエットコースは無料、月額・チケットコースは11,000円", "prices": [22000, 11000, 0]},
    "trial": {"text": "体験トレーニング5,500円（税込）（ピラティス体験は3,300円）", "prices": [5500], "src": B + "menu-price/"}, "trial_src": B + "menu-price/",
    "payment": None, "payment_src": B + "faq/", "payment_memo": "支払い方法の記載はFAQの折りたたみ（非表示要素）内のみ",
    "rental": {"text": "ウェア・タオルの無料レンタルあり", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "facility-flow/"}, "rental_src": B + "facility-flow/"},
    "stores": {"/gyms/will/befu": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/will.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [(q["label"], q["price"]) for q in PL])
