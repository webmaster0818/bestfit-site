#!/usr/bin/env python3
"""パーソナルジム ハイライト仙台（/gyms/highlight/*）の公式の値を書き写す（区分③やり直し）。当サイト1店舗（仙台店）。
公式：highlight-sendai.com /access/odawara/（小田原本店：住所・営業時間・アクセス・月額プラン・入会金・体験）、/menu/（短期集中コース・キャンペーン）、特定商取引法に基づく表記（支払い）
・当サイトの住所「小田原1-7-25 フェリシア小田原608」は公式のどのページにも無い。公式の小田原本店は「小田原1-7-23 ラフィーネ小田原101」（自分では決めない→address_memo）
・月額：月2回17,600円・週1回30,800円・週2回59,200円（1回60分）。短期集中：2ヶ月週1回99,000円・週2回180,000円、3ヶ月週1回130,000円・週2回239,200円。税込
・入会金33,000円（体験当日の入会で16,500円）。体験3,300円（12月限定1,650円・12/31まで、当日入会で全額キャッシュバック）
・/menu/ の「月額プラン」タブは画面に出ていない（タブ切替）ため、月額は小田原本店ページの料金表から採る
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://highlight-sendai.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "highlight-sendai_com_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
od = rd("access_odawara_.html"); mn = rd("menu_.html")
tk = rd([f for f in os.listdir(os.path.join(SRC, "pages")) if "e7_89_b9" in f][0].replace("highlight-sendai_com_", ""))
def num(x): return int(x.replace(",", ""))
PL = []
seg = od[od.find("PRICE | 料金プラン"):od.find("FAQ | よくあるご質問")]
assert "※すべて | 税込・ | 1回 | 60分。" in seg
for a, b, p in re.findall(r"(月|週) \| (\d)回 \| プラン \| (?:人気 \| )?月額 \| ([\d,]+) \| 円", seg):
    PL.append({"label": f"月額 {a}{b}回プラン（1回60分）{p}円/月（税込）", "count": int(b) if a == "月" else None, "minutes": 60, "price": num(p)})
seg = mn[mn.find("PRICE LIST"):mn.find("INCLUDED")]
for mo, w, p in re.findall(r"(\d)ヶ月コース 週(\d)回 \| (?:おすすめ \| )?短期集中 \| コース料金 \| ([\d,]+) \| 円", seg):
    PL.append({"label": f"短期集中 {mo}ヶ月コース 週{w}回 {p}円（税込）", "count": None, "minutes": None, "price": num(p)})
assert len(PL) == 7, PL
assert "※表示価格はすべて税込です。" in seg
assert "入会金 | 33,000円 | (体験当日のご入会で | 16,500円)。" in od
assert "12月限定キャンペーン | 体験料金が | 半額 | 3,300円 | → | 1,650 | 円 | (税込) | さらに体験当日のご入会で | 体験料金は全額キャッシュバック | 入会金も半額(33,000円→16,500円) | 12月31日(木)まで" in mn
assert "【お支払方法】 | クレジットカード決済、銀行振込" in tk
assert "Q | 服装や持ち物は? | 動きやすい運動着と室内シューズをご用意ください。" in od
a = re.search(r"住所 \| 〒[\d\-]+ (仙台市宮城野区小田原) \| (1-7-23 ラフィーネ) \| (小田原) \| (101) \| 営業時間 \| (平日) \| ([\d:–]+) \| /(土日祝) \| ([\d:–]+) \|", od)
acc = re.search(r"ACCESS \| アクセス \| .+? \| (JR仙台駅) \| (徒歩) \| (13分) / (車で) \| (約4分)", od)
lst = "・".join(re.findall(r"(小田原本店|仙台駅東口店|中野栄店) \| 〒", od))
out = {"brand": "highlight", "list_url": B + "access/", "common": {}, "stores": {"/gyms/highlight/sendai": {
    "src": B + "access/odawara/", "name": "ハイライト仙台 小田原本店", "name_memo": "公式は3店舗（" + lst + "）。当サイトの「仙台店」は小田原（宮城野区小田原）の店として小田原本店に当てた",
    "address": "宮城県" + a.group(1) + a.group(2) + a.group(3) + a.group(4),
    "address_memo": "公式の小田原本店は「〒983-0803 仙台市宮城野区小田原1-7-23 ラフィーネ小田原101」（店舗ページ・全ページ下部の店舗一覧）。当サイトの「小田原1-7-25 フェリシア小田原608」は保存した公式ページ（トップ・店舗一覧・小田原本店・メニュー・特商法）のどこにも無い",
    "access": "JR仙台駅 徒歩13分（車で約4分）", "hours": f"{a.group(5)} {a.group(6)}／{a.group(7)} {a.group(8)}", "closed": None, "hours_memo": "公式に定休日の記載なし",
    "price_src": B + "access/odawara/", "plans": PL, "plans_memo": "月額は小田原本店ページ、短期集中は /menu/。/menu/ のストレッチタブ・月額タブは画面に出ていない",
    "fee": {"text": "入会金 33,000円（体験当日のご入会で16,500円）", "prices": [33000, 16500], "src": B + "access/odawara/"},
    "trial": {"text": "初回体験トレーニング 3,300円（税込・60〜90分・カウンセリング付き）。12月限定で1,650円、体験当日のご入会で体験料金は全額キャッシュバック", "prices": [3300, 1650, 0], "src": B + "menu/"}, "trial_src": B + "menu/",
    "payment": {"text": "クレジットカード決済、銀行振込（特定商取引法に基づく表記）", "kinds": ["クレジットカード", "銀行振込"], "src": B},
    "rental": None, "rental_memo": "レンタルの記載なし（持ち物は「動きやすい運動着と室内シューズをご用意ください」）",
    "campaign": {"text": "12月限定キャンペーン：体験料金が半額 3,300円→1,650円（税込）。さらに体験当日のご入会で体験料金は全額キャッシュバック、入会金も半額（33,000円→16,500円）", "src": B + "menu/", "until": "2026年12月31日(木)まで"}}}}
# 短期集中コースの出典は /menu/（tomomi-2 1585966832647413781）
for _o in out["stores"].values():
    for _q in _o.get("plans") or []:
        if "短期集中" in _q["label"]: _q["src"] = B + "menu/"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/highlight.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/highlight/sendai"]; print(o["address"], "|", o["hours"], "|", [(q["count"], q["price"]) for q in PL], lst)
