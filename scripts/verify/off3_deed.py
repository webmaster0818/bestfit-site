#!/usr/bin/env python3
"""DEED パーソナルトレーニングジム∞（/gyms/deed/*）の公式の値を書き写す（区分③やり直し）。
公式：deed-gym.com/shop-list/<店>/（店舗紹介文の営業時間・FAQの住所と最寄り駅・店舗ページの料金表）、/price（支払い方法・体験・入会金）
・料金は店舗ページの料金表から店ごとに書き写す（金沢店だけ金額が違う）。全プラン入会金・登録手数料なし（/price）
・体験：/price と各店舗ページの本文は「初回体験トレーニング 3,000円（税込）」。ただし一部店舗ページのFAQに「まずは5,500円の体験トレーニング」とあり公式内で食い違う → メモに残す
・支払い：現金・クレジットカード（Square）・PayPay・LINE Pay・iD・交通系IC（/price）
・レンタル：ウェア上・下・タオル・シューズ・靴下 各300円、フルセット1,000円（有料）
・キャンペーン：「入会後1ヶ月間無料」（期限の記載なし）
使い方：python3 scripts/verify/off3_deed.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; PR = "https://deed-gym.com/price"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/deed.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def num(x): return int(x.replace(",", ""))
out = {"brand": "deed", "list_url": cfg.get("list_url", ""), "common": {
    "price_src": PR,
    "fee": {"text": "入会金なし（「全プラン入会金・登録手数料なし」）", "prices": [0], "src": PR},
    "trial": {"text": "初回トライアル（体験トレーニング）3,000円（税込・60〜75分）", "prices": [3000], "src": PR},
    "payment": {"text": "現金・クレジットカード（Square）・PayPay・LINE Pay・iD・交通系IC", "kinds": ["現金", "クレジットカード", "PayPay", "LINE Pay", "iD", "交通系IC"], "src": PR},
    "rental": {"text": "ウェア上・ウェア下・タオル・シューズ・靴下 各300円、フルセット1,000円（有料）", "items": {"ウェア": "有料", "シューズ": "有料", "タオル": "有料"}, "src": PR},
    "campaign": {"text": "食事指導込み・入会後1ヶ月間無料", "src": PR}},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    f = os.path.join(SRC, "pages", fn(u) + ".html")
    s = " | ".join(text(open(f, encoding="utf-8", errors="ignore").read()).split("\n"))
    n = unicodedata.normalize("NFKC", s)
    o = {"src": u}
    m = re.search(r"DEED パーソナルトレーニングジム∞ \| (\S+店) \| Shop info", s) or re.search(r"DEED ?(\S+?店)について", s); o["name"] = m.group(1) if m else None
    m = re.search(r"住所は、(.+?)となります", s); o["address"] = m.group(1) if m else ""
    m = re.search(r"最寄り駅は \| (.+?) \| となります", s); o["access"] = (m.group(1) if m else "").replace(" | ", "／").replace("\u202c", "").replace("\u202a", "")
    o["access"] = re.sub(r"(^|／)([^／\s駅]+?) (?=\d番|[A-Z]\d|徒歩)", r"\1\2駅 ", o["access"])
    m = re.search(r"営業時間は(.+?)。", s); o["hours"] = m.group(1) if m else ""
    PL = []
    for c in (8, 6, 4, 2):
        m = re.search(rf"(?<!分 ){c}回コース \| [￥¥] ([\d,]+) \| [￥¥] ([\d,]+) \| 60 分", n)
        if m: PL.append({"label": f"定額プラン {c}回コース 月額 {m.group(1)}円（1回 {m.group(2)}円・60分）", "count": c, "minutes": 60, "price": num(m.group(1))})
    m = re.search(r"30分 4回コース \| [￥¥] ([\d,]+)", n)
    if m: PL.append({"label": f"定額プラン 30分4回コース 月額 {m.group(1)}円", "count": 4, "minutes": 30, "price": num(m.group(1))})
    for c in (8, 4):
        m = re.search(rf"{c}回券 \| [￥¥] ([\d,]+) \| [￥¥] ([\d,]+)", n)
        if m: PL.append({"label": f"回数券 {c}回券 {m.group(1)}円（1回 {m.group(2)}円・有効期限2ヵ月）", "count": c, "price": num(m.group(1))})
    m = re.search(r"都度利用 \| [￥¥] ([\d,]+) \| 60 分", n)
    if m: PL.append({"label": f"都度利用 {m.group(1)}円（60分）", "count": 1, "minutes": 60, "price": num(m.group(1))})
    for lab, c, rx in (("ペア（2人利用）", 1, r"ペア \| 2人 \| 利用 \| [￥¥] ([\d,]+) \| [￥¥] ([\d,]+)"), ("トリプル（3人利用）", 1, r"トリプル \| 3人 \| 利用 \| [￥¥] ([\d,]+) \| [￥¥] ([\d,]+)"), ("ペア4回券（2人利用）", 4, r"ペア4回券 \| 2人 \| 利用 \| [￥¥] ([\d,]+) \| [￥¥] ([\d,]+)")):
        m = re.search(rx, n)
        if m: PL.append({"label": f"グループ {lab} {m.group(1)}円（1人 {m.group(2)}円）", "count": c, "price": num(m.group(1)), "hide": True})
    o["plans"] = PL; o["price_src"] = u
    tr = sorted({num(x) for x in re.findall(r"([\d,]+)円の体験トレーニング|体験トレーニングは([\d,]+)円", n) for x in x if x})
    if tr != [3000]:
        o["trial"] = dict(out["common"]["trial"], memo="同じ店舗ページのFAQに「まずは5,500円の体験トレーニングをおすすめします」とあり、公式内で食い違う（本文・/priceは3,000円）")
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/deed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", [q["price"] for q in o["plans"]], "|", "trial-memo" if "trial" in o else "")
