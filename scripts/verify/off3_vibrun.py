#!/usr/bin/env python3
"""VIBRUN（/gyms/vibrun/kinsichou 錦糸町・住吉店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：vibrun-pg.com（/sumiyoshi/ 店舗ページ、/course/ 料金・コース・入会金・体験・支払い）
・月額制は12月限定キャンペーンで初月20%OFF（2026年12月31日まで）。通常価格を price に
・モニタープラン（/monitor-plan/）は金額の文字なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://vibrun-pg.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
st = rd("vibrun-pg_com_sumiyoshi_.html"); co = rd("vibrun-pg_com_course_.html")
inf = st[st.find("店舗情報・アクセス"):]
o = {"src": B + "sumiyoshi/", "name": "パーソナルジムVIBRUN錦糸町・住吉店"}
need(st, "住吉のパーソナルジム｜【公式】VIBRUN錦糸町・住吉店")
o["address"] = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \|", inf).group(1)
o["hours"] = re.search(r"営業時間 \| (.+?) \|", inf).group(1); o["closed"] = None
o["access"] = "／".join(re.search(r"アクセス \| (「住吉駅」徒歩\d+分) \| (「錦糸町駅」徒歩\d+分)", inf).groups())
o["access_memo"] = "店舗ページ本文に「住吉駅B2出口から徒歩2分」"
PL = []
for c, p in re.findall(r"月 \| (\d) \| 回 \| (?:オススメ！ \| )?初月 20%OFF \| 通常 \| ¥([\d,]+)", co):
    PL.append({"label": f"月額制プラン 月{c}回 {p}円（税込・通常）", "count": int(c), "minutes": None, "price": int(p.replace(",", ""))})
def tickets(start, end, lab, mn, per=False):
    seg = co[co.find(start):co.find(end, co.find(start) + 10)]
    for c, p in re.findall(r"(\d+) \| 回コース \| (?:オススメ！ \| )?(?:総額|お1人あたり) \| ¥([\d,]+)", seg):
        PL.append({"label": f"{lab} {c}回コース {p}円（税込{'・お1人あたり' if per else ''}）", "count": int(c), "minutes": mn, "price": int(p.replace(",", ""))})
tickets("チケット制プラン | ダイエット・ボディメイクコース", "VIBRUN’sコース | 30分", "チケット制 ダイエット・ボディメイクコース（60分）", 60)
tickets("VIBRUN’sコース | 30分", "全身美容矯正コース | 60分", "VIBRUN’sコース（トレーニング30分＋整体30分・錦糸町・住吉店のみ）", None)
tickets("全身美容矯正コース | 60分", "ペアパーソナルコース | お2人", "全身美容矯正コース（トレーニング60分＋整体30分・錦糸町・住吉店のみ）", None)
tickets("2:1 ペアパーソナル", "2:2 ペアパーソナル", "ペアパーソナル 2:1（90分）", 90, True)
tickets("2:2 ペアパーソナル", "※2:1はトレーナー1名", "ペアパーソナル 2:2（90分・錦糸町・住吉店のみ）", 90, True)
need(co, "体験トレーニング | 60分 | ¥6,000 | (税込) | ご入会で無料", "入会金 | ¥22,000 | (税込) | ※体験当日のご入会で入会金が無料になるキャンペーンを実施中です。",
     "現金、銀行振込、クレジットカードをご利用いただけます。体験トレーニングはQRコード決済にも対応しています。", "ウェアとタオルの無料レンタルが含まれます", "※2026年12月31日までにご入会いただいた方が対象です。")
out = {"brand": "vibrun", "list_url": B, "common": {"price_src": B + "course/", "plans": PL, "plans_memo": "月額制のトレーナー指名料：初月11,000円・2ヶ月目以降毎月5,500円（税込）",
    "fee": {"text": "入会金22,000円（税込）。体験当日のご入会で入会金無料のキャンペーン実施中", "prices": [22000, 0]},
    "trial": {"text": "体験トレーニング60分 6,000円（税込）・ご入会で無料。無料カウンセリング0円", "prices": [6000, 0], "src": B + "course/"}, "trial_src": B + "course/",
    "payment": {"text": "現金、銀行振込、クレジットカード（体験トレーニングはQRコード決済にも対応）", "kinds": ["現金", "銀行振込", "クレジットカード"], "src": B + "course/"}, "payment_src": B + "course/",
    "rental": {"text": "全てのコースにウェアとタオルの無料レンタル（トレーニングシューズはお預かり可）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "course/"}, "rental_src": B + "course/",
    "campaign": {"text": "12月限定キャンペーン：月額制プランの初月コース料金20%OFF（月4回39,700円→31,760円・月6回58,950円→47,160円・月8回77,000円→61,600円、2ヶ月目以降は通常料金。チケット制は対象外）／体験当日の入会で入会金無料", "src": B + "course/", "until": "2026-12-31"}},
    "stores": {"/gyms/vibrun/kinsichou": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/vibrun.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [(q["label"], q["price"]) for q in PL])
