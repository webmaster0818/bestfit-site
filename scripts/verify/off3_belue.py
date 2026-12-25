#!/usr/bin/env python3
"""BELUE（/gyms/belue/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：belue.co.jp（1ページのみ。アクセス・営業時間・定休日・よくあるご質問）。
・料金・入会金の金額の記載なし。支払い：クレジットカード・振込・現金（分割手数料なし）。ウェア・水などアメニティすべて無料
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://belue.co.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
tp = rd("belue_co_jp_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
need(tp, "店舗は池袋1店舗のみ", "池袋駅東口から徒歩2分以内の好立地！", "ウェア・水など、アメニティすべて無料!", "クレジットカード・振込・現金でお支払い可能です。 | 分割にした際も分割手数料はいただいておりませんので", "無料体験にご来店いただいた際にも")
m = re.search(r"ACCESS \| アクセス \| 〒[\d\-]+ (.+?) \| (.+?) \| TEL \| [\d\-]+ \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| (（.+?）) \|", tp)
o = {"src": B, "name": None, "name_memo": "公式は「店舗は池袋1店舗のみ」で店名の表記なし",
     "address": m.group(1) + m.group(2), "access": "池袋駅東口から徒歩2分以内", "hours": m.group(3), "closed": m.group(4) + m.group(5)}
out = {"brand": "belue", "list_url": B, "common": {"price_src": B, "plans": [], "plans_unlisted": "公式に料金プランの金額の記載なし",
    "fee": None, "trial": {"text": "無料体験（よくあるご質問の文中「無料体験にご来店いただいた際にも」）", "prices": [0], "src": B}, "trial_src": B,
    "payment": {"text": "クレジットカード・振込・現金でお支払い可能です。分割にした際も分割手数料はいただいておりません", "kinds": ["クレジットカード", "銀行振込", "現金", "分割・ローン"], "src": B},
    "rental": {"text": "手ぶらでOK：ウェア・水など、アメニティすべて無料", "items": {"ウェア": "無料"}, "src": B}},
    "stores": {"/gyms/belue/ikebukuro": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/belue.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
