#!/usr/bin/env python3
"""BEYOND 掛川店（区分③の /gyms/beyond/kakegawa のみ）の公式の値を書き写す（区分③やり直し）。
ブランドキーは beyond_g3（①②の beyond 店舗の official3 と混ざらないよう別名。redo3.py は official3 の stores のパスで店舗を引く）。
公式：beyond-gym.com/gym/gym-kakegawa/（店舗情報・料金・体験・レンタル・分割払いが店舗ページに載る）
・回数券 STANDARD 10 102,300円／ACHIEVE 20 187,000円／BEYOND 30 264,000円、ライフプランニング16 290,400円／24 435,600円、
  マンスリー2 17,600円／4 35,200円／8 69,300円（1回50分）。入会金0円・体験50分0円・ウェアタオル0円
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://beyond-gym.com/gym/gym-kakegawa/"
s = " | ".join(text(open(os.path.join(SRC, "pages", "beyond-gym_com_gym_gym-kakegawa_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
info = re.search(r"BEYOND掛川店の \| 店舗情報 \| 住所 \| (.+?) \| アクセス \| (.+?) \| TEL \| .+? \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", s)
def num(x): return int(x.replace(",", ""))
PL = []
for nm, c, p in re.findall(r"(STANDARD 10|ACHIEVE 20|BEYOND 30) \| (\d+)回 \| ([\d,]+)円", s):
    PL.append({"label": f"回数券 {nm} {c}回 {p}円（税込・1回50分）", "count": int(c), "minutes": 50, "price": num(p)})
for nm, c, mo, p in re.findall(r"(ライフプランニング\d+) \| (\d+)回/(\dヶ月) \| ([\d,]+)円", s):
    PL.append({"label": f"{nm}（{c}回/{mo}・食事管理付き）{p}円（税込・1回50分）", "count": int(c), "minutes": 50, "price": num(p)})
for nm, c, p in re.findall(r"(マンスリー\d) \| (\d+)回/月 \| ([\d,]+)円", s):
    PL.append({"label": f"{nm}（月{c}回）{p}円（税込・コース終了後の継続プラン）", "count": int(c), "minutes": 50, "price": num(p)})
assert len(PL) == 8, PL
assert "入会金 | 0 | 円 | 体験 | 0 | 円 | レンタルウェア・タオル | 0 | 円" in s
o = {"src": U, "price_src": U, "trial_src": U, "name": "掛川店", "address": info.group(1), "access": info.group(2), "hours": info.group(3), "closed": info.group(4),
     "plans": PL,
     "fee": {"text": "入会金0円", "prices": [0]},
     "trial": {"text": "体験トレーニング0円（50分・初回限定）", "prices": [0], "src": U},
     "payment": {"text": "ライフプランニングコース・回数券はクレジットカードの分割払い（最大26回）に対応", "kinds": ["クレジットカード", "分割・ローン"]},
     "rental": {"text": "レンタルウェア・タオル0円。レンタルシューズあり（店舗に問い合わせ）", "items": {"ウェア": "無料", "タオル": "無料", "シューズ": "あり"}},
     "hours_memo": "公式の定休日は「年中無休」"}
out = {"brand": "beyond_g3", "list_url": "https://beyond-gym.com/gym/", "common": {}, "stores": {"/gyms/beyond/kakegawa": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/beyond_g3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"]); [print(q["label"]) for q in PL]
