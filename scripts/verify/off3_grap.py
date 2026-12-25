#!/usr/bin/env python3
"""プライベートジム グラップ GRAP（/gyms/grap/*）の公式の値を書き写す（区分③やり直し）。1店舗（名古屋・大須）。
公式：grap-gym.com /access/（住所・営業時間・最寄り駅）、/planprice_standard/・-light/・-pair/・-vip/（料金・入会金・体験・レンタル）、/q-and-a/（支払い）
・公式の住所は「大須3-5-49 第二ハセビル4階北B号室」。当サイトの「大須3-5-13 ハセビル3F」は公式のどのページにも無い
・入会金29,800円（税込）。体験無料（体験から3日以内の入会でトレーニング1回分追加）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://grap-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "grap-gym_com_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("access_.html"); st = rd("planprice_standard_.html"); li = rd("planprice-light_.html"); pa = rd("planprice-pair_.html"); vi = rd("planprice-vip_.html"); qa = rd("q-and-a_.html")
def num(x): return int(x.replace(",", ""))
PL = []
for c, lim, per, p in re.findall(r"(\d+)回コース（(有効期限\dヶ月)） \| 1回あたり ([\d,]+)円 \| ([\d,]+)円", st):
    PL.append({"label": f"スタンダードコース {c}回（1回60分・{lim}）{p}円（税込）", "count": int(c), "minutes": 60, "price": num(p)})
m = re.search(r"ライトコースの料金（税込） \| 1回（40分） \| ([\d,]+)円 \| 4回コース \| ([\d,]+)円 \| 8回コース \| ([\d,]+)円", li)
PL += [{"label": f"ライトコース 1回（40分）{m.group(1)}円（税込）", "count": 1, "minutes": 40, "price": num(m.group(1))},
       {"label": f"ライトコース 4回コース（40分・有効期限1ヶ月）{m.group(2)}円（税込）", "count": 4, "minutes": 40, "price": num(m.group(2))},
       {"label": f"ライトコース 8回コース（40分・有効期限2ヶ月）{m.group(3)}円（税込）", "count": 8, "minutes": 40, "price": num(m.group(3))}]
for c, per, p in re.findall(r"(\d+)回コース（お2人合計） \| お1人あたり1回 ([\d,]+)円 \| ([\d,]+)円", pa):
    PL.append({"label": f"ペアコース {c}回（お2人合計・1回90分・2名同時）{p}円（税込）", "count": int(c), "minutes": 90, "price": num(p), "name_re": "ペア"})
m = re.search(r"VIP（パーソナライズプラン）の料金（税込） \| 16回コース \| ストレッチ16回付き \| ([\d,]+)円 \| 24回コース \| ストレッチ24回付き・1回あたり32,000円 \| ([\d,]+)円", vi)
PL += [{"label": f"VIP（パーソナライズプラン）16回コース（1回90分・ストレッチ16回付き）{m.group(1)}円（税込）", "count": 16, "minutes": 90, "price": num(m.group(1))},
       {"label": f"VIP（パーソナライズプラン）24回コース（1回90分・ストレッチ24回付き）{m.group(2)}円（税込）", "count": 24, "minutes": 90, "price": num(m.group(2))}]
assert len(PL) == 9, PL
for s in (st, li, pa): assert "入会金 | 29,800円" in s
assert "体験は無料です。" in st and "ウェア・シューズ・タオルは無料でお貸しします。" in st
assert "主要なクレジットカードに対応していて、カードの分割払いでご契約いただけます。" in qa
assert "体験から3日以内にご入会いただいた方は、お申し込みのコースにトレーニング1回分を追加します。" in qa
a = re.search(r"アクセス \| (プライベートジムグラップ) \| 〒[\d\-]+ \| (.+?) \| 営業時間 (\S+) \|", ac)
acc = "／".join(f"{s}駅（{l}）徒歩{w}分" for l, s, w in re.findall(r"(地下鉄\S+?)「 \| (\S+) \| 」駅 \| 徒歩(\d+)分", ac))
out = {"brand": "grap", "list_url": B + "access/", "common": {}, "stores": {"/gyms/grap/sakae": {
    "src": B + "access/", "name": "プライベートジム グラップ（GRAP）", "name_memo": "公式は1店舗のみで「名古屋店」の表記なし",
    "address": a.group(2), "address_memo": "公式（アクセス・全ページ下部）は「愛知県名古屋市中区大須3-5-49 第二ハセビル4階北B号室」。当サイトの「大須3-5-13 ハセビル3F」は保存した公式ページのどこにも無い（移転の告知も無い）",
    "access": acc, "hours": a.group(3), "closed": None, "hours_memo": "公式に定休日の記載なし（電話受付9:00〜22:00）",
    "price_src": B + "planprice_standard/", "plans": PL,
    "fee": {"text": "入会金 29,800円（税込）", "prices": [29800], "src": B + "planprice_standard/"},
    "trial": {"text": "体験は無料（体験から3日以内のご入会でトレーニング1回分を追加）", "prices": [0], "src": B + "q-and-a/"}, "trial_src": B + "q-and-a/",
    "payment": {"text": "主要なクレジットカードに対応。カードの分割払いでご契約いただけます（分割の回数と手数料はカード会社の規定による）", "kinds": ["クレジットカード", "分割・ローン"], "src": B + "q-and-a/"},
    "rental": {"text": "ウェア・シューズ・タオルは無料でお貸しします", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "planprice_standard/"}}}}
# プランごとの出典ページ（tomomi-2 1585966832647413781：ペアは /planprice-pair/、VIP は /planprice-vip/）
for _o in out["stores"].values():
    for _q in _o.get("plans") or []:
        _q["src"] = B + ("planprice-pair/" if "ペア" in _q["label"] else "planprice-vip/" if "VIP" in _q["label"] else "planprice-light/" if "ライト" in _q["label"] else "planprice_standard/")
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/grap.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/grap/sakae"]; print(o["address"], "|", o["access"], "|", o["hours"], "|", [(q["count"], q["price"]) for q in PL])
