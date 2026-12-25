#!/usr/bin/env python3
"""Rife gym（/gyms/rifegym/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：ryoreha12.com（/access/ 店舗、/price/ 料金、/faq/）
・月額：週1コース48,000円/月（1回60分・月4回）、週2コース88,000円/月（60分・月8回）、プレミアム月2コース（筋トレ+整体）38,000円/月（75分・月2回）。入会金33,000円→当日入会で無料
・都度：筋トレ16,500円（60分）、筋トレ＋整体22,000円（75分）。チケット5枚70,000円・10枚130,000円（60分・有効5ヶ月）
・モニタープラン（約10%オフ）週1 43,000円・週2 79,000円・5枚63,000円・10枚117,000円。出張パーソナル 月会員44,000円（4回・45分）
・初回体験トレーニング60分（カウンセリング込み）5,500円。支払い：クレジットカード、PayPay（FAQ）。ウェアのレンタルあり（FAQ）。営業時間の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://ryoreha12.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
acc = rd("ryoreha12_com_access_.html"); pr = rd("ryoreha12_com_price_.html"); fq = rd("ryoreha12_com_faq_.html")
need(acc, "ジム名 | Rife gym渋谷店", "東京都渋谷区渋谷1-22-1 | グラフィオ渋谷102", "・JR「渋谷駅」 | より徒歩5分", "・東京メトロ「渋谷駅」 | より徒歩3分")
need(pr, "48,000円/月(プロテイン付)", "1ヶ月に4回", "88,000円/月(プロテイン付)", "1ヶ月に8回", "38,000円/月(プロテイン付)", "1回75分です", "1ヶ月に2回パーソナルトレーニング＋整体",
     "33,000円→当日ご入会で無料", "料金(筋トレ) | 16,500円", "料金(筋トレ＋整体) | 22,000円", "5枚チケット | 70,000円", "10枚チケット | 130,000円", "有効期限は購入から5ヶ月",
     "週1コース | 43,000円/月", "週2コース | 79,000円/月", "5枚チケット | 63,000円", "10枚チケット | 117,000円", "44,000円/月(4回分)", "1回の時間は45分です(初回は60分)", "お支払いはクレジットカードによる毎月定期決済となります。")
need(fq, "お支払いはクレジットカード、paypayにてお願いしております。", "初回体験トレーニングはカウンセリング込みで60分行います。料金は5,500円(税込)となります。", "Q. ウェアのレンタルはありますか？ | ございます。")
P = B + "price/"
PL = [{"label": "週1コース 48,000円/月（プロテイン付・1回60分・月4回）", "count": 4, "minutes": 60, "price": 48000},
      {"label": "週2コース 88,000円/月（プロテイン付・1回60分・月8回）", "count": 8, "minutes": 60, "price": 88000},
      {"label": "プレミアム月2コース（筋トレ+整体）38,000円/月（1回75分・月2回）", "count": 2, "minutes": 75, "price": 38000},
      {"label": "都度利用（筋トレ）16,500円（60分）", "count": 1, "minutes": 60, "price": 16500},
      {"label": "都度利用（筋トレ＋整体）22,000円（75分）", "count": 1, "minutes": 75, "price": 22000},
      {"label": "5枚チケット 70,000円（1回60分・有効期限5ヶ月）", "count": 5, "minutes": 60, "price": 70000},
      {"label": "10枚チケット 130,000円（1回60分・有効期限5ヶ月）", "count": 10, "minutes": 60, "price": 130000},
      {"label": "モニタープラン 週1コース 43,000円/月", "count": 4, "minutes": 60, "price": 43000},
      {"label": "モニタープラン 週2コース 79,000円/月", "count": 8, "minutes": 60, "price": 79000},
      {"label": "モニタープラン 5枚チケット 63,000円", "count": 5, "minutes": 60, "price": 63000},
      {"label": "モニタープラン 10枚チケット 117,000円", "count": 10, "minutes": 60, "price": 117000},
      {"label": "出張パーソナルトレーニング 月会員 44,000円/月（4回分・1回45分、初回60分）", "count": 4, "minutes": 45, "price": 44000}]
out = {"brand": "rifegym", "list_url": B + "access/", "common": {"price_src": P, "plans": PL, "plans_memo": "価格は税込み（公式の注記）。食事管理・パーソナルストレッチ・法人は除いた",
    "fee": {"text": "入会金33,000円→当日ご入会で無料（月額プラン）", "prices": [33000, 0]},
    "trial": {"text": "初回体験トレーニング（カウンセリング込み60分）5,500円（税込）", "prices": [5500], "src": B + "faq/"}, "trial_src": B + "faq/",
    "payment": {"text": "クレジットカード、PayPay（その他はご相談）。月額は毎月定期のクレジットカード決済、都度・チケットはクレジットカード・その他電子決済", "kinds": ["クレジットカード", "PayPay"]}, "payment_src": B + "faq/",
    "rental": {"text": "ウェアのレンタルあり（料金の記載なし）", "items": {"ウェア": "あり"}}, "rental_src": B + "faq/"},
    "stores": {"/gyms/rifegym/yoyogi": {"src": B + "access/", "name": "Rife gym渋谷店", "address": "東京都渋谷区渋谷1-22-1 グラフィオ渋谷102",
        "access": "JR「渋谷駅」より徒歩5分／東京メトロ「渋谷駅」より徒歩3分", "hours": None, "closed": None, "hours_memo": "公式に営業時間・定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rifegym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
