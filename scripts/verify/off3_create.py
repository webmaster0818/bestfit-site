#!/usr/bin/env python3
"""CREATE GYM（/gyms/create/kitahama）の公式の値を書き写す（区分③やり直し）。
公式：create-gym.com（1ページ構成。店舗情報・体験・レンタル・よくある質問）、/commerce/（特定商取引法に基づく表示）。
・料金表は画像（img/plan_price.jpg「月額制コース」）だけで、画面の文字には無い → plans は [] とし、画像の値は memo に記録（転記しない）
  画像の値（2026-12-25目視）：30分 月4回16,000円／月8回30,000円、60分 月4回24,000円／月8回45,600円／月12回64,800円（税込）。入会金・集中コースの記載は画像にも無い
・支払い：トップのよくある質問「クレジットカード決済、電子決済各種対応…分割も可能(最大24回)。現金は取り扱っておりません」と、
  特商法表記「クレジットカード決済・現金」が食い違う（現金の可否）。自分では決めず両方を memo
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://create-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
t = rd("create-gym_com_.html"); cm = rd("create-gym_com_commerce_.html")
m = re.search(r"CREATE GYM \| 〒[\d-]+ (.+?) \| (.+?) \| 営業時間 \| (.+?) \| (.+?) \| (年中無休) \|", t)
faq = re.search(r"可能な支払い方法が知りたいです。又、分割は可能ですか？ \| A \| (.+?) \|", t).group(1)
tok = re.search(r"お支払い方法 \| (.+?) \|", cm).group(1)
assert "ウェア＆シューズ無料レンタル可" in t and "カウンセリング30分＋トレーニング60分の90分無料体験可能" in t and "円" not in t
o = {"src": B, "name_memo": "公式は1店舗のみで店名は「CREATE GYM」（支店名なし）。店名の照合はしない",
     "address": m.group(1), "access": m.group(2), "hours": m.group(3) + "／" + m.group(4), "closed": m.group(5)}
out = {"brand": "create", "list_url": B, "common": {"price_src": B + "#price", "plans": [],
    "plans_unlisted": "公式の料金表は画像（plan_price.jpg）のみで画面の文字に無い。画像の値：月額制コース 30分 月4回16,000円・月8回30,000円／60分 月4回24,000円・月8回45,600円・月12回64,800円（税込）。入会金・集中コースの金額は画像にも無い",
    "fee": None,
    "trial": {"text": "カウンセリング30分＋トレーニング60分の90分無料体験", "prices": [0], "src": B},
    "payment": {"text": "よくある質問：" + faq + "（特定商取引法に基づく表示では「" + tok + "」）", "kinds": ["クレジットカード", "電子決済", "分割・ローン"], "src": B,
                "memo": "現金の可否が公式の中で食い違う（よくある質問＝取り扱いなし／特商法＝現金可）"},
    "rental": {"text": "ウェア＆シューズ無料レンタル可（タオルの記載なし）", "items": {"ウェア": "無料", "シューズ": "無料"}, "src": B}},
    "stores": {"/gyms/create/kitahama": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/create.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, faq, tok)
