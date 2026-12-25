#!/usr/bin/env python3
"""イロアススタジオ（/gyms/iroas/*）の公式の値を書き写す（区分③やり直し）。
公式：iroas-gym.com。店舗ページ /shop/<店>/（住所・営業時間・定休日・決済方法・アクセス）、/price/（支払い）、/shop/（店舗一覧）
・料金表は /price/ も店舗ページも画像（cp_menu.jpg）のみで、画面の文字に金額が無い → plans は空
・体験：「無料体験」。ウェア・シューズ・靴下・お飲み物は無料（店舗ページのFAQ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://iroas-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("iroas-gym_com_price_.html")
pay = pr[pr.find("【1】"):pr.find(" | 店舗情報")].replace(" | ", "")
assert "VISA・JCB・AMEX・Master・Diners・DISCOVER・デビットカード" in pay and not re.search(r"\d[\d,]*円", pr)
out = {"brand": "iroas", "list_url": B + "shop/", "common": {"price_src": B + "price/", "plans": [],
    "plans_unlisted": "公式の料金ページ（/price/）・店舗ページの料金プランは画像（cp_menu.jpg）のみで、画面の文字に金額の記載なし",
    "fee": None, "trial": {"text": "無料体験（公式の申込案内「無料体験お申込み」）", "prices": [0], "src": B + "price/"},
    "payment": {"text": pay, "kinds": ["クレジットカード", "銀行振込", "デビットカード", "分割・ローン"]},
    "rental": {"text": "ウェア、シューズ、靴下、お飲み物はすべて無料でご提供（店舗ページのよくある質問）", "items": {"ウェア": "無料", "シューズ": "無料"}}},
    "stores": {}}
MAP = {"/gyms/iroas/ayase": "ayase", "/gyms/iroas/morishita": "morishita-kiyosumishirakawa"}
for p, k in MAP.items():
    s = rd(f"iroas-gym_com_shop_{k}_.html")
    assert "ウェア、シューズ、靴下、お飲み物はすべて無料でご提供しておりますので" in s
    i = s.find("店舗情報 | 住所") if "店舗情報 | 住所" in s else s.find("店舗情報 | \" style")
    m = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 電話番号 .+? \| 決済方法 \| (.+?) \| アクセス \| (.+?) \| (?:綾瀬駅東口|イロアススタジオ)", s)
    ad, hr, cl, pm, ac = m.groups()
    acc = "／".join(x for x in ac.split(" | ") if "徒歩" in x)
    out["stores"][p] = {"src": B + f"shop/{k}/", "name": re.search(r"\| (イロアススタジオ\S+店)の? \|", s).group(1), "address": ad.replace("　", " "),
                        "hours": hr.replace(" | ", " / "), "closed": cl, "access": acc, "payment_store_text": pm}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/iroas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"))
