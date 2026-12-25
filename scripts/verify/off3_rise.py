#!/usr/bin/env python3
"""RISE personal training gym（/gyms/rise/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.rise-personalgym.com（/shop/nakameguro/ 店舗、/course/ コース・料金、トップ）
・短期集中2ヵ月214,600円／3ヵ月298,600円／4ヵ月366,800円（回数の記載なし）、サブスク4回38,412円・8回72,556円・無制限127,500円、回数券 Simple4 39,600円・Active8 74,800円・RISE12 105,600円、
  ペア65,600円、キッズ/学生/アスリートサポート35,200円。トレーニング時間は基本60分
・初回体験コース5,500円、入会金なし（トップ）。レンタル各300円（ウェア、シューズ、タオル）。支払いの記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.rise-personalgym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
sh = rd("www_rise-personalgym_com_shop_nakameguro_.html"); co = rd("www_rise-personalgym_com_course_.html"); top = rd("www_rise-personalgym_com_.html")
need(sh, "RISE personal training gym 中目黒店", "営業時間 | 7:00～23:00", "中目黒駅　正面改札口より徒歩6分 | 池尻大橋駅　徒歩13分", "東京都目黒区東山1-4-13 ASA東山ビル6階")
need(co, "初回体験コース", "￥5,500-", "2ヵ月コース", "￥214,600-", "3ヵ月コース", "￥298,600-", "4ヵ月コース", "￥366,800-", "4回サブスク | ¥38,412-", "8回サブスク | ¥72,556-", "利用無制限サブスク | ¥127,500-",
     "Simple 4 | ￥39,600-", "Active 8 | ￥74,800-", "RISE 12 | ￥105,600-", "ペア | トレーニング | ￥65,600", "アスリート | サポート | ￥35,200", "レンタル（各￥300）もご用意しております。", "トレーニング時間は、基本的に60分となります。")
need(top, "入会金なし")
C = B + "course/"
PL = [{"label": "短期集中2ヵ月コース ￥214,600-（1回 約￥13,400）", "count": None, "minutes": 60, "price": 214600},
      {"label": "短期集中3ヵ月コース ￥298,600-（1回 約￥12,400）", "count": None, "minutes": 60, "price": 298600},
      {"label": "短期集中4ヵ月コース ￥366,800-（1回 約￥11,500）", "count": None, "minutes": 60, "price": 366800},
      {"label": "4回サブスク ¥38,412-（1回 ￥9,602）", "count": 4, "minutes": 60, "price": 38412},
      {"label": "8回サブスク ¥72,556-（1回 ￥9,069）", "count": 8, "minutes": 60, "price": 72556},
      {"label": "利用無制限サブスク ¥127,500-", "count": None, "minutes": 60, "price": 127500},
      {"label": "回数券 Simple 4 ￥39,600-（1回 ￥9,800）", "count": 4, "minutes": 60, "price": 39600},
      {"label": "回数券 Active 8 ￥74,800-（1回 ￥9,350）", "count": 8, "minutes": 60, "price": 74800},
      {"label": "回数券 RISE 12 ￥105,600-（1回 ￥8,800）", "count": 12, "minutes": 60, "price": 105600},
      {"label": "ペアトレーニング ￥65,600", "count": None, "minutes": None, "price": 65600},
      {"label": "キッズ/学生/アスリートサポート ￥35,200", "count": None, "minutes": None, "price": 35200}]
out = {"brand": "rise", "list_url": B, "common": {"price_src": C, "plans": PL,
    "plans_memo": "税込/税別の表記なし。短期集中コースの回数は記載なし（1回あたりの目安のみ）。時間は「トレーニング時間は基本的に60分」の注記による",
    "fee": {"text": "入会金なし", "prices": [0]}, "fee_src": B,
    "trial": {"text": "初回体験コース ￥5,500-", "prices": [5500], "src": C}, "trial_src": C,
    "payment": None, "payment_src": C,
    "rental": {"text": "ウェア、シューズ、タオルなどのレンタル（各￥300）", "items": {"ウェア": "有料", "シューズ": "有料", "タオル": "有料"}}, "rental_src": C},
    "stores": {"/gyms/rise/nakameguro": {"src": B + "shop/nakameguro/", "name": "RISE personal training gym 中目黒店", "address": "東京都目黒区東山1-4-13 ASA東山ビル6階",
        "access": "中目黒駅 正面改札口より徒歩6分／池尻大橋駅 徒歩13分", "hours": "7:00～23:00", "closed": None, "hours_memo": "公式に定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rise.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
