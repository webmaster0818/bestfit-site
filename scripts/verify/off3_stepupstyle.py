#!/usr/bin/env python3
"""STEP up style（/gyms/stepupstyle/umeda）の公式の値を書き写す（区分③やり直し・batch5）。
公式：step-up-style.jp（/lp/ に料金・アクセス・営業時間、トップに料金表）。支払い方法・レンタルの記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://step-up-style.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
lp = rd("step-up-style_jp_lp_.html"); top = rd("step-up-style_jp_.html")
o = {"src": B + "lp/", "name": "STEP up style"}
a = re.search(r"〒531-0072 \| (大阪府大阪市北区豊崎5丁目1-16) \| (ミヤプラザ中津 7階 701号室)", lp)
o["address"] = a.group(1) + " " + a.group(2)
o["address_memo"] = "LPの末尾・トップのアクセス欄は「ミヤプラザ中津701」"
o["access"] = "大阪メトロ御堂筋線「中津駅」1番出口から徒歩3分／阪急「大阪梅田駅」から徒歩約10分"
need(lp, "大阪メトロ御堂筋線「中津駅」 | 1番出口から徒歩3分", "阪急「大阪梅田駅」から | 徒歩約10分")
h = re.search(r"営業時間 \| (平日 [^|]+) \| (土日祝 [^|]+) \| (不定休)", lp)
o["hours"] = h.group(1) + " " + h.group(2); o["closed"] = h.group(3)
need(lp, "料金はすべて税込です。入会金はかかりません。", "初回体験 30分 | 初めての方限定 | 2,980 | 円（税込）")
need(top, "都度利用 | 60分　13,000円 | 90分　18,000円 | 月額制：月2プラン | 60分　24,000円 | 90分　32,000円 | 月額制：月4プラン | 60分　44,000円 | 90分　55,000円 | 月額制：月6プラン | 60分　55,000円")
PL = []
for lab, c, m60, m90 in (("月額制 月2回", 2, 24000, 32000), ("月額制 月4回", 4, 44000, 55000), ("月額制 月6回", 6, 55000, None), ("都度利用", 1, 13000, 18000)):
    PL.append({"label": f"{lab} 60分 {m60:,}円（税込）", "count": c, "minutes": 60, "price": m60})
    if m90: PL.append({"label": f"{lab} 90分（トレーニング＋コンディショニング）{m90:,}円（税込）", "count": c, "minutes": 90, "price": m90})
out = {"brand": "stepupstyle", "list_url": B, "common": {"price_src": B + "lp/", "plans": PL,
    "fee": {"text": "入会金0円（料金はすべて税込。入会金はかかりません）", "prices": [0]},
    "trial": {"text": "初回体験30分 2,980円（税込・初めての方限定。カウンセリングは無料）", "prices": [2980], "src": B + "lp/"}, "trial_src": B + "lp/",
    "payment": None, "payment_src": B + "lp/", "rental": None, "rental_src": B + "lp/"},
    "stores": {"/gyms/stepupstyle/umeda": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/stepupstyle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
