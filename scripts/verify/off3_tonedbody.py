#!/usr/bin/env python3
"""Toned body 三重（/gyms/tonedbody/mie）の公式の値を書き写す（区分③やり直し・batch5）。
公式：tonedbody-mie.crayonsite.net（トップの基本情報、/p/2/ コース料金表、/p/3/ ジムについて）
・公式の住所は「桑名郡木曽岬町田代201」で当サイトの「西対海地270-2」と違う（公式は1店舗のみ・移転の告知なし）
・定休日の記載なし（営業日：月〜土）。最寄駅の記載なし（「駅など近くにはありません」）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://tonedbody-mie.crayonsite.net/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
top = rd("tonedbody-mie_crayonsite_net_.html"); p2 = rd("tonedbody-mie_crayonsite_net_p_2_.html"); p3 = rd("tonedbody-mie_crayonsite_net_p_3_.html")
o = {"src": B, "name": "Toned body 三重"}
o["address"] = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \|", top).group(1)
o["address_memo"] = "公式の住所は木曽岬町田代201の1か所のみ。当サイトの西対海地270-2 は公式に無い（移転の告知は見当たらない）"
o["hours"] = re.search(r"営業時間 \| (.+?) \|", top).group(1)
wd = re.search(r"営業日 \| (.+?) \| （(.+?)）", top)
o["closed"] = None; o["hours_memo"] = f"営業日：{wd.group(1)}（{wd.group(2)}）。定休日としての記載なし"
o["access"] = None; o["access_memo"] = "公式に最寄駅の記載なし（/p/3/「駅など近くにはありません」「車社会の立地」）。無料駐車場あり"
need(p3, "駅など近くにはありませんが")
PL = []
for lab, c, mn, p in re.findall(r"([ABC]プラン) \| 『[^』]+』 \| トレーニング回数　月(\d+)回 \| 1セッション(\d+)分 \| コース料金([\d,]+)円（税込）", p2):
    PL.append({"label": f"{lab} 月{c}回・1セッション{mn}分 {p}円（税込）", "count": int(c), "minutes": int(mn), "price": int(p.replace(",", ""))})
assert len(PL) == 3
need(p2, "食事指導 | 全てのコース料金に＋10,000円になります", "無料カウンセリング、体験トレーニング")
out = {"brand": "tonedbody", "list_url": B, "common": {"price_src": B + "p/2/", "plans": PL, "plans_memo": "食事指導は全コース＋10,000円（オプション）",
    "fee": None, "trial": None, "trial_src": B + "p/2/", "trial_memo": "「無料カウンセリング、体験トレーニング」の見出しのみで体験の料金の記載なし",
    "payment": None, "payment_src": B, "rental": None, "rental_src": B},
    "stores": {"/gyms/tonedbody/mie": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/tonedbody.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, PL)
