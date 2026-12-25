#!/usr/bin/env python3
"""BODY IMAGE（/gyms/bodyimage/meguro）の公式の値を書き写す（区分③やり直し）。
公式：body-image.jp。/gym/（店舗情報）、/course/（料金・入会金）、トップ（体験）。
・集中プログラム 16回136,000円／24回199,200円／32回259,200円、月額 週1回コース38,000円（月4回）／2週に1回コース20,000円（月2回）。1回60分（トレーニング45分＋お着替え15分）・税込
・入会金22,000円（体験から1週間以内のご入会で無料）。体験トレーニング＋カウンセリング5,500円（約90分・1週間以内の入会で後日全額返金）
・ウエア上下・タオル無料（シューズの記載なし）。支払い方法の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://body-image.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
g = rd("body-image_jp_gym_.html"); c = rd("body-image_jp_course_.html"); t = rd("body-image_jp_.html")
m = re.search(r"店舗名 \| (.+?) \| 住所 \| 〒[\d-]+ (.+?) \| アクセス \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", g)
def num(x): return int(x.replace(",", ""))
PL = [{"label": f"{n} {k}回 {p}円（1回60分＝トレーニング45分＋お着替え15分・税込）", "count": int(k), "minutes": 60, "price": num(p)}
      for n, k, p in re.findall(r"(\dヶ月集中プログラム) \| (\d+)回（[^|]*） \| ([\d,]+) \| 円", c)]
PL += [{"label": f"{n} {p}円／月（月{k}回・1回60分・税込）", "count": int(k), "minutes": 60, "price": num(p)}
       for n, p, k in re.findall(r"(週1回コース|2週に1回コース) \| [^|]+ \| ([\d,]+) \| 円 \| ／月 \| 1回あたり [\d,]+円 \| 回数 \| 月(\d)回", c)]
assert len(PL) == 5, PL
assert "入会金 | 22,000円 | 体験から1週間以内のご入会で | 無料" in c and "体験トレーニング＋カウンセリング | 5,500円 | 税込 ／ 約90分" in t
o = {"src": B + "gym/", "name_memo": "公式は1店舗のみで店名は「" + m.group(1) + "」（支店名なし）。店名の照合はしない", "address": m.group(2), "access": m.group(3), "hours": m.group(4), "closed": m.group(5),
     "address_memo": "番地2-16-11は一致。建物名は公式「EN下目黒 101」、当サイト「Meguro Point101」"}
out = {"brand": "bodyimage", "list_url": B, "common": {"price_src": B + "course/", "plans": PL,
    "fee": {"text": "入会金22,000円（体験から1週間以内のご入会で無料）", "prices": [22000, 0]},
    "trial": {"text": "体験トレーニング＋カウンセリング5,500円（税込・約90分。体験後1週間以内のご入会で後日全額返金）", "prices": [5500, 0], "src": B},
    "payment": None, "payment_src": B + "course/",
    "rental": {"text": "ウエア上下レンタル無料・タオル無料（シューズの記載なし）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "gym/"}},
    "stores": {"/gyms/bodyimage/meguro": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bodyimage.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o); [print(q["label"]) for q in PL]
