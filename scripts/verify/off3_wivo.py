#!/usr/bin/env python3
"""wivo conditioning（/gyms/wivo/higashiyamakoeneki）の公式の値を書き写す（区分③やり直し・batch5）。
公式：wivo-c.com（/company/ 店舗情報・FAQ、/trial/ 体験、/price/ コース一覧）
・/price/ のコース一覧に金額が無い（HTMLにも「円」の数字なし）→ plans は空
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://wivo-c.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
co = rd("wivo-c_com_company_.html"); tr = rd("wivo-c_com_trial_.html"); pr = open(os.path.join(SRC, "pages", "wivo-c_com_price_.html"), encoding="utf-8").read()
assert not re.search(r"\d[\d,]*\s*円", pr)
o = {"src": B + "company/", "name": "wivo conditioning"}
o["address"] = re.search(r"住所 \| (.+?) \|", co).group(1)
hh = re.search(r"メール \| \S+ \| 営業時間 \| (.+?) \|", co).group(1); o["hours"] = re.sub(r"（.*?）", "", hh); o["hours_memo"] = "公式の表記：" + hh
o["closed"] = re.search(r"定休日 \| (.+?) \|", co).group(1)
o["access"] = re.search(r"公共交通機関 \| (.+?) \|", co).group(1)
need(tr, "60分体験レッスン | 5,000 | 円")
need(co, "特に入会金は必要ありません。", "また、ダイエットコースのプランをお選び頂ければ、体験レッスン料をキャッシュバック致します。",
     "お支払いは現金またはカード又はPAYPAYでお願いいたします。月額制をご利用の場合はカードによる引き落としとさせて頂きます。", "姿勢改善コースや〜ダイエットコースのお支払いは銀行振込をお願いいたしております。")
out = {"brand": "wivo", "list_url": B, "common": {"price_src": B + "price/", "plans": [], "plans_unlisted": "公式の料金ページ（/price/）にコース名・時間・回数はあるが金額の表示が無い（2026-12-25）",
    "fee": {"text": "パーソナルトレーニングは入会金不要（年会員コースは入会費あり・金額の表示なし）", "prices": [0]},
    "trial": {"text": "60分体験レッスン5,000円（ダイエットコースのプランを選ぶと体験レッスン料をキャッシュバック）", "prices": [5000, 0], "src": B + "trial/"}, "trial_src": B + "trial/",
    "payment": {"text": "現金・カード・PAYPAY。月額制はカード引き落とし。姿勢改善コース・ダイエットコースは銀行振込", "kinds": ["現金", "クレジットカード", "PayPay", "銀行振込"], "src": B + "company/"}, "payment_src": B + "company/",
    "rental": None, "rental_src": B + "company/"},
    "stores": {"/gyms/wivo/higashiyamakoeneki": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/wivo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
