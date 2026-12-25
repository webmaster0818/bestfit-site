#!/usr/bin/env python3
"""MIZUKAMI GYM（/gyms/mizukamigym/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：mizukamigym.com（1ページ。料金・体験案内、フッターの店舗情報）
・体験コース5,000円（お一人様1回限り）。入会金（初期事務管理費）33,000円。ダイエットコース16回197,600、パーソナルコース8回82,800、産後リカバリーコース8回72,000~（1回50分・税込）
・ジュニアアスリート向けプラン（入会金16,500・単発8,000〜32回240,000）は子ども向けのため除外
・営業時間11:00-21:00・定休日 日曜日、祝日。最寄駅・支払い方法・レンタルの記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://mizukamigym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
s = rd("mizukamigym_com_.html")
has(s, "店舗名：MIZUKAMI GYM | 住所：〒918-8108 福井県福井市大島町1-102 アールレジデンス舞屋1F", "営業時間：11:00-21:00 | 定休日：日曜日、祝日",
    "※お一人様1回限り | 5,000 | 円 | ADMISSION FEE | 入会金 | 初期事務管理費 | 33,000 | 円", "パーソナルトレーニング 16回", "197,600 | 円",
    "パーソナルトレーニング8回 | ＋サプリメント込", "82,800 | 円", "パーソナルトレーニング８回 | ＋食事指導（要相談）", "72,000~ | 円",
    "※1回のパーソナルトレーニングは50分です。 | ※表示はすべて税込価格です。")
o = {"src": B, "price_src": B + "#price", "trial_src": B + "#price",
     "name_memo": "公式は「MIZUKAMI GYM」の1店のみで、店名（舞屋店）の表記なし",
     "address": "福井県福井市大島町1-102 アールレジデンス舞屋1F", "access": "", "access_memo": "公式に最寄駅の記載なし",
     "hours": "11:00-21:00", "closed": "日曜日、祝日",
     "plans": [{"label": "ダイエットコース パーソナルトレーニング16回＋食事指導＋生活習慣指導＋LINEサポート＋サプリメント込 197,600円（税込）", "count": 16, "minutes": 50, "price": 197600},
               {"label": "パーソナルコース パーソナルトレーニング8回＋サプリメント込 82,800円（税込）", "count": 8, "minutes": 50, "price": 82800},
               {"label": "産後リカバリーコース パーソナルトレーニング8回＋食事指導（要相談）＋生活習慣指導（要相談）＋LINEサポート 72,000円~（税込）", "count": 8, "minutes": 50, "price": 72000}],
     "fee": {"text": "入会金（初期事務管理費）33,000円（税込）", "prices": [33000]},
     "trial": {"text": "体験コース（カウンセリング＆パーソナルトレーニング数種目）5,000円（お一人様1回限り）", "prices": [5000], "src": B + "#price"},
     "payment": None, "payment_src": B, "rental": None, "rental_src": B}
out = {"brand": "mizukamigym", "list_url": B, "common": {}, "stores": {"/gyms/mizukamigym/fukui": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/mizukamigym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("mizukamigym ok")
