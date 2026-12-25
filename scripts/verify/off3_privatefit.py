#!/usr/bin/env python3
"""Private Fit（/gyms/privatefit/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：raisepg.com（トップ・フッターに住所、/overview/ 料金プラン、/terms_of_servise/ 利用規約に営業時間・支払い）
・プレミア会員 16,500円/月（セミパーソナル＝通常パーソナル同等が無料で通い放題）。デイ会員・ナイト会員 6,600円は「無料セミパーソナルはご利用いただけません」（施設利用のみ）→ plans に入れない
・ウエディングプラン 3ヵ月55,000円／6ヶ月99,000円（セミパーソナル・食事指導付き）、ペア割 3ヵ月99,000円／6ヶ月188,000円
・登録手数料/年会費 無料。セミパーソナル無料体験(60分)。支払い：口座振替・クレジットカード（規約）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://raisepg.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
top = rd("raisepg_com_.html"); ov = rd("raisepg_com_overview_.html"); tm = rd("raisepg_com_terms_of_servise_.html")
need(top, "高松市松縄町1003-7 レインボータウン2階")
need(ov, "プレミア会員", "16,500円（税込）", "デイ会員", "6,600円（税込）", "無料セミパーソナルはご利用いただけません", "3ヵ月コース", "55,000円（税込）", "6ヶ月コース", "99,000円（税込）",
     "ペア割りでもっとお得(ウエディングプラン)", "188,000円（税込）", "登録手数料/年会費", "無料", "セミパーソナル無料体験(60分)", "月曜日～土曜日・祝日　9：00～23：00", "日曜日　　　　　　　　9：00～18：00")
need(tm, "決済方法は口座振替及びクレジットカードがご選択いただけます")
out = {"brand": "privatefit", "list_url": B, "common": {"price_src": B + "overview/",
    "plans": [{"label": "プレミア会員 16,500円（税込）/月（オールタイム・無料セミパーソナルトレーニング通い放題）", "count": None, "minutes": None, "price": 16500},
              {"label": "ウエディングプラン 3ヵ月コース 55,000円（税込）（セミパーソナル、食事指導付き）", "count": None, "minutes": None, "price": 55000},
              {"label": "ウエディングプラン 6ヶ月コース 99,000円（税込）（セミパーソナル、食事指導付き）", "count": None, "minutes": None, "price": 99000},
              {"label": "ウエディングプラン ペア割 3ヵ月コース 99,000円（税込）", "count": None, "minutes": None, "price": 99000},
              {"label": "ウエディングプラン ペア割 6ヶ月コース 188,000円（税込）", "count": None, "minutes": None, "price": 188000}],
    "plans_memo": "デイ会員・ナイト会員（各6,600円・無料セミパーソナルなし＝施設利用のみ）と法人プランは除いた。公式に都度払いのパーソナル料金（当サイトの5,500円／3,300円）の記載なし",
    "fee": {"text": "登録手数料/年会費 無料", "prices": [0]},
    "trial": {"text": "セミパーソナル無料体験(60分)", "prices": [0], "src": B + "overview/"}, "trial_src": B + "overview/",
    "payment": {"text": "月会費：弊社の発行するサイトにてオンライン決済。決済方法は口座振替及びクレジットカード（カード名の記載なし）", "kinds": ["口座振替", "クレジットカード"]}, "payment_src": B + "terms_of_servise/",
    "rental": None, "rental_src": B + "equipment/"},
    "stores": {"/gyms/privatefit/takamatsu": {"src": B, "name": "Private Fit（プライベートフィット）", "address": "高松市松縄町1003-7 レインボータウン2階",
        "access": None, "hours": "月曜日～土曜日・祝日 9：00～23：00／日曜日 9：00～18：00", "closed": None,
        "address_memo": "公式は「レインボータウン2階」。当サイトの「2F-C」の区画記号は公式に無い", "access_memo": "公式に最寄駅・徒歩分数の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/privatefit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
