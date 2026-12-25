#!/usr/bin/env python3
"""STEELO GYM（/gyms/steelo/sakai）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.steelogym.jp（/gym 店舗案内、/menu 料金、/qa 支払い・レンタル、/news/859 キャンペーン）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.steelogym.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
g = rd("www_steelogym_jp_gym.html"); m = rd("www_steelogym_jp_menu.html"); qa = rd("www_steelogym_jp_qa.html"); top = rd("www_steelogym_jp_.html"); nw = rd("www_steelogym_jp_news_859.html")
o = {"src": B + "gym"}
o["name"] = re.search(r"店舗名 \| (.+?) \|", g).group(1)
o["address"] = re.search(r"所在地 \| 〒[\d\-]+ \| (.+?) \|", g).group(1)
o["hours"] = re.search(r"営業時間 \| (.+?) \|", g).group(1)
o["closed"] = re.search(r"定休日 \| (.+?) \|", g).group(1)
acc = [re.sub(r"\s+", " ", x).strip() for x in re.search(r"アクセス \| (.+?) \| 駐車場", top).group(1).split(" | ")]  # トップの店舗情報欄（店舗案内ページと同じ文言）
o["access"] = "／".join(dict.fromkeys(acc))
PL = [{"label": "月会費 Aコース 月2回×40分 10,000円（税込・3ヶ月以上の契約・午前10時〜13時）", "count": 2, "minutes": 40, "price": 10000},
      {"label": "月会費 Bコース 月4回×40分 20,000円（税込・3ヶ月以上の契約）", "count": 4, "minutes": 40, "price": 20000}]
for mn in (60, 80):
    seg = m[m.find(f"{mn}分コース | 1ヶ月コース（全8回）"):]
    for mo, c, p in re.findall(r"(\d)ヶ月コース（全(\d+)回） \| ([\d,]+)円（税込）", seg)[:4]:
        PL.append({"label": f"{mn}分コース {mo}ヶ月コース（全{c}回）{p}円（税込）", "count": int(c), "minutes": mn, "price": int(p.replace(",", ""))})
need(m, "月2回×40分間 | 10,000円（税込）", "月4回×40分間 | 20,000円（税込）", "体験レッスン | 1回　30分コース", "3,300円（税込）", "1,650円にて実施中", "22,000円（税込）")
need(qa, "銀行振り込みまたはクレジットカード（各社カードをご利用頂けます）のみ", "レンタルウェアとタオルはレンタル可能ですが、シューズはレンタル不可です。")
need(top, "期間限定（2ヶ月コース～）", "入会金が半額", "ダイエットモニター大募集", "毎月1名限定")
need(nw, "入会金【0円】", "期間2027年1月4（月）→2月4（木）")
out = {"brand": "steelo", "list_url": B, "common": {"price_src": B + "menu", "plans": PL,
    "fee": {"text": "入会金22,000円（税込）。期間限定で当日入会の方は半額（2ヶ月コース〜）。入会金無料キャンペーン（2027年1月4日〜2月4日・月会費コース／ダイエットモニターは対象外）", "prices": [22000, 11000, 0], "src": B + "menu"},
    "trial": {"text": "体験レッスン 1回30分 3,300円（税込）。毎月2名様限定キャンペーンで1,650円", "prices": [3300, 1650], "src": B + "menu"}, "trial_src": B + "menu",
    "payment": {"text": "コース代金は銀行振り込みまたはクレジットカード（各社カード）のみ。入会金は指定口座へのお振込（その場での支払いも可）", "kinds": ["銀行振込", "クレジットカード"], "src": B + "qa"}, "payment_src": B + "qa",
    "rental": {"text": "レンタルウェアとタオルはレンタル可能、シューズはレンタル不可（料金の記載なし）", "items": {"ウェア": "あり", "タオル": "あり"}, "src": B + "qa"}, "rental_src": B + "qa",
    "campaign": {"text": "入会金無料キャンペーン：通常22,000円→0円（期間2027年1月4日〜2月4日。月会費コース・ダイエットモニターは対象外）／ダイエットモニター毎月1名限定：2ヶ月・3ヶ月コース（60分）が半額（入会金別途）／体験レッスン毎月2名様限定1,650円", "src": B + "news/859", "until": "2027-02-04（入会金無料キャンペーン）"}},
    "stores": {"/gyms/steelo/sakai": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/steelo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o); print([(q["label"][:14], q["price"]) for q in PL])
