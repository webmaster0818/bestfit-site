#!/usr/bin/env python3
"""CARAS 西宮店（/gyms/caras/nishinomiya）の公式の値を書き写す（区分③やり直し）。
公式：caras.co.jp（/studio 店舗情報、/ordermadetraining コース・料金、/faq 支払い・持ち物）。住所 相生町8-25 イーズハイツ夙川202号で一致（公式の店名は「西宮店」）。
・基本コース 60分 4回39,600円〜16回123,200円／90分 4回52,800円〜16回176,000円（初回は表示価格の半額）、追加回数券 50分11,000円・75分15,400円、
  ビジター 60分13,200円・90分18,700円、学生割引（60分4回19,800円〜）。すべて税込
・入会金33,000円、体験トレーニング（50分）5,500円。支払い：現金、振り込み、クレジットカード
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://caras.co.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
st = rd("caras_co_jp_studio.html"); pr = rd("caras_co_jp_ordermadetraining.html"); fq = rd("caras_co_jp_faq.html")
m = re.search(r"西宮店 \| 住所 \| 〒[\d-]+ \| (.+?) \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| アクセス \| ACCESS \| ■電車でお越しの方 \| (.+?) \|", st)
def num(x): return int(x.replace(",", ""))
def zen(x): return unicodedata.normalize("NFKC", x)
PL = []
bs = pr[pr.find("BASIC COURSE"):pr.find("追加回数券（基本コース継続）")]
for mn in ("60", "90"):
    seg = bs[bs.find(f"{mn}分コース"):]; seg = seg[:seg.find("90分コース", 5)] if mn == "60" else seg
    for c, p in re.findall(r"([０-９\d]+)回コース \| ￥([\d,]+)", seg):
        PL.append({"label": f"基本コース {mn}分 {zen(c)}回コース {p}円（初回は表示価格の半額・税込）", "count": int(zen(c)), "minutes": int(mn), "price": num(p), "name_re": "^(?!.*学割)"})
cp = pr[pr.find("COUPON"):pr.find("ビジター（都度利用）")]
PL += [{"label": f"追加回数券（基本コース継続）{mn}分コース 追加1回 {p}円（税込）", "count": 1, "minutes": int(mn), "price": num(p), "name_re": "^(?!.*学割)"} for mn, p in re.findall(r"(\d+)分コース　追加1回 \| ￥([\d,]+)", cp)]
vs = pr[pr.find("VISITOR"):pr.find("学生割引 | STUDENT")]
PL += [{"label": f"ビジター（都度利用）{mn}分コース 1回 {p}円（税込）", "count": 1, "minutes": int(mn), "price": num(p), "name_re": "^(?!.*学割)"} for mn, p in re.findall(r"(\d+)分コース　1回 \| ￥([\d,]+)", vs)]
sd = pr[pr.find("STUDENT DISCOUNT"):pr.find("体験コースはこちら")]
for mn in ("60", "90"):
    seg = sd[sd.find(f"{mn}分コース"):]; seg = seg[:seg.find("90分コース", 5)] if mn == "60" else seg
    for c, p0, p in re.findall(r"([０-９\d]+)回コース \| ￥([\d,]+) \| → \| ￥([\d,]+)", seg):
        PL.append({"label": f"学生割引 {mn}分 {zen(c)}回コース {p}円（通常{p0}円・税込）", "count": int(zen(c)), "minutes": int(mn), "price": num(p), "name_re": "学割"})
assert len(PL) == 20, len(PL)
assert "入会金 | ￥33,000" in pr and "体験トレーニング（50分） | ￥5,500" in pr
pay = re.search(r"お支払いに関しては、(.+?)にてご対応", fq).group(1)
o = {"src": B + "studio", "name": "西宮店", "address": m.group(1) + " " + m.group(2).replace("\u200b", ""), "access": m.group(6), "hours": m.group(4), "closed": m.group(5)}
out = {"brand": "caras", "list_url": B + "studio", "common": {"price_src": B + "ordermadetraining", "plans": PL,
    "fee": {"text": "入会金33,000円（税込）", "prices": [33000]},
    "trial": {"text": "体験トレーニング（50分）5,500円（税込）。カウンセリング無料", "prices": [5500], "src": B + "ordermadetraining"},
    "payment": {"text": pay, "kinds": ["現金", "銀行振込", "クレジットカード"], "src": B + "faq"},
    "rental": {"text": "動きやすい服装・タオル・お飲み物をご用意ください（スタジオには室内ウエアのご用意があります）", "items": {"ウェア": "あり"}, "src": B + "faq"}},
    "stores": {"/gyms/caras/nishinomiya": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/caras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, pay); [print(q["label"]) for q in PL]
