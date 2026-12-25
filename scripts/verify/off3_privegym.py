#!/usr/bin/env python3
"""PRIVE GYM（/gyms/privegym/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：prive-gym.com（トップ：月額コース・特典・アクセス、/price/ 料金表）。/access/ はスタッフ紹介ページ（店舗情報はトップのACCESS欄）
・/price/：パーソナルトレーニング 通常 ブロンズ19,540円/月（2回）・シルバー38,000円（4回）・ゴールド55,132円（6回）・プラチナ71,000円（8回）、初月(25%OFF) 14,655／28,500／41,350／53,250円
  トレーニング＋整体 通常 メンテナンス28,500円（2回＋整体1回）・コンディショニング44,000円（4回）・パフォーマンス61,132円（6回）・トータルケア77,000円（8回）、初月 25,540／33,000／45,850／57,750円
・トップの月額コース欄は初月25%OFFの金額を「月額」として表示（※初月のみ25％OFF）。トレーニング＋整体はトップと /price/ で金額の対応がずれる → memo
・入会金0円（入会者全員特典：入会金無料・初月25%オフ）。税込／税別・1回の時間・体験料金・支払い方法の記載なし
・営業時間 平日：7:00~23:00／土日：7:00~23:00、定休日：なし。立川駅徒歩5分
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://prive-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
top = rd("prive-gym_com_.html"); pr = rd("prive-gym_com_price_.html")
need(pr, "ブロンズ | シルバー | ゴールド | プラチナ", "14,655 | 円 | 28,500 | 円 | 41,350 | 円 | 53,250 | 円 | 19,540 | 円/月 | 38,000 | 円/月 | 55,132 | 円/月 | 71,000 | 円/月 | 2 | 回/月 | 4 | 回/月 | 6 | 回/月 | 8 | 回/月",
     "メンテナンス | コンディショニング | パフォーマンス | トータルケア", "25,540 | 円 | 33,000 | 円 | 45,850 | 円 | 57,750 | 円 | 28,500 | 円/月 | 44,000 | 円/月 | 61,132 | 円/月 | 77,000 | 円/月", "初月(25%OFF) | 通常")
need(top, "ブロンズ | 月 | 2 | 回 | 入会金 | 0 | 円 | 月額 | 14,655 | 円", "※初月のみ25％OFF", "特典 | 01 | 入会金 | 無料！ | 特典 | 02 | 初月 | 25%オフ！", "トレーニングウェアや水など、必要なものはPRIVE GYMで用意。",
     "東京都立川市錦町1丁目4-28 NK第1ビル4F", "最寄駅：立川駅徒歩5分", "平日：7:00~23:00 | 土日：7:00~23:00 | 定休日：なし")
P = B + "price/"
PL = [{"label": f"パーソナルトレーニング {n} {p:,}円/月（{c}回/月）", "count": c, "minutes": None, "price": p} for n, c, p in (("ブロンズ", 2, 19540), ("シルバー", 4, 38000), ("ゴールド", 6, 55132), ("プラチナ", 8, 71000))]
PL += [{"label": f"トレーニング＋整体 {n} {p:,}円/月（パーソナルトレーニング{c}回/月＋整体1回/月）", "count": c, "minutes": None, "price": p} for n, c, p in (("メンテナンス", 2, 28500), ("コンディショニング", 4, 44000), ("パフォーマンス", 6, 61132), ("トータルケア", 8, 77000))]
out = {"brand": "privegym", "list_url": B, "common": {"price_src": P, "plans": PL,
    "plans_memo": "金額は /price/ の「通常」。税込／税別・1回の時間の記載なし。トップの月額コース欄はパーソナル14,655／28,500／41,350／53,250円（＝/price/ の初月25%OFF）、トレーニング＋整体28,500／33,000／45,850／57,750円（/price/ の通常・初月と対応がずれる）",
    "fee": {"text": "入会金0円（入会者全員特典：入会金無料）", "prices": [0]},
    "trial": None, "trial_src": B, "trial_memo": "体験の料金の記載なし（お客様の体験談に「無料体験」の語があるのみ）",
    "payment": None, "payment_src": B,
    "rental": {"text": "トレーニングウェアや水など、必要なものはPRIVE GYMで用意（料金の記載なし）", "items": {"ウェア": "あり"}}, "rental_src": B,
    "campaign": {"text": "入会者全員特典：入会金無料・初月25%オフ（パーソナル 初月 ブロンズ14,655円／シルバー28,500円／ゴールド41,350円／プラチナ53,250円）", "src": P, "until": None}},
    "stores": {"/gyms/privegym/tachikawa": {"src": B, "name": "PRIVE GYM", "address": "東京都立川市錦町1丁目4-28 NK第1ビル4F", "access": "立川駅徒歩5分",
        "hours": "平日：7:00~23:00／土日：7:00~23:00", "closed": "なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/privegym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
