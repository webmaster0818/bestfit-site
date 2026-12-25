#!/usr/bin/env python3
"""Cuetre（/gyms/cuetre/monzennakacho）の公式の値を書き写す（区分③やり直し）。
公式：cuetre.com（1ページ構成。店舗一覧・よくある質問・体験キャンペーン）、/legal/（特定商取引法に基づく表記）。
・料金表は画像（wp-content/uploads/2024/10/price.jpg）だけで画面の文字に無い → plans は []、入会金は None。画像の値は memo に記録（転記しない）
・体験：画面の文字は「体験16500円 ⇒ 550円のキャンペーン中！（毎月 先着５名様ずつ）」
・営業時間：よくある質問「全店舗定休日なしの9:00－23:00で営業」
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://cuetre.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
t = rd("cuetre_com_.html"); lg = rd("cuetre_com_legal_.html")
m = re.search(r"門前仲町店 \| 所在地 \| 〒[\d-]+ (.+?) \| TEL \| .+? \| 最寄り駅 \| (.+?) \|", t)
assert "全店舗定休日なしの9:00－23:00で営業" in t and "【毎月 先着５名様ずつ】 | 体験16500円 ⇒ 550円のキャンペーン中！" in t
assert "全店舗にてウェア、タオル、お水、プロテインすべてご用意があります。シューズも不要です。" in t
pay = re.search(r"お支払い方法 \| (.+?) \| (.+?) \|", lg)
o = {"src": B, "name": "門前仲町店", "address": m.group(1), "access": m.group(2), "hours": "9:00－23:00", "closed": "定休日なし",
     "hours_memo": "よくある質問「全店舗定休日なしの9:00－23:00で営業」"}
out = {"brand": "cuetre", "list_url": B, "common": {"price_src": B, "plans": [],
    "plans_unlisted": "公式の料金表は画像（uploads/2024/10/price.jpg）のみで画面の文字に無い。画像の値：入会金5,000〜55,000円（多いのは16,500円）／体験レッスン2回券11,000円・＋痩身エステ16,500円／通常レッスン 45分6,600円・60分8,800円・75分11,000円（1回・税込）",
    "fee": None,
    "trial": {"text": "体験16,500円 ⇒ 550円のキャンペーン中（毎月 先着5名様ずつ）", "prices": [16500, 550], "src": B, "fix": "16,500円を主にし、「550円キャンペーン（毎月先着5名・2026-12-25確認）」を添える"},
    "payment": {"text": "特定商取引法に基づく表記：" + pay.group(1) + "・" + pay.group(2), "kinds": ["クレジットカード", "各種決済サービス"], "src": B + "legal/"},
    "rental": {"text": "全店舗にてウェア、タオル、お水、プロテインすべてご用意。シューズも不要（料金の記載なし）", "items": {"ウェア": "あり", "タオル": "あり"}, "src": B},
    "campaign": {"text": "全店舗で体験16,500円⇒550円（毎月先着5名様ずつ）", "src": B, "until": None}},
    "stores": {"/gyms/cuetre/monzennakacho": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/cuetre.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, pay.groups())
