#!/usr/bin/env python3
"""3c fitness（/gyms/3cfitness/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：3cfitness.com。/studio/itabashi/（住所・営業時間・アクセス・料金・支払い）、/plan-price/（料金・比較表）。
・月額プラン 月2回17,600円／週1回29,700円／週2回52,800円、回数券 4回35,200円／8回70,400円／12回105,600円（1回60分・税込）
・入会金：比較表に「期間限定で0円」「33,000円（税込）」。体験：無料（期間限定キャンペーン）
・営業時間：店舗ページは「9:00 ~ 22:00／10:00 ~ 22:00（月曜日のみ）」、料金ページの比較表は「板橋店：月曜定休日」→ 食い違い（自分では決めない）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://3cfitness.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
st = rd("3cfitness_com_studio_itabashi_.html"); pr = rd("3cfitness_com_plan-price_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
PL = []
for lab, per, tot in re.findall(r"(月2回|週1回|週2回|4回券|8回券|12回券) \| プラン \| 1回あたり\(60分\) \| ([\d,]+) \| 円 \| \(税込\) \| 合計 ([\d,]+)円\(税込\)", pr):
    c = {"月2回": 2, "週1回": 4, "週2回": 8}.get(lab) or int(lab[:-2])
    kind = "月額プラン" if lab in ("月2回", "週1回", "週2回") else "回数券プラン"
    PL.append({"label": f"{kind} {lab}プラン 合計{tot}円（税込・1回60分・1回あたり{per}円）", "count": c if kind == "回数券プラン" or lab == "月2回" else None, "minutes": 60, "price": int(tot.replace(",", ""))})
assert len(PL) == 6, PL
for q in PL:
    if q["count"] is None: q["memo"] = "公式は「週1回／週2回」の月額プラン（月の回数の記載なし）"
need(pr, "入会金 | 期間限定で | 0 | 円 | 33,000 | 円（税込）", "板橋店：月曜定休日", "現金、各種クレジットカード、コード決済に対応しています。")
need(st, "期間限定で入会金無料、体験料無料キャンペーン", "体験トレーニングを | 無料 | で実施しています！", "レンタル | ウエア | レンタル | シューズ")
a = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| TEL \| [\d\-]+ \| 営業時間 \| (.+?) \| (.+?) \| アクセス \| (.+?) \| 駅から", st)
acc = "／".join(re.sub(r"\s+", " ", x) for x in a.group(5).split(" | "))
o = {"src": B + "studio/itabashi/", "name": "板橋店", "address": a.group(1) + " " + a.group(2), "access": acc,
     "hours": a.group(3) + "／" + a.group(4), "closed": None,
     "hours_memo": "公式の中で食い違う：店舗ページは「9:00 ~ 22:00／10:00 ~ 22:00（月曜日のみ）」（月曜も営業）、料金ページ・店舗ページの比較表は「9:00~22:00 板橋店：月曜定休日」。定休日は決めずに空欄",
     "hold": "公式の中で月曜の扱い（10:00~22:00営業／月曜定休日）が食い違う"}
out = {"brand": "3cfitness", "list_url": B, "common": {"price_src": B + "plan-price/", "plans": PL,
    "fee": {"text": "入会金 期間限定で0円（通常33,000円（税込））", "prices": [33000, 0], "memo": "比較表の記載。期限の記載なし"},
    "trial": {"text": "体験トレーニング無料（期間限定で入会金無料、体験料無料キャンペーン）", "prices": [0], "src": B + "studio/itabashi/", "memo": "通常の体験料の記載なし"},
    "trial_src": B + "studio/itabashi/",
    "payment": {"text": "現金、各種クレジットカード（VISA、mastercard、JCB、AMERICAN EXPRESS、Diners Club、Union Pay（銀聯）、DISCOVER）、コード決済（iD、suica（交通系）、QUICPay、Edy、nanaco、waon）", "kinds": ["現金", "クレジットカード", "電子マネー"]},
    "rental": {"text": "無料サービス：レンタルウエア・レンタルシューズ（タオルの記載なし）", "items": {"ウェア": "無料", "シューズ": "無料"}},
    "campaign": {"text": "期間限定で入会金無料、体験料無料キャンペーン", "src": B + "studio/itabashi/", "until": None}},
    "stores": {"/gyms/3cfitness/itabashi": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/3cfitness.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(PL); print(o)
