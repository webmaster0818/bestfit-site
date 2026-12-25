#!/usr/bin/env python3
"""RinoRise（/gyms/rinorise/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.rino-rise.com（トップ・共通フッターの営業情報、/price/ コース・料金、/faq/）
・ダイエット16万円（50分×16回）、筋肉UP27万円（60分×24回）、ブライダル18万円（60分×16回）、健康維持9万円（50分×8回）、高齢者5万円（30分×8回）（税込）
・体験トレーニング30分3,000円（カウンセリング込み・当日入会でキャッシュバック）。入会金の記載なし
・入会特典：トレーニングウェア・スポーツタオル・バスタオル等ご自由に。支払い：現金・クレジットカード・PayPay・銀行振込（FAQ）
・営業時間 9:00〜23:00（最終受付22:00）※コースによって営業時間が異なる。トップに「戸部駅から徒歩6分！」
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.rino-rise.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
top = rd("www_rino-rise_com_.html"); pr = rd("www_rino-rise_com_price_.html"); fq = rd("www_rino-rise_com_faq_.html")
need(top, "戸部駅から徒歩6分！", "〒220-0045 | 神奈川県横浜市⻄区伊勢町 | 3-133-32 Isecho Nest 1F", "9:00〜23:00（最終受付：22:00）", "※コースによって営業時間が異なります。")
need(pr, "週1〜2回 ／ 50分 ／ 合計16回 ／ | 16万円（税込）", "週2〜3回 ／ 60分 ／ 合計24回 ／ | 27万円（税込）", "週2回 ／ 60分 ／ 合計16回 ／ | 18万円（税込）", "週1回 ／ 50分 ／ 合計8回 ／ | 9万円（税込）",
     "週1回 ／ 30分 ／ 合計8回 ／ | 5万円（税込）", "体験トレーニング30分3000円（カウンセリング込み）", "当日のご入会者様に限り、", "体験費用をキャッシュバック", "トレーニングウェア・スポーツタオル・バスタオル・")
need(fq, "現⾦、クレジットカード払い、PayPay、銀⾏振込がございます。")
P = B + "price/"
PL = [{"label": "ダイエットコース 16万円（税込）（週1〜2回／50分／合計16回）", "count": 16, "minutes": 50, "price": 160000},
      {"label": "筋⾁UPコース 27万円（税込）（週2〜3回／60分／合計24回）", "count": 24, "minutes": 60, "price": 270000},
      {"label": "ブライダルコース 18万円（税込）（週2回／60分／合計16回）", "count": 16, "minutes": 60, "price": 180000},
      {"label": "健康維持コース 9万円（税込）（週1回／50分／合計8回）", "count": 8, "minutes": 50, "price": 90000},
      {"label": "⾼齢者コース 5万円（税込）（週1回／30分／合計8回）", "count": 8, "minutes": 30, "price": 50000}]
out = {"brand": "rinorise", "list_url": B, "common": {"price_src": P, "plans": PL, "plans_memo": "ボディメンテナンスコース（ストレッチ・マッサージ1回5,000円）・LINEお食事サポートは除いた",
    "fee": None, "fee_memo": "公式に入会金の記載なし（ご継続割引：更新の際1万円OFF）",
    "trial": {"text": "体験トレーニング30分3,000円（カウンセリング込み）。当日のご入会者様に限り体験費用をキャッシュバック", "prices": [3000, 0], "src": P}, "trial_src": P,
    "payment": {"text": "現金、クレジットカード払い、PayPay、銀行振込（カード名の記載なし）", "kinds": ["現金", "クレジットカード", "PayPay", "銀行振込"]}, "payment_src": B + "faq/",
    "rental": {"text": "入会特典：トレーニングウェア・スポーツタオル・バスタオル・アミノ酸ドリンク・天然水がご自由にご利用OK（体験もウェア、タオル付き）", "items": {"ウェア": "無料", "タオル": "無料"}}, "rental_src": P},
    "stores": {"/gyms/rinorise/yokohama": {"src": B, "name": "RinoRise", "address": "神奈川県横浜市西区伊勢町3-133-32 Isecho Nest 1F", "access": "戸部駅から徒歩6分",
        "hours": "9:00〜23:00（最終受付：22:00）※コースによって営業時間が異なります。", "closed": None, "hours_memo": "公式に定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rinorise.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
