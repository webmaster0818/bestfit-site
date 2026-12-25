#!/usr/bin/env python3
"""REGNAS（/gyms/regnas/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.regnas-kusatsu.com（Jimdo。トップ・各ページ共通フッターに営業時間・住所、/メニュー-料金/、/店舗案内/、/店舗案内/よくある質問/、/コラボキャンペーン/）
・入会金 30,000円（税込33,000円）、初回のみ事務手数料2,000円（税込2,200円）
・通常回数券（有効期限2ヶ月）月4回38,720円・月8回72,600円・月12回101,640円、ダイエットコース 2ヶ月186,340円・3ヶ月264,000円・6ヶ月501,600円（いずれも税込）。セッション時間の記載なし
・体験トレーニング 60分3,000円（税込3,300円）〜。支払い：PayPay・クレジットカード。レンタルウェア・タオル・シューズ各100円
・営業時間 8:00～22:00（完全予約制）不定休。トップに「草津駅東口から徒歩5分」
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.regnas-kusatsu.com/"
def rd(n): return re.sub(r"(\s*\|\s*)+", " | ", " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n")))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
top = rd("www_regnas-kusatsu_com_.html")
menu = rd("www_regnas-kusatsu_com__E3_83_A1_E3_83_8B_E3_83_A5_E3_83_BC-_E6_96_99_E9_87_91_.html")
shop = rd("www_regnas-kusatsu_com__E5_BA_97_E8_88_97_E6_A1_88_E5_86_85_.html")
faq = rd("www_regnas-kusatsu_com__E5_BA_97_E8_88_97_E6_A1_88_E5_86_85__E3_82_88_E3_81_8F_E3_81_82_E3_82_8B_E8_B3_AA_E5_95_8F_.html")
col = rd("www_regnas-kusatsu_com__E3_82_B3_E3_83_A9_E3_83_9C_E3_82_AD_E3_83_A3_E3_83_B3_E3_83_9A_E3_83_BC_E3_83_B3_.html")
need(top, "営業時間 | 8:00 ～ 22:00 | （完全予約制） | 不定休 | 住所 | 滋賀県草津市大路 | 1-16-8 | ラポート大路 | 3F", "草津駅東口から徒歩5分。")
need(menu, "初回のみ　30,000円（税込33,000円）", "事務手数料2,000円（税込2,200円）", "＜通常回数券＞　※有効期限2ヶ月", "月４回　35,200円（税込38,720円）", "月８回　66,000円（税込72,600円）", "月12回　92,400円（税込101,640円）",
     "2ヶ月コース  169,400円（税込186,340円）", "3ヶ月コース  240,000円（税込264,000円）", "6ヶ月コース  456,000円（税込501,600円）", "＜料金＞60分3,000円（税込3,300円）～")
need(faq, "PayPay | とクレジットカード決済がお選びいただけます。決済日やカードの種類についてはお問い合わせください。")
need(shop, "レンタルウェア・タオル・シューズ | 各100円にて随時貸出を行っております。")
need(col, "①パーソナルトレーニング４回", "②カット＋ヘッドスパ　or　トリートメント", "全部合わせて、29,800円（税込）の特価！", "先着10名様")
M = B + "%E3%83%A1%E3%83%8B%E3%83%A5%E3%83%BC-%E6%96%99%E9%87%91/"
out = {"brand": "regnas", "list_url": B, "common": {"price_src": M,
    "plans": [{"label": "通常回数券 月４回 38,720円（税込）（有効期限2ヶ月）", "count": 4, "minutes": None, "price": 38720},
              {"label": "通常回数券 月８回 72,600円（税込）（有効期限2ヶ月）", "count": 8, "minutes": None, "price": 72600},
              {"label": "通常回数券 月12回 101,640円（税込）（有効期限2ヶ月）", "count": 12, "minutes": None, "price": 101640},
              {"label": "ダイエットコース 2ヶ月コース 186,340円（税込）", "count": None, "minutes": None, "price": 186340},
              {"label": "ダイエットコース 3ヶ月コース 264,000円（税込）", "count": None, "minutes": None, "price": 264000},
              {"label": "ダイエットコース 6ヶ月コース 501,600円（税込）", "count": None, "minutes": None, "price": 501600}],
    "plans_memo": "セッション時間・ダイエットコースの回数の記載なし。セミパーソナル（2〜4名・都度60分）・トレーニングレンタル・整体・ハイパーナイフ・ストレッチは除いた",
    "fee": {"text": "入会金 初回のみ30,000円（税込33,000円）。別途、初回のみ事務手数料2,000円（税込2,200円）", "prices": [33000]},
    "trial": {"text": "体験トレーニング 60分3,000円（税込3,300円）～（カウンセリング付随）", "prices": [3300], "src": M}, "trial_src": M,
    "payment": {"text": "PayPayとクレジットカード決済（カードの種類はお問い合わせ）", "kinds": ["PayPay", "クレジットカード"]}, "payment_src": B + "%E5%BA%97%E8%88%97%E6%A1%88%E5%86%85/%E3%82%88%E3%81%8F%E3%81%82%E3%82%8B%E8%B3%AA%E5%95%8F/",
    "rental": {"text": "レンタルウェア・タオル・シューズ 各100円（P会員は無料）", "items": {"ウェア": "有料", "タオル": "有料", "シューズ": "有料"}}, "rental_src": B + "%E5%BA%97%E8%88%97%E6%A1%88%E5%86%85/",
    "campaign": {"text": "REGNAS×Luu Stella コラボキャンペーン：パーソナルトレーニング4回＋カット＋ヘッドスパ or トリートメントで29,800円（税込）・先着10名", "src": B + "%E3%82%B3%E3%83%A9%E3%83%9C%E3%82%AD%E3%83%A3%E3%83%B3%E3%83%9A%E3%83%BC%E3%83%B3/", "until": None,
                 "memo": "トップの新着情報に「2026.12.2 12月キャンペーン！今年最後の単発レッスン」もあるが内容（金額）の記載なし"}},
    "stores": {"/gyms/regnas/kusatsu": {"src": B + "%E5%BA%97%E8%88%97%E6%A1%88%E5%86%85/", "name": "REGNAS（レグナス）", "address": "滋賀県草津市大路1-16-8 ラポート大路3F",
        "access": "草津駅東口から徒歩5分", "hours": "8:00 ～ 22:00（完全予約制）", "closed": "不定休"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/regnas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
