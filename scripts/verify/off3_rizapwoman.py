#!/usr/bin/env python3
"""ライザップ銀座(女性専用)店（/gyms/rizapwoman/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.rizap.jp/studios/studio143（店舗ページ）、/plan（料金）、/guide/payment（支払い）、/guide/flow（無料カウンセリング）
規約：rizap.co.jp/term は著作物の無断複製不可 → 事実（店名・住所・時間・金額）だけ記録（rizap.py と同じ扱い）。robots.txt は許可
・BASICプラン 16回327,800円〜96回1,966,800円（税込・料金表）、PRIMEプラン 月8回77,000円（登録料440,000円）。1回50分（/guide/payment のシェイプアッププログラム例「1回50分×16回／2ヶ月」）
・入会金 50,000円（税込55,000円）。体験トレーニングの記載なし（無料カウンセリング）
・支払い：一括＝銀行振込（前払い）・Jデビットカード／分割（最大60回）＝口座引落とし・Jデビットカード。クレジットカードは物販・トレーニングオプション（1回）のみ
・料金に含まれるもの：トレーニングウェア・タオル貸出（/guide/payment）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.rizap.jp"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
st = rd("www_rizap_jp_studios_studio143.html"); pl = rd("www_rizap_jp_plan.html"); pay = rd("www_rizap_jp_guide_payment.html")
need(st, "ライザップ銀座(女性専用)店", "東京都中央区銀座6-13-6 ヒューリック銀座ウォールビル2階", "営業時間 | 7:00～23:00", "最寄駅 | 銀座駅 徒歩5分 | 東京メトロ日比谷線 東銀座駅 徒歩4分")
BASIC = [(16, 327800), (24, 491700), (32, 655600), (40, 819500), (48, 983400), (56, 1147300), (64, 1311200), (72, 1475100), (80, 1639000), (88, 1802900), (96, 1966800)]
need(pl, "BASICプラン料金(税込) | " + " | ".join(f"{p:,}円" for c, p in BASIC), " | ".join(f"{c}回" for c, p in BASIC), "入会金 50,000円（税込55,000円）", "PRIMEプラン月8回77,000円", "400,000円（税込440,000円）")
need(pay, "(1回50分×16回／2ヶ月)", "銀行お振込み (前払い)", "Jデビットカードをご使用いただくことが可能です。", "※クレジットカード払いは、物販・トレーニングオプション（1回）のお支払いのみご利用いただけます。",
     "最大60回払い", "口座引落とし", "トレーニングウェア・タオル貸出")
P = B + "/plan"; PAY = B + "/guide/payment"
PL = [{"label": f"BASICプラン {c}回 {p:,}円（税込）（1回50分）", "count": c, "minutes": 50, "price": p} for c, p in BASIC]
PL.append({"label": "PRIMEプラン 月8回 77,000円（税込）/月（別途PRIMEプラン登録料440,000円（税込））", "count": 8, "minutes": None, "price": 77000})
out = {"brand": "rizapwoman", "list_url": B + "/studios", "common": {"price_src": P, "plans": PL,
    "plans_memo": "1回50分は /guide/payment の例（1回50分×16回／2ヶ月）による。PRIMEプランの1回の時間は料金ページに記載なし",
    "fee": {"text": "入会金 50,000円（税込55,000円）。PRIMEプランは別途登録料400,000円（税込440,000円）", "prices": [55000]},
    "trial": None, "trial_src": B + "/guide/flow", "trial_memo": "体験トレーニングの記載なし（無料カウンセリングのみ）",
    "payment": {"text": "一括：銀行お振込み（前払い）・Jデビットカード／分割（最大60回）：口座引落とし・Jデビットカード。クレジットカードは物販・トレーニングオプション（1回）のみ", "kinds": ["銀行振込", "デビットカード", "口座振替", "分割・ローン"]}, "payment_src": PAY,
    "rental": {"text": "料金に含まれるもの：トレーニングウェア・タオル貸出（シューズの記載なし・シューズ保管対応）", "items": {"ウェア": "無料", "タオル": "無料"}}, "rental_src": PAY},
    "stores": {"/gyms/rizapwoman/ginza": {"src": B + "/studios/studio143", "name": "ライザップ銀座(女性専用)店", "address": "東京都中央区銀座6-13-6 ヒューリック銀座ウォールビル2階",
        "access": "銀座駅 徒歩5分／東京メトロ日比谷線 東銀座駅 徒歩4分", "hours": "7:00～23:00", "closed": None, "hours_memo": "店舗ページに定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rizapwoman.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
