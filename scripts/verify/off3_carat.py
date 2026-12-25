#!/usr/bin/env python3
"""Carat（/gyms/carat/tsukuba）の公式の値を書き写す（区分③やり直し）。
公式：personalgymcarat.com（アクセスページ＝店舗名・住所・営業時間・定休日、/price/＝入会金・体験、トップ＝よくある質問・アクセス）。住所 竹園2-8-12 伊東ビル12 202で一致。
・料金表は画像（uploads/2024/11/price_shokuji2411・price_tuujou2411・plan_keizoku2411）だけで画面の文字に無い → plans は []、画像の値は memo（転記しない）
  画像の値：食事管理込み 月4回×2ヶ月119,000円／月8回×2ヶ月199,000円、通常 月4回×2ヶ月99,000円／月8回×2ヶ月179,000円、
  継続 8回80,000円（2ヶ月）／16回152,000円（4ヶ月）／24回216,000円（6ヶ月）／32回272,000円（8ヶ月）（税込）
・入会金50,000円（体験当日入会は無料）、カウンセリング＆体験トレーニング3,000円（税込・当日入会で無料）。支払い：最大24回のクレジットカード分割払い（よくある質問）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://personalgymcarat.com/"; AC = B + "%e3%82%a2%e3%82%af%e3%82%bb%e3%82%b9/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("personalgymcarat_com__e3_82_a2_e3_82_af_e3_82_bb_e3_82_b9_.html"); pr = rd("personalgymcarat_com_price_.html"); top = rd("personalgymcarat_com_.html")
m = re.search(r"店舗名 \| (.+?) \| 住所 \| 〒\d+ \| (.+?) \| TEL .+? 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", ac)
acc = re.search(r"(つくば駅から徒歩\d+分)", top).group(1)
pay = re.search(r"(最大24回のクレジットカードでの分割払いに対応しており[^|]*?ご入会いただけます。)", top).group(1)
assert "入会金50,000円のところ | 体験当日入会は | 入会金無料！" in pr and "カウンセリング＆体験トレーニング | 受付中　3,000円 | （税込） | ※当日入会で無料" in pr
assert not re.search(r"\d{2,3},000", pr.replace("50,000", "").replace("3,000", ""))
o = {"src": AC, "name_memo": "公式は1店舗のみで店名は「" + m.group(1) + "」（支店名なし）。店名の照合はしない",
     "address": m.group(2), "access": acc, "access_memo": "トップの「こだわり」の記載（アクセスページは「つくば駅から徒歩圏内」）",
     "hours": m.group(3), "closed": m.group(4)}
out = {"brand": "carat", "list_url": B, "common": {"price_src": B + "price/", "plans": [],
    "plans_unlisted": "公式の料金表は画像（uploads/2024/11/price_shokuji2411・price_tuujou2411・plan_keizoku2411）のみで画面の文字に無い。画像の値：食事管理込み 月4回×2ヶ月119,000円・月8回×2ヶ月199,000円／通常 月4回×2ヶ月99,000円・月8回×2ヶ月179,000円／継続 8回80,000円・16回152,000円・24回216,000円・32回272,000円（税込）",
    "fee": {"text": "入会金50,000円（体験当日入会は入会金無料）", "prices": [50000, 0], "fix": "50,000円を主にし、「体験当日入会で無料」を添える"},
    "trial": {"text": "カウンセリング＆体験トレーニング3,000円（税込・当日入会で無料）", "prices": [3000, 0], "src": B + "price/"},
    "payment": {"text": pay + "（よくある質問）", "kinds": ["クレジットカード", "分割・ローン"], "src": B},
    "rental": None},
    "stores": {"/gyms/carat/tsukuba": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/carat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, pay)
