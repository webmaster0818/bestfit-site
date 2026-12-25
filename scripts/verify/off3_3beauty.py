#!/usr/bin/env python3
"""3BEAUTY（/gyms/3beauty/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：3beauty-gym.com。/studio/（上野稲荷町店の所在地・最寄り駅・曜日別営業時間）、/plan/（料金・入会金）、/faq/（レンタル・ペア）。
・月8回 税込68,200円／月6回 税込52,800円／月4回 税込36,300円（1回約60分）。月12回は公式に無い
・入会金：「通常30,000円」（税込額の記載なし）→ 無料体験当日入会・HP予約限定で15,000円（税込16,500円）、12/31まで
・無料体験。支払いは「ご利用可能決済」が画像のみ（文字なし）→ None
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://3beauty-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
st = rd("3beauty-gym_com_studio_.html"); pr = rd("3beauty-gym_com_plan_.html"); fq = rd("3beauty-gym_com_faq_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
PL = []
for c, per, tot in re.findall(r"月(\d+)回 \| (?:人気!! \| )?1回あたり \| [\d,]+ \| 円 \| （税込([\d,]+)円） \| 合計[\d,]+円 \| （税込([\d,]+)円）", pr):
    PL.append({"label": f"月{c}回 合計{tot}円（税込・1回約60分・1回あたり税込{per}円）", "count": int(c), "minutes": 60, "price": int(tot.replace(",", ""))})
assert len(PL) == 3, PL
need(pr, "1回約60分", "通常30,000円 | 15,000 | 円 | （税込16,500円）", "12/31 | まで限定！ | 入会金 | 15,000 | 円 | OFF！", "無料体験当日のご入会、 | 当HPからのご予約限定で", "PAYMENT | ご利用可能決済")
need(fq, "ウェアとタオルレンタルのオプション", "プロテインとレンタルシューズを無料", "合計額から20％OFF")
a = re.search(r"所在地 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 最寄り駅 \| (.+?) \| 営業時間 \| (.+?) \| ©", st)
hours = a.group(4).replace(" | ", " ")
o = {"src": B + "studio/", "name": "上野稲荷町店", "address": a.group(1) + " " + a.group(2), "access": "／".join(a.group(3).split(" | ")),
     "hours": hours, "closed": "（月）定休日・（木）定休日", "name_memo": "公式の表記は「パーソナルジム3BEAUTY上野稲荷町店」"}
need(st, "パーソナルジム3BEAUTY上野稲荷町店")
out = {"brand": "3beauty", "list_url": B + "studio/", "common": {"price_src": B + "plan/", "plans": PL,
    "fee": {"text": "入会金 通常30,000円（税込額の記載なし）。無料体験当日のご入会・当HPからのご予約限定で15,000円（税込16,500円）（12/31まで）", "prices": [16500],
            "memo": "通常30,000円は税込か税別かの記載なし（料金は税別表記＋税込併記のため税別と思われるが税込額は書かれていない）。16,500円は条件付き"},
    "trial": {"text": "無料体験トレーニング", "prices": [0], "src": B + "plan/"}, "trial_src": B + "plan/",
    "payment": None, "payment_src": B + "plan/", "payment_memo": "「ご利用可能決済」は画像（plan_img005.png）のみで文字の記載なし",
    "rental": {"text": "シューズ無料。ウェアとタオルはレンタルのオプションを付けることが可能（料金の記載なし）", "items": {"シューズ": "無料", "ウェア": "あり", "タオル": "あり"}, "src": B + "faq/"},
    "campaign": {"text": "入会金15,000円OFF（無料体験当日のご入会、当HPからのご予約限定）", "src": B + "plan/", "until": "12/31"}},
    "stores": {"/gyms/3beauty/ueno": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/3beauty.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(PL); print(o)
