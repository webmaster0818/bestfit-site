#!/usr/bin/env python3
"""B-BODY（/gyms/bbody/*）の公式の値を書き写す（区分③やり直し）。
公式：bbodygym.com。shop.html（4店：田町芝浦・新宿・麹町・六本木の住所と紹介文）、price.html（料金・支払い）、qa.html
・店舗の営業時間・定休日の記載なし。最寄り駅は新宿店の紹介文（牛込柳町駅・若松河田駅 ともに徒歩5分以内）のみ
・月会費コース（入会金10,000円）月4／6／8／12回×45分・60分。都度払い・回数券コース（入会金11,000円・月会費3,300円）45分・60分×1／5／10回
・出張パーソナル（2ヶ月短期8回・16回、都度払い、体験レッスン6,000円）は店舗での受講ではないため plans・体験から除外
・支払い：VISA・マスター・アメックス・JCB。月会費コースはクレジットカードのみ、その他は現金もしくはクレジットカード
・レンタルウェアは田町芝浦店の紹介文にのみ記載
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://bbodygym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "bbodygym_com_" + n + "_html.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
sh = rd("shop"); pr = rd("price")
def num(x): return int(x.replace(",", ""))
PL = []
mon = pr[pr.find("月会費コース | （入会金 10,000円）"):pr.find("（1）トレーニング時間によって")]
for c, seg in re.findall(r"月(\d+)回コース \| (.+?)(?= \| 月\d+回コース|$)", mon):
    for mi, p in re.findall(r"トレーニング時間【(\d+)分】 \| ([\d,]+)円（税込）", seg):
        PL.append({"label": f"月会費コース 月{c}回コース（{mi}分）{p}円（税込）", "count": int(c), "minutes": int(mi), "price": num(p)})
tk = pr[pr.find("都度払い・回数券コース"):pr.find("（1）別途月会費")]
for mi, seg in re.findall(r"(\d+)分コース \| (.+?)(?= \| \d+分コース|$)", tk):
    for c, p in re.findall(r"(\d+)回：([\d,]+)円（税込）", seg):
        PL.append({"label": f"都度払い・回数券コース {mi}分コース {c}回：{p}円（税込）・別途月会費3,300円", "count": int(c), "minutes": int(mi), "price": num(p)})
assert len(PL) == 14, len(PL)
assert "都度払い・回数券コース | （入会金：11,000円　月会費：3,300円）" in pr
pay = re.search(r"お支払方法 \| (VISA・マスター・アメックス・JCB) \| (月会費コースの方は.+?可能です。)", pr)
out = {"brand": "bbody", "list_url": B + "shop.html", "common": {"price_src": B + "price.html", "plans": PL,
    "plans_memo": "出張パーソナルトレーニング（2ヶ月短期8回127,600円・16回246,400円、都度払い）は店舗での受講ではないため除外。公式の60分5回49,500円は45分5回53,284円より安い表記だが、そのまま書き写し",
    "fee": {"text": "月会費コース 入会金10,000円（税込・税別の表記なし＝公式の文字は「入会金 10,000円」のみ）。都度払い・回数券コースは入会金11,000円・月会費3,300円", "prices": [10000]},
    "trial": None, "trial_src": B + "price.html",
    "payment": {"text": pay.group(1) + "。" + pay.group(2) + "（お支払回数は一括払いのみ）", "kinds": ["クレジットカード", "現金"]}, "payment_src": B + "price.html",
    "rental": None, "rental_src": B + "shop.html"},
    "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bbody.json"), encoding="utf-8"))["stores"]):
    n = {"shinjuku": "新宿店", "tamachisibaura": "田町芝浦店"}[p.split("/")[-1]]
    m = re.search(r"\| " + n + r" \| (.+?) \| (.+?) \| ", sh)
    o = {"src": B + "shop.html", "name": n, "address": m.group(1).replace("　", " "), "hours": "", "closed": None,
         "hours_memo": "公式サイト（店舗情報・料金・Q&A）に営業時間・定休日の記載なし",
         "address_memo": "公式の住所は都道府県名なし（「" + m.group(1) + "」）"}
    desc = m.group(2)
    if n == "新宿店":
        o["access"] = "都営地下鉄大江戸線【牛込柳町駅】と【若松河田駅】のあいだ・ともに徒歩5分以内"
        o["access_memo"] = "公式の紹介文「都営地下鉄大江戸線【牛込柳町駅】と【若松河田駅】のあいだにあります。ともに徒歩5分以内の好立地の新宿店。」（駅ごとの分数の記載なし）"
    else:
        o["access"] = ""; o["access_memo"] = "公式の店舗情報に最寄り駅の記載なし"
        o["rental"] = {"text": "男女更衣室・シャワー室・レンタルウェアもございますので、手ぶらでお越しいただくことも可能です（店舗紹介文）", "items": {"ウェア": "あり"}}
        o["address_memo"] += "。当サイトの「reversal gym TOKYO standout内」の記載は公式に無い"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bbody.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["count"], q["minutes"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"])
