#!/usr/bin/env python3
"""Body Innovation 関内店（/gyms/bodyinnovation/kannai）の公式の値を書き写す（区分③やり直し）。
公式：body-i.com（トップに料金・アクセス・よくある質問。/course-price/ に料金と支払い方法）。店名・住所 長者町5-50 FKビル502 で一致。
・月6回コース（60分）2ヶ月全12回118,800円／3ヶ月全18回158,400円／4ヶ月全24回184,800円、月2回コース（60分）2ヶ月全4回19,800円／3ヶ月全6回35,200円／4ヶ月全8回46,200円（税込）
・入会キャンペーン：入会金22,000円→0円、月額（月2回・60分）15,400円（キャンペーン終了後は上記コースの料金）
・60分の無料体験。ウェア・シューズ・タオル無料。支払い：クレジットカード（Visa・Mastercard・JCB・American Express）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://body-i.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
t = rd("body-i_com_.html"); cp = rd("body-i_com_course-price_.html")
m = re.search(r"STUDIO \| (.+?) \| ADDRESS \| 〒[\d-]+\s*(.+?) \| ACCESS \| (.+?) \| TEL .+? HOURS \| (.+?) \| CLOSED \| (.+?) \|", t)
def num(x): return int(x.replace(",", ""))
PL = []
for grp, end in (("月6回コース（60分） | 2ヶ月コース", "パーソナルトレーニング&骨格矯正 | 月2回コース"), ("月2回コース（60分） | 2ヶ月コース", "まずは 60分の無料体験")):
    seg = cp[cp.find(grp):]; seg = seg[:seg.find(end)]
    for mo, c, p in re.findall(r"(\d)ヶ月コース \| 全(\d+)回 \| ¥([\d,]+) \| （税込）", seg):
        PL.append({"label": f"パーソナルトレーニング&骨格矯正 {grp[:3]}コース（60分） {mo}ヶ月コース 全{c}回 {p}円（税込）", "count": int(c), "minutes": 60, "price": num(p)})
assert len(PL) == 6, PL
pay = re.search(r"お支払いは(クレジットカード（[^）]+）)に対応しています", cp).group(1)
assert "入会金 | ¥22,000 | ¥0 | ADMISSION FREE | 月額（月2回・60分） | ¥15,400" in t and "・ウェア ・シューズ ・タオルは無料。" in t and "まずは 60分の無料体験 から。" in t
o = {"src": B, "name": "関内店", "name_memo": "公式の表記は「" + m.group(1) + "」「Body Innovation 関内店」", "address": m.group(2), "access": m.group(3), "hours": re.sub(r"（.*?）", "", m.group(4)), "closed": m.group(5)}
out = {"brand": "bodyinnovation", "list_url": B, "common": {"price_src": B + "course-price/", "plans": PL,
    "fee": {"text": "入会金22,000円（入会キャンペーン中は0円）", "prices": [22000, 0], "fix": "22,000円を主にし、「入会キャンペーン中0円」を添える"},
    "trial": {"text": "60分の無料体験", "prices": [0], "src": B},
    "payment": {"text": pay, "kinds": ["クレジットカード"], "src": B + "course-price/"},
    "rental": {"text": "ウェア・シューズ・タオルは無料（靴下なども貸出無料）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B},
    "campaign": {"text": "入会キャンペーン（期間限定）：入会金22,000円→0円、月額（月2回・60分）15,400円。キャンペーン終了後は通常コースの料金", "src": B, "until": None}},
    "stores": {"/gyms/bodyinnovation/kannai": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bodyinnovation.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, pay); [print(q["label"]) for q in PL]
