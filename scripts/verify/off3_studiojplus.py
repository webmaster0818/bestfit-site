#!/usr/bin/env python3
"""スタジオ J+（/gyms/studiojplus/sangenchaya）の公式の値を書き写す（区分③やり直し・batch5）。
公式：studio-jplus.com（/access 住所・営業時間・休業日・レンタル、/price 料金（税抜表記）・支払い、/faq）
・公式の住所は「世田谷区代沢5-30-2 AG下北沢6F」で当サイトの太子堂2-8-17（三軒茶屋）と違う。公式は1店舗のみで、移転のお知らせはニュース一覧（1・2ページ）に無い
・料金は税抜表記のみ → price は None（税込換算しない）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://studio-jplus.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
ac = rd("studio-jplus_com_access.html"); pr = rd("studio-jplus_com_price.html"); fq = rd("studio-jplus_com_faq.html")
o = {"src": B + "access", "name": "スタジオ J+"}
o["address"] = re.search(r"〒155-0032 \| (.+?) \|", ac).group(1)
o["address_memo"] = "公式（トップ・/access・/price）の住所は代沢5-30-2 AG下北沢6F の1か所のみ。当サイトの太子堂2-8-17 88.SANGENJAYA 101 は公式に無い。移転の告知は公式のニュース一覧に見当たらない（過去のニュースに「世田谷・三軒茶屋のおすすめパーソナルジム」掲載の記事あり）"
o["access"] = None; o["access_memo"] = "公式に最寄駅・徒歩分の記載なし（住所のみ）"
o["hours"] = re.search(r"営業時間 \| (.+?) \|", ac).group(1)
o["closed"] = re.search(r"休業日 \| (.+?) \|", ac).group(1)
PL = []
for c, p in re.findall(r"(\d+)回券 \| ¥([\d,]+)", pr):
    PL.append({"label": f"ベーシックセッション {c}回券 {p}円（税抜・1回60分、初回のみ90分）", "count": int(c), "minutes": 60, "price": None, "memo": "税抜表記のみ（税込換算しない）"})
need(pr, "※1回あたりの所要時間は60分です。（初回のみ90分）", "入会金 | ¥30,000（税抜）", "¥ | 5,000 | （税抜） | ※所要時間は60分です。", "※お支払いは現金・クレジットカード・各種QRコード決済・交通系ICに対応しております。")
need(ac, "レンタルウェア・タオル"); need(fq, "ウェア・タオルの無料レンタルが可能ですので、室内シューズのみお持ちください。")
out = {"brand": "studiojplus", "list_url": B, "common": {"price_src": B + "price", "plans": PL,
    "fee": {"text": "入会金30,000円（税抜）", "prices": [], "memo": "税抜表記のみ（税込換算しない）"},
    "trial": {"text": "体験セッション 5,000円（税抜・60分）", "prices": [], "src": B + "price", "memo": "税抜表記のみ（税込換算しない）"}, "trial_src": B + "price",
    "payment": {"text": "現金・クレジットカード・各種QRコード決済・交通系IC", "kinds": ["現金", "クレジットカード", "QRコード決済", "交通系IC"], "src": B + "price"}, "payment_src": B + "price",
    "rental": {"text": "ウェア・タオルの無料レンタル（室内シューズは持参）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "faq"}, "rental_src": B + "faq"},
    "stores": {"/gyms/studiojplus/sangenchaya": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/studiojplus.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [q["label"] for q in PL])
