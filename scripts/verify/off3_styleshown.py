#!/usr/bin/env python3
"""STYLESHOWN（/gyms/styleshown/akasaka）の公式の値を書き写す（区分③やり直し・batch5）。
公式：styleshown.tokyo（/info/ 店舗情報、/course/ 料金・体験・支払い、/gym/ サービス）。styleshown.com は同社の「筋トレ教習所」LP
・オンライン限定プラン（ZOOM）と食事指導のみ・YouTubeメンバーシップは店舗のパーソナルではないため plans から除く
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://styleshown.tokyo/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
inf = rd("styleshown_tokyo_info_.html"); co = rd("styleshown_tokyo_course_.html"); gy = rd("styleshown_tokyo_gym_.html")
o = {"src": B + "info/"}
o["name"] = re.search(r"店舗 \| (.+?) \|", inf).group(1)
o["address"] = re.search(r"住所 \| (.+?) \|", inf).group(1)
o["access"] = re.search(r"最寄駅 \| (.+?) \|", inf).group(1)
hh = re.search(r"営業時間 \| (.+?) \|", inf).group(1)
o["hours"] = re.sub(r"\s*[(（]不定休[)）]", "", hh).strip(); o["closed"] = "不定休"; o["hours_memo"] = "公式の表記：" + hh
def grab(title):
    i = co.find(title); seg = co[i:i + 400]
    m = re.search(r"料金 \| ([\d,]+)円 \| （税込）", seg); return int(m.group(1).replace(",", "")), seg
PL = []
for title, lab, c, extra in (("スピードチェンジ16", "VIPコース スピードチェンジ16（全16回・週2回ペース・1回60分・有効期限80日）", 16, ""), ("月4回 DAY TIME", "VIPコース 月4回 DAY TIME（週1回ペース・1回60分・10:00～18:00）", 4, ""),
        ("月4回 ALL TIME", "VIPコース 月4回 ALL TIME（週1回ペース・1回60分・10:00～22:00）", 4, ""), ("4回チケット", "VIPコース 4回チケット（1回60分・有効期限1年）", 4, ""),
        ("16回プラン", "ダイエット 16回プラン（週2回ペース・1回60分・食事サポート・有効期限80日）", 16, ""), ("24回プラン", "ダイエット 24回プラン（週2回ペース・1回60分・食事サポート・有効期限80日）", 24, "")):
    p, seg = grab(title); need(seg, "入会金 | 16,500円")
    PL.append({"label": f"{lab} {p:,}円（税込）・入会金16,500円", "count": c, "minutes": 60, "price": p})
need(co, "カウンセリング ＋ 体験トレーニング | 5,500円／60分", "STYLESHOWNでは、振込／現金／カードでお支払いいただけます。", "分割払いをご希望の方はスタッフにお問い合わせください。", "Visa、JCB、American Express、Mastercard、Diners Club、Discoverがご利用できます。")
need(gy, "ウェア・タオル・トレーニンググッズの貸し出しをしております。", "コース料金に含まれるサービスをご紹介。")
out = {"brand": "styleshown", "list_url": B, "common": {"price_src": B + "course/", "plans": PL,
    "plans_memo": "オンライン限定プラン（月4回22,000円ほか）・オンライン食事指導・YouTubeメンバーシップは店舗のパーソナルではないため除外",
    "fee": {"text": "入会金16,500円（税込）（オンラインプランは11,000円）", "prices": [16500]},
    "trial": {"text": "カウンセリング＋体験トレーニング 5,500円／60分（オンライン体験トレーニングは3,300円／40分）。カウンセリングのみは無料／20分", "prices": [5500], "src": B + "course/"}, "trial_src": B + "course/",
    "payment": {"text": "振込／現金／カード（Visa、JCB、American Express、Mastercard、Diners Club、Discover）。分割払いはスタッフに問い合わせ（スピードチェンジ16・16回プランは2分割、24回プランは3分割OK）", "kinds": ["銀行振込", "現金", "クレジットカード", "分割・ローン"], "src": B + "course/"}, "payment_src": B + "course/",
    "rental": {"text": "ウェア・タオル・トレーニンググッズの貸し出し（コース料金に含まれるサービス）。シューズはお預かり", "items": {"ウェア": "あり", "タオル": "あり"}, "src": B + "gym/"}, "rental_src": B + "gym/"},
    "stores": {"/gyms/styleshown/akasaka": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/styleshown.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [(q["label"][:20], q["price"]) for q in PL])
