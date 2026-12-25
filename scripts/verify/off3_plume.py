#!/usr/bin/env python3
"""PLUME（/gyms/plume/*）の公式の値を書き写す（区分③やり直し）。
公式：plumegym.com。店舗ページ /gym/<店>/（店舗情報の表：住所・最寄り駅・営業時間・定休日・お支払い）、/price/（3店舗とも同じ料金・すべて税込）
・短期集中コース（1回60分・食事指導つき）ライト16回／スタンダード24回／プレミアム32回、月額コース 月2・4・8回。いずれも「通常」価格と6周年記念キャンペーン価格の併記 → price は通常価格
・体験・カウンセリング 通常7,700円→0円（期間限定）。入会金 通常33,000円→体験の日に入会で16,500円（期間限定）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://plumegym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("plumegym_com_price_.html")
def n(x): return int(x.replace(",", ""))
PL = []
for nm, c, reg, cp in re.findall(r"(ライト|スタンダード|プレミアム) \| (\d+)回・期間の目安 [^|]+ \| [^|]+ \| 通常 \| ([\d,]+)円 \| ([\d,]+) \| 円", pr):
    PL.append({"label": f"短期集中コース {nm} {c}回（1回60分・食事指導つき）通常{reg}円", "count": int(c), "minutes": 60, "price": n(reg), "campaign_price": n(cp)})
for c, reg, cp in re.findall(r"\| 月(\d+)回 \| [^|]+ \| 通常 \| ([\d,]+)円 \| ([\d,]+) \| 円 \| ／月", pr):
    PL.append({"label": f"月額コース 月{c}回（1回60分）通常{reg}円／月", "count": int(c), "minutes": 60, "price": n(reg), "campaign_price": n(cp)})
assert len(PL) == 6, PL
assert "期間限定 | 体験・カウンセリング | 通常 | 7,700円 | 0 | 円" in pr and "期間限定 | 入会金 | 通常 | 33,000円 | 16,500 | 円 | 体験の日にご入会の方" in pr
assert "お支払い | 銀行振込・クレジットカード | 分割払い | 短期集中コースは、24回払いまでの分割払いができます" in pr
out = {"brand": "plume", "list_url": B, "common": {"price_src": B + "price/", "plans": PL,
    "fee": {"text": "入会金 通常33,000円。体験の日にご入会の方は期間限定で16,500円", "prices": [33000, 16500]},
    "trial": {"text": "体験・カウンセリング 通常7,700円→0円（期間限定）", "prices": [7700, 0], "src": B + "price/"},
    "payment": {"text": "銀行振込・クレジットカード。短期集中コースは24回払いまでの分割払いができます", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"]},
    "rental": {"text": "ウェアの貸し出し 無料・お水 無料・シューズのお預かり（タオルの記載なし）", "items": {"ウェア": "無料"}},
    "campaign": {"text": "6周年記念キャンペーン（短期集中コース ライト176,000円・スタンダード252,000円・プレミアム319,800円、月額コース 月2回17,600円・月4回35,200円・月8回66,000円）／体験0円・体験の日の入会で入会金16,500円（期間限定）", "src": B + "price/", "until": None}},
    "stores": {}}
for p, k in (("/gyms/plume/kawasaki", "kawasaki"), ("/gyms/plume/mizo", "mizonokuchi")):
    s = rd(f"plumegym_com_gym_{k}_.html")
    m = re.search(r"店名 \| (.+?) \| 住所 \| 〒[\d\-]+ (.+?) \| 最寄り駅 \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 電話 .+? \| お支払い \| (.+?) \|", s)
    nm, ad, ac, hr, cl, pay = m.groups()
    assert pay == "銀行振込・クレジットカード"
    o = {"src": B + f"gym/{k}/", "name": nm, "address": ad, "access": ac, "hours": hr, "closed": cl}
    if k == "mizonokuchi":
        nm2 = re.search(r"\| 店名 \| (.+?) \|", s)
        o["address_memo"] = "公式は「suite溝の口 702（7階）」（店舗ページに「7階の702号室です」とも）。当サイトは suite溝の口802"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/plume.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"))
