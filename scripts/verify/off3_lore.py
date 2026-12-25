#!/usr/bin/env python3
"""LORE（/gyms/lore/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：lore.tokyo（1ページのサイト。体験・アクセス・営業時間）
・コース料金は公式サイトに記載なし（体験のみ）。※LORE 自由が丘から 10/17 にコース料金を載せないよう依頼あり（tomomi-2 共有）。公式の値はいつもどおり書き写す
・体験トレーニング＆カウンセリング90分 2,200円。入会金・事務手数料 無料。ウェア・タオル・ミネラルウォーター完備
・最寄駅は「自由が丘駅 徒歩3分／奥沢駅 徒歩7分」（当サイトの九品仏駅・奥沢駅9分とは違う）。土日祝は10:00〜20:30
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://lore.tokyo/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
s = rd("lore_tokyo_.html")
has(s, "¥2,200 | 体験トレーニング & カウンセリング 90分 | 入会金・事務手数料 無料 | ウェア・タオル・ミネラルウォーター完備",
    "東京都世田谷区奥沢5-41-8 | ソルパティオ自由が丘101", "自由が丘駅 徒歩3分 | 奥沢駅 徒歩7分",
    "平日 10:00〜22:30（最終受付21:00） | 土日祝 10:00〜20:30（最終受付19:00）", "Holiday | 不定休")
o = {"src": B, "price_src": B, "trial_src": B,
     "name_memo": "公式は「LORE Personal Training」の1店のみで、店名（自由が丘店）の表記なし",
     "address": "東京都世田谷区奥沢5-41-8 ソルパティオ自由が丘101", "access": "自由が丘駅 徒歩3分／奥沢駅 徒歩7分",
     "hours": "平日 10:00〜22:30（最終受付21:00）／土日祝 10:00〜20:30（最終受付19:00）", "closed": "不定休",
     "plans": None,
     "fee": {"text": "入会金・事務手数料 無料", "prices": [0]},
     "trial": {"text": "体験トレーニング & カウンセリング 90分 2,200円", "prices": [2200], "src": B},
     "payment": None, "payment_src": B,
     "rental": {"text": "ウェア・タオル・ミネラルウォーター完備（料金の記載なし）。シューズの記載なし", "items": {"ウェア": "あり", "タオル": "あり"}, "src": B}}
# plans は None（当サイトのコースは金額なし＝None のため、[] だと redo3 の書式で落ちる）
out = {"brand": "lore", "list_url": B, "common": {"plans_memo": "公式サイトにコース料金の記載なし（体験2,200円のみ）。※LORE 自由が丘から10/17にコース料金を載せないよう依頼あり"}, "stores": {"/gyms/lore/jiyuugaoka": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lore.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("lore ok")
