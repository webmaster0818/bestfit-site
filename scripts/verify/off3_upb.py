#!/usr/bin/env python3
"""アップビー（/gyms/upb/kuki）の公式の値を書き写す（区分③やり直し・batch5）。
公式：up-b.jp/personal/（パーソナルジムのページ：料金表・お試し体験・スタジオアクセス）
・入会金（「入会金0円、カード発行手数料1,100円」）と支払いの記載はFAQの折りたたみ（display:none）内のみ → 採らない
・ヨガ・ピラティス・ストレッチ・水素吸入・サウナは除く
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://up-b.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
s = rd("up-b_jp_personal_.html")
o = {"src": B + "personal/"}
o["name"] = re.search(r"スタジオアクセス \| (.+?) \|", s).group(1)
h = re.search(r"営業時間 \| (月〜金[^|]+) \| (土日祝[^|]+) \|", s); o["hours"] = h.group(1) + " " + h.group(2)
o["hours_memo"] = "電話受付の時間（全曜日共通10:00～20:00）"
o["closed"] = re.search(r"定休日 \| (.+?) \|", s).group(1)
o["address"] = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \|", s).group(1)
a = re.search(r"アクセス \| (東武伊勢崎線・宇都宮線) \| (久喜駅\s*徒歩\d+分)", s); o["access"] = a.group(1) + " " + re.sub(r"\s+", " ", a.group(2))
PL = []
def blk(start, end): i = s.find(start); return s[i:s.find(end, i)]
for title, lab, end in (("【基本プラン】スタンダード", "スタンダード（週2回×45分）", "月8回コースをご検討中の方へ"), ("ペアトレーニング | 週２回×４５分", "ペアトレーニング（ふたりペア・週2回×45分）", "お試しペア体験"), ("デイタイム（平日１２時～１７時限定", "デイタイム（平日12時～17時限定・先着限定5名・45分）", "※料金、コース")):
    for mo, c, p in re.findall(r"(\d)ヶ月コース（(\d+)回） \| 月額 \| ([\d,]+)円 \| \(税込\)", blk(title, end)):
        PL.append({"label": f"{lab} {mo}ヶ月コース（{c}回）{p}円（税込）", "count": int(c), "minutes": 45, "price": int(p.replace(",", ""))})
need(s, "めぐるポイント会員（40P） | 40,700円 | ジムだけなら：パーソナル45分×8回＝40P")
PL.append({"label": "めぐるポイント会員（40P）40,700円（パーソナル45分×8回＝40P／30Pプラン29,700円＋10Pプラン11,000円）", "count": 8, "minutes": 45, "price": 40700})
need(s, "４５分　３,３００円（税込） | （カウンセリング15分＋トレーニング30分）", "お試しペア体験（１回） | 13,200円 | (税込)　　おひとり様あたり 6,600円")
out = {"brand": "upb", "list_url": B, "common": {"price_src": B + "personal/", "plans": PL,
    "fee": None, "fee_memo": "入会金はFAQの折りたたみ（非表示要素）内にのみ記載（入会金0円・カード発行手数料1,100円）のため採らない",
    "trial": {"text": "お試しパーソナルトレーニング 45分 3,300円（税込）（カウンセリング15分＋トレーニング30分）。お試しペア体験13,200円（おひとり様あたり6,600円）", "prices": [3300], "src": B + "personal/"}, "trial_src": B + "personal/",
    "payment": None, "payment_src": B + "personal/", "payment_memo": "支払い方法の記載はFAQの折りたたみ（非表示要素）内のみ",
    "rental": None, "rental_src": B + "personal/", "rental_memo": "シューズ無料預かり（パーソナルトレーニング会員様）の記載のみ。ウェア・タオルのレンタルの記載なし"},
    "stores": {"/gyms/upb/kuki": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/upb.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [(q["label"], q["price"]) for q in PL])
