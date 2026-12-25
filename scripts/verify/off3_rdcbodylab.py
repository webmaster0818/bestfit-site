#!/usr/bin/env python3
"""RDC BODY LAB（/gyms/rdcbodylab/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：bodylab.rdc-run.com（トップ下部に大分店・目黒店の店舗情報、/pages/feestructure 料金プラン、/pages/counseling）
・コースプラン：スーパークイック88,000円（8回/1ヶ月）・クイック171,600円（16回/2ヶ月）・スタンダード250,800円（24回/3ヶ月）・スペシャルボディメイク325,600円（32回/4ヶ月）
・月会員プラン：トライ19,800円（2回/月）・ベーシック37,400円（4回/月）・レギュラー70,400円（8回/月）。セッション時間は料金表に無い（「未来を変える60分」の標語のみ）→ minutes None
・入会金 20,000円(税込22,000円)、スタートキャンペーン「今なら入会金無料！」。体験トレーニングの記載なし（60分の無料カウンセリングのみ）
・支払い：コースは一括と分割、月会員はクレジットカードのみ。ウェア・シューズの無料貸出
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://bodylab.rdc-run.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    s = re.sub(r"(\s*\|\s*)+", " | ", s)
    for x in xs: assert x in s, x
top = rd("bodylab_rdc-run_com_.html"); fee = rd("bodylab_rdc-run_com_pages_feestructure.html")
need(top, "目黒店 | 〒153-0063 | 東京都目黒区目黒1-6-17 | Daiwa目黒スクエア B1", "平日：6時40分〜22時00分 | 休日：8時40分〜19時00分 | 定休日：火曜日", "スタートキャンペーン！ | 入会金 | 20,000 | 円 | (税込 | 22,000 | 円) | 今なら | 入会金無料！",
     "ウェア・シューズの無料貸出", "分割払いがございます")
need(fee, "スーパークイックコース", "88,000 | 円(税込) | 8 | 回 | / | 1 | ヶ月", "171,600 | 円(税込) | 16 | 回 | / | 2", "250,800 | 円(税込) | 24 | 回 | / | 3", "325,600 | 円(税込) | 32 | 回 | / | 4",
     "トライ", "19,800 | 円(税込) | 2 | 回/月", "ベーシック", "37,400 | 円(税込) | 4 | 回/月", "レギュラー", "70,400 | 円(税込) | 8 | 回/月",
     "お支払いは一括と分割がございます。会費とは別に入会金が発生します。", "お支払いはクレジットカードのみとなり、毎月1日に決済となります。")
F = B + "pages/feestructure"
out = {"brand": "rdcbodylab", "list_url": B, "common": {"price_src": F,
    "plans": [{"label": "スーパークイックコース 総額88,000円（税込）（8回/1ヶ月・有効期限50日）", "count": 8, "minutes": None, "price": 88000},
              {"label": "クイックコース 総額171,600円（税込）（16回/2ヶ月・有効期限90日）", "count": 16, "minutes": None, "price": 171600},
              {"label": "スタンダードコース 総額250,800円（税込）（24回/3ヶ月・有効期限120日）", "count": 24, "minutes": None, "price": 250800},
              {"label": "スペシャルボディメイクコース 総額325,600円（税込）（32回/4ヶ月・有効期限150日）", "count": 32, "minutes": None, "price": 325600},
              {"label": "月会員プラン トライ 19,800円（税込）（2回/月）", "count": 2, "minutes": None, "price": 19800},
              {"label": "月会員プラン ベーシック 37,400円（税込）（4回/月）", "count": 4, "minutes": None, "price": 37400},
              {"label": "月会員プラン レギュラー 月額70,400円（税込）（8回/月）", "count": 8, "minutes": None, "price": 70400}],
    "plans_memo": "料金表にセッション時間の記載なし（サイトの標語「未来を変える60分」「CHANGE YOUR LIFE in 60min」のみ）。ボディケアの都度・月会員プランは除いた。スタンダード・スペシャル・ベーシック・レギュラーには[キャンペーン特典]トレーニング回数1〜2回追加付与",
    "fee": {"text": "入会金 20,000円（税込22,000円）。スタートキャンペーンで今なら入会金無料", "prices": [22000, 0]},
    "trial": None, "trial_src": B + "pages/counseling", "trial_memo": "体験トレーニングの記載なし（トレーニングは60分の無料カウンセリングのみ）",
    "payment": {"text": "コースプラン：一括と分割。月会員プラン：クレジットカードのみ（毎月1日決済）。カード名の記載なし", "kinds": ["クレジットカード", "分割・ローン"]}, "payment_src": F,
    "rental": {"text": "ウェア・シューズの無料貸出（レンタルウェア・シューズ・ミネラルウォーター無料）", "items": {"ウェア": "無料", "シューズ": "無料"}}, "rental_src": B,
    "campaign": {"text": "スタートキャンペーン：今なら入会金無料（通常22,000円）。コースプラン・月会員プランはトレーニング回数追加付与", "src": B, "until": None}},
    "stores": {"/gyms/rdcbodylab/meguro": {"src": B, "name": "RDC BODY LAB 目黒店", "address": "東京都目黒区目黒1-6-17 Daiwa目黒スクエア B1", "access": None,
        "hours": "平日：6時40分〜22時00分／休日：8時40分〜19時00分", "closed": "火曜日", "access_memo": "公式に最寄駅・徒歩分数の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rdcbodylab.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
