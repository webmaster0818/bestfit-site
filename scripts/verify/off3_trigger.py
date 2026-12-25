#!/usr/bin/env python3
"""TRIGGER（/gyms/trigger/sapporo）の公式の値を書き写す（区分③やり直し・batch5）。
公式：trigger0301.com（トップに料金・FAQ・各店のアクセス）。店舗LP（lp.trigger0301.com/sapporo）はJS描画で本文が取れない
・公式の部屋番号は「ストークマンション札幌 704号室」（当サイトは702号室）
・料金・入会金に税込/税別の表記なし。初回体験の料金は画面の文字に無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://trigger0301.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
t = rd("trigger0301_com_.html")
m = re.search(r"店舗名 \| (Relaxation Gym TRIGGER 札幌駅前店) \| .*? \| 住所 \| (.+?) \| アクセス \| (.+?) \| .*? \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", t)
o = {"src": B + "#accses", "name": m.group(1), "address": m.group(2), "access": m.group(3), "hours": m.group(4), "closed": m.group(5)}
o["address_memo"] = "公式の部屋番号は704号室（当サイトは702号室）。公式の店舗一覧は札幌駅前店・北24条店・麻生店（＋系列HODOKU）"
pr = t[t.find("料金 | Price"):t.find("お客様の声 | Customer's Voice")]
need(pr, "入会金 | ¥ | 15,000", "都度払い | ¥ | 10,000", "25分コース | 50分コースの半額となります")
PL = [{"label": "50分コース 都度払い 10,000円", "count": 1, "minutes": 50, "price": 10000}]
for c, p in re.findall(r"月(\d)回コース \| ¥ \| ([\d,]+) \| /月", pr):
    PL.append({"label": f"50分コース 月{c}回コース {p}円/月", "count": int(c), "minutes": 50, "price": int(p.replace(",", ""))})
p6 = re.search(r"6ヶ月集中コース \| ※月8回 \| ¥ \| ([\d,]+) \| /月", pr).group(1)
PL.append({"label": f"50分コース 6ヶ月集中コース（月8回）{p6}円/月", "count": 8, "minutes": 50, "price": int(p6.replace(",", ""))})
for q in PL: q["memo"] = "税込・税別の表記なし。25分コースは50分コースの半額"
need(t, "当店はスクエアという決済会社を利用しております。クレジットカードでの決済が可能です。※札幌駅のみ現金可能", "ウェア・タオルは無料でお貸しします。")
out = {"brand": "trigger", "list_url": B + "#accses", "common": {"price_src": B + "#price", "plans": PL,
    "fee": {"text": "入会金15,000円（税込／税別の表記なし）", "prices": [15000], "memo": "税込・税別の表記なし"},
    "trial": None, "trial_src": B + "#price", "trial_memo": "初回体験（約60分）の案内はあるが料金は画面の文字に無い（「期間限定クーポン」の表示のみ）",
    "payment": {"text": "クレジットカード（スクエア決済）。※札幌駅のみ現金可能", "kinds": ["クレジットカード", "現金"], "src": B + "#faq"}, "payment_src": B + "#faq",
    "rental": {"text": "ウェア・タオルは無料でお貸しします", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B}, "rental_src": B},
    "stores": {"/gyms/trigger/sapporo": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/trigger.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [(q["label"], q["price"]) for q in PL])
