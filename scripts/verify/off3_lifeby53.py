#!/usr/bin/env python3
"""Lifeby53（/gyms/lifeby53/*）の公式の値を書き写す（区分③やり直し）。
公式：lifeby53.com。/access/（店舗一覧：住所）、/price/（料金表は画像のみ）、/trial/（初回体験2000円・当日入会で無料）、トップ（店舗アクセス）
・営業時間・定休日・支払い方法の記載なし（/trial/ の時間は初回体験の受付時間）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://lifeby53.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("lifeby53_com_access_.html"); tr = rd("lifeby53_com_trial_.html"); pr = rd("lifeby53_com_price_.html"); top = rd("lifeby53_com_.html")
assert "初回体験は2000円ですが、体験日当日にご入会頂いた方は無料とさせて頂いております。" in tr and not re.search(r"\d[\d,]*円", pr.replace("（2000円）", ""))
assert "月額11440円～" in top
TT = re.search(r"(【町田森野店】.+?) \| 相談 or 体験", tr).group(1).replace(" | ", "")
out = {"brand": "lifeby53", "list_url": B + "access/", "common": {"price_src": B + "price/", "plans": [],
    "plans_unlisted": "公式の料金表（/price/）は画像のみで画面の文字に金額の記載なし。トップの比較表に「月額11440円～」とだけある（回数・時間の記載なし）",
    "fee": None, "trial": {"text": "初回体験 2000円（体験日当日に入会した方は無料）", "prices": [2000, 0], "src": B + "trial/"}, "trial_src": B + "trial/",
    "payment": None, "rental": None, "rental_memo": "公式にウェア・シューズ・タオルのレンタルの記載なし（料金表ページに「シューズ等のお荷物お預かり」「ウォーターサーバー利用」が料金内とあるのみ）",
    "hours_memo": "公式に営業時間の記載なし。/trial/ の「" + TT + "」は初回体験の申込み時間帯（「※現在、原町田店は日曜日のみ初回体験を受け付けております」）"},
    "stores": {}}
for p, nm in (("/gyms/lifeby53/machida", "原町田店"), ("/gyms/lifeby53/nozuta", "町田森野店")):
    m = re.search(nm + r" \| 〒[\d\-]+ \| (.+?) \| ※(.+?) \|", ac)
    o = {"src": B + "access/", "name": nm, "address": m.group(1), "hours": None, "closed": None}
    note = m.group(2)
    o["access"] = note.split("　")[0] if "徒歩" in note else ""
    if not o["access"]: o["access_memo"] = "公式は「※" + note + "」のみ（駅からの距離の記載なし）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lifeby53.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("access_memo",""))
