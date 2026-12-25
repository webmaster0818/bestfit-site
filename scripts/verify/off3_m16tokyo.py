#!/usr/bin/env python3
"""M16 TOKYO（/gyms/m16tokyo/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：m16muaythaistyle.com/lp/（1ページのLP）。**文字はすべて画像**で、画面の文字（text()）は title のみ。
以下は画像を目視で書き写した値（2026-12-25）。画像ファイル：images/sp/menu_img.png（PC版 images/pc/menu_img.png は 404 で表示されない）、
images/pc/campaign_img.png、images/pc/access_txt01.jpg、images/pc/access_txt02.jpg
・TRIAL（初回限定）50分 ¥5,000（カウンセリング時間を含む）。VISITOR 30分 ¥5,500、5ticket ¥25,000（tax incl.）。入会金・初期費用等なし、都度払い
・CAMPAIGN「おかげさまで8周年 特別キャンペーン価格」5回コース 30分×5回 ¥25,000、体験した日に5回コース購入なら体験料無料
・住所「東京都北区岸町1-2-10 岸町ビル4階」、営業時間 8:00～22:00、JR京浜東北線【王子駅】北口より徒歩1分／東京メトロ南北線【王子駅】3番出口より徒歩1分／都電荒川線【王子駅前】北口より徒歩3分
・PC版の menu 画像の alt は「VISITOR 50分 ￥13,000」で、表示される SP 画像（30分 ¥5,500）と食い違う（PC画像は404で画面に出ない）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://m16muaythaistyle.com/lp/"
h = open(os.path.join(SRC, "pages", "m16muaythaistyle_com_lp_.html"), encoding="utf-8", errors="ignore").read()
t = text(h)
assert t.strip() == "M16 TOKYO｜完全個室 プライベートジム", t  # 画面の文字は title のみ（値は画像）
for f in ("images/sp/menu_img.png", "images/pc/campaign_img.png", "images/pc/access_txt01.jpg", "images/pc/access_txt02.jpg"): assert f in h, f
IMG = "（画像の表記・2026-12-25目視）"
o = {"src": B, "price_src": B, "trial_src": B,
     "name_memo": "公式は「M16 TOKYO（旧 M16ムエタイスタイル）」の1店のみで、店名（王子店）の表記なし（画像）",
     "address": "東京都北区岸町1-2-10 岸町ビル4階", "address_memo": "公式（画像）は「岸町ビル4階」のみ。当サイトは「3Ｆ/4F」",
     "access": "JR京浜東北線【王子駅】北口より徒歩1分／東京メトロ南北線【王子駅】3番出口より徒歩1分／都電荒川線【王子駅前】北口より徒歩3分",
     "access_memo": "画像（access_txt02.jpg）の表記", "hours": "8:00～22:00", "hours_memo": "画像（access_txt01.jpg・footer_txt.png）の表記", "closed": None,
     "plans": [{"label": "VISITOR 30分 5,500円（tax incl.）" + IMG, "count": 1, "minutes": 30, "price": 5500},
               {"label": "VISITOR 5ticket 25,000円（tax incl.）" + IMG, "count": 5, "minutes": None, "price": 25000},
               {"label": "8周年 特別キャンペーン価格 5回コース 30分×5回 25,000円" + IMG, "count": 5, "minutes": 30, "price": 25000}],
     "fee": {"text": "入会金・初期費用等は一切なし。トレーニングを受けた分だけの都度払い" + IMG, "prices": [0]},
     "trial": {"text": "TRIAL（初回限定）50分 5,000円（カウンセリングの時間を含む）。体験した日に5回コース購入なら体験料無料" + IMG, "prices": [5000, 0], "src": B},
     "payment": None, "payment_src": B, "rental": None, "rental_src": B,
     "campaign": {"text": "おかげさまで8周年 特別キャンペーン価格：5回コース（30分×5回）25,000円・体験した日に5回コース購入なら体験料無料" + IMG, "src": B, "until": None}}
out = {"brand": "m16tokyo", "list_url": B, "common": {}, "stores": {"/gyms/m16tokyo/ouji": o}}
# 画像を目で読んだ行のメモに画像URLを残す（tomomi-2 1585959540984258611）。2026-12-25 saburo-2 も画像を開いて値を確認済み
_IMGS = [('VISITOR', 'https://m16muaythaistyle.com/lp/images/sp/menu_img.png'), ('キャンペーン', 'https://m16muaythaistyle.com/lp/images/pc/campaign_img.png')]
for _o in [out.get("common", {})] + list(out["stores"].values()):
    for _q in _o.get("plans") or []:
        for _k, _u in _IMGS:
            if _k in _q["label"] and "画像から書き写し" not in (_q.get("memo") or ""):
                _q["memo"] = ("画像から書き写し：" + _u + "　" + (_q.get("memo") or "")).strip(); break
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/m16tokyo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("m16tokyo ok")
