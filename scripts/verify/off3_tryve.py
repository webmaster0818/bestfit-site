#!/usr/bin/env python3
"""TRYVE（/gyms/tryve/*）の公式の値を書き写す（区分③やり直し）。
公式：tryve.co.jp。トップの「店舗情報」（営業時間・住所・アクセス）と ACCESS 欄（営業時間：8～23時（不定休））、FAQ（支払い・レンタル）、
/course_price5/（入会金33,000円。プラン料金は画像のみ）、/free_counseling/（60分初回体験 ￥3,300（税込）、15分無料相談 ￥0）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://tryve.co.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("tryve_co_jp_.html"); cp = rd("tryve_co_jp_course_price5_.html"); fc = rd("tryve_co_jp_free_counseling_.html")
assert "入会金　33,000円 | 表示価格はすべて税込" in cp and not re.search(r"\d[\d,]*円", cp.replace("33,000円", ""))
assert "60分初回体験 | ￥3,300 | （税込）" in fc and "15分無料相談 | ￥0" in fc
assert "(現金、クレジットカード、口座分割)" in top and "(レンタルウェア、ソックス、ミネラルウォーター、タオル、ボディシート)" in top
assert top.count("営業時間：8～23時（不定休）") == 2
out = {"brand": "tryve", "list_url": B, "common": {"price_src": B + "course_price5/", "plans": [],
    "plans_unlisted": "公式の料金ページ（/course_price5/）のプラン料金は画像（月額プラン.jpg）のみで、画面の文字は「入会金 33,000円」「チケットプラン、60分・90分のトレーニング 食事管理付き16回コースもご用意…初回カウンセリング時にご案内」のみ",
    "fee": {"text": "入会金 33,000円（表示価格はすべて税込）", "prices": [33000]},
    "trial": {"text": "【初回限定】60分初回体験 ￥3,300（税込）。15分無料相談 ￥0", "prices": [3300], "src": B + "free_counseling/", "memo": "予約フォームの説明に「※仙台定禅寺通本店/60分コースのみ対応」「※代表の横山のみ初回体験の指名料が5,500円」とある（どの項目にかかる注記かは画面の文字だけでは読み切れない）"}, "trial_src": B + "free_counseling/",
    "payment": {"text": "現金、クレジットカード、口座分割（よくある質問）", "kinds": ["現金", "クレジットカード", "分割・ローン"]}, "payment_src": B,
    "rental": {"text": "無料アメニティ：レンタルウェア、ソックス、ミネラルウォーター、タオル、ボディシート。シューズは持参（ご入会後は専用シューズロッカー）", "items": {"ウェア": "無料", "タオル": "無料"}}},
    "stores": {}}
info = top[top.find("店舗情報 | トライヴ定禅寺通店"):]
for p, nm in (("/gyms/tryve/jozenji", "トライヴ定禅寺通店"), ("/gyms/tryve/yamagata", "トライヴ山形駅前店")):
    m = re.search(nm + r" \| 営業時間　(.+?) \| 住所　(.+?) \| アクセス　(.+?) \|", info)
    hr, ad, ac = m.groups()
    out["stores"][p] = {"src": B, "name": nm, "address": ad, "access": ac.replace(" ・", "／"), "hours": hr, "closed": "不定休",
        "hours_memo": "トップの店舗情報は「営業時間 08：00〜23:00」、ACCESS欄は「営業時間：8～23時（不定休）」"}
out["stores"]["/gyms/tryve/jozenji"]["name_memo"] = "公式の表記は「トライヴ定禅寺通店」（店舗情報）／「TRYVE 仙台定禅寺通本店」（ACCESS欄）。FAQ「店舗はいくつありますか？」は「2店舗ございます。(仙台駅前店、定禅寺本店)」と山形駅前店を挙げていない"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/tryve.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"))
