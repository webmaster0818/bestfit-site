#!/usr/bin/env python3
"""B-FIT 麻布十番店（/gyms/bfit/azabuzyuban）の公式の値を書き写す（区分③やり直し）。
公式：b-fit.co.jp（1ページ構成。PRICE・FAQ・Access。店名「B-FIT 麻布十番店」・住所 三田1-2-16プラザ麻布202 で一致）。
・料金に税込・税別の記載なし（金額は表記どおり）。管理栄養士月額・マッサージはパーソナルトレーニングでないため除外
・体験60分5,000円（体験レッスン当日入会で無料）、入会金22,000円。支払い方法・定休日の記載なし。「レンタルもございます」（品目・料金の記載なし）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://b-fit.co.jp/"
t = " | ".join(text(open(os.path.join(SRC, "pages", "b-fit_co_jp_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
m = re.search(r"Access \| (B-FIT 麻布十番店) \| 住所 \| 〒[\d-]+ \| (.+?) \| 営業時間 \| (.+?) \| (.+?) \| サービス .+? 最寄り駅 \| (.+?) \| (.+?) \| (.+?) \| お電話", t)
pr = t[t.find("PRICE | 入会金"):t.find("その他 | 管理栄養士")]
def num(x): return int(x.replace(",", ""))
PL = []
for nm, p in re.findall(r"((?:短期集中|マイク指名)16回コース)[￥¥]([\d,]+)", pr):
    PL.append({"label": f"{nm} {p}円（有効期限2ヶ月・パーソナルトレーニング60分＋ストレッチ10分）", "count": 16, "minutes": 70, "price": num(p)})
seg = pr[pr.find("整えて鍛える | 70分月額"):pr.find("パーソナルトレーニング | チケット60分")]
PL += [{"label": f"整えて鍛える70分月額 {c}回 {p}円（トレーニング40分＋ほぐし30分）", "count": int(c), "minutes": 70, "price": num(p)} for c, p in re.findall(r"(\d+)回 \| ￥([\d,]+)", seg)]
seg = pr[pr.find("パーソナルトレーニング | チケット60分"):pr.find("マイク指名月額70分")]
PL += [{"label": f"パーソナルトレーニングチケット60分 {c}回 {p}円", "count": int(c), "minutes": 60, "price": num(p)} for c, p in re.findall(r"(\d+)回 \| ￥([\d,]+)", seg)]
seg = pr[pr.find("マイク指名月額70分"):pr.find("マイク指名70分チケット")]
PL += [{"label": "マイク指名月額70分 単発 " + re.search(r"単発 \| ￥([\d,]+)", seg).group(1) + "円", "count": 1, "minutes": 70, "price": num(re.search(r"単発 \| ￥([\d,]+)", seg).group(1))}]
PL += [{"label": f"マイク指名月額70分 {c}回 {p}円", "count": int(c), "minutes": 70, "price": num(p)} for c, p in re.findall(r"(\d+)回 \| ￥([\d,]+)", seg)]
seg = pr[pr.find("マイク指名70分チケット"):]
PL += [{"label": f"マイク指名70分チケット {c}回 {p}円", "count": int(c), "minutes": 70, "price": num(p)} for c, p in re.findall(r"(\d+)回 \| ￥([\d,]+)", seg)]
assert len(PL) == 14, len(PL)
assert "入会金 | ￥22,000" in pr and "体験料：60分 | ￥5,000 | 体験レッスン当日入会で無料" in pr and "税" not in t
o = {"src": B, "name": m.group(1), "address": m.group(2), "access": m.group(5) + m.group(6) + "／" + m.group(7),
     "hours": m.group(3) + "／" + m.group(4), "closed": None}
out = {"brand": "bfit", "list_url": B, "common": {"price_src": B + "#price", "plans": PL,
    "fee": {"text": "入会金22,000円（税込・税別の記載なし）", "prices": [22000]},
    "trial": {"text": "パーソナルトレーニング体験料金 60分5,000円（体験レッスン当日入会で無料）", "prices": [5000, 0], "src": B},
    "payment": None, "payment_src": B,
    "rental": {"text": "「動きやすい服装をお持ちください。レンタルもございます。」（品目・料金の記載なし）", "items": {"ウェア": "あり"}, "src": B}},
    "stores": {"/gyms/bfit/azabuzyuban": o}}
for q in PL: q["label"] += "（税込・税別の記載なし）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bfit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o); [print(q["label"]) for q in PL]
