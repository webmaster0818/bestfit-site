#!/usr/bin/env python3
"""LIFEMAKE（/gyms/lifemake/*）の公式の値を書き写す（区分③やり直し）。
公式：personalkoba2019.com。各店ページ（住所・営業時間・道順・FAQ・店舗一覧）、/price/（コース料金・入会金・支払い）。
・パーソナルコースは月謝制：30分／60分／75分 × 月2〜12回（税込）。セミパーソナル（複数名・お一人当たり）はパーソナルではないため除外
・入会金33,000円（税込）。体験 通常30分6,600円（税込）→ 初回限定無料（先着10名様・2026年12月末まで）
・支払い：クレジットカード自動引き落とし（Visa／Mastercard／JCB／American Express／Diners Club）または口座振替、デビットカード可、分割払い最大30回。現金不可
・レンタル：ウェア・タオル・飲料水は無料
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://personalkoba2019.com/"
def rd(k): return " | ".join(text(open(os.path.join(SRC, "pages", f"personalkoba2019_com_{k}_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("price")
num = lambda x: int(x.replace(",", ""))
PL = []
for mins in (30, 60, 75):
    i = pr.find(f"| {mins}分コース | 1回{mins}分" if mins == 30 else f"| {mins}分コース | 運動未経験の方")
    j = pr.find("| 料金に含まれるもの |", i) if mins == 75 else pr.find("| より深く" if mins == 60 else "| トレーニング＋ストレッチで", i)
    sg = pr[i:j]
    for c, p in re.findall(r"月(\d+)回 \| ([\d,]+)円", sg):
        PL.append({"label": f"パーソナルコース {mins}分コース 月{c}回 月額{p}円（税込）", "count": int(c), "minutes": mins, "price": num(p)})
assert len(PL) == 21, len(PL)
assert "入会金 | 33,000円 | ※票の表記は税込み表記になります。" in pr
assert "体験トレーニング | 通常30分 | 6,600円 | (税込) | 無料 | ※初回のみご利用いただけます" in pr
PAYTXT = ("お支払い方法：クレジットカード自動引き落とし／口座振替（月謝）。分割払い：各コース最大30回（デビットカード又はクレジットカードでのご決済）。"
          "店舗ページFAQ：クレジットカードの自動引き落とし（Visa／Mastercard／JCB／American Express／Diners Club）または口座振替、デビットカードでのお支払いも可能。現金でのお支払いはできません")
assert "現金でのお支払いができませんので予めご了承ください。" in pr and "分割払い | 各コース最大30回までの分割のお支払いが可能です。" in pr
out = {"brand": "lifemake", "list_url": B, "common": {
    "price_src": B + "price/", "plans": PL,
    "plans_memo": "セミパーソナルコース（複数名・お一人当たり 60分 月2回11,000円〜）はパーソナルではないため除外",
    "fee": {"text": "入会金33,000円（税込）。初回入会時のみ", "prices": [33000]},
    "trial": {"text": "体験トレーニング 通常30分6,600円（税込）→ 初回限定・先着10名様・2026年12月末まで無料", "prices": [6600, 0], "src": B + "price/"}, "trial_src": B + "price/",
    "payment": {"text": PAYTXT, "kinds": ["クレジットカード", "口座振替", "デビットカード", "分割・ローン"], "src": B + "price/"},
    "payment_src": B + "price/",
    "rental": {"text": "ウェア・タオル・飲料水は無料でレンタル（店舗ページFAQ）／料金に含まれるもの：ウェア無料レンタル（/price/）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "price/"}},
    "stores": {}}
MAP = {"/gyms/lifemake/unumakakamigahara": ("kakamigaharaunuma", "各務原鵜沼店"), "/gyms/lifemake/hashima": ("gifuhashimaten", "岐阜羽島店"), "/gyms/lifemake/motosu": ("gifumotosu", "岐阜本巣店")}
for p, (k, nm) in MAP.items():
    s = rd(k); u = B + k + "/"
    assert "初回特典 | 先着10名様 | 2026年12月末まで | 体験トレーニング | 通常価格 | 6,600 | 円 | 初回限定 | 無料" in s
    m = re.search(r"\| LIFEMAKE \| 〒[\d\-]+ \| (.+?) \| 営業時間：(.+?) \|", s)
    lst = re.search(re.escape(nm) + r" \| 所在地：〒[\d\-]+\s+(.+?) \| 営業時間：(.+?) \| 定休日：(.+?) \|", s[s.rfind("| 店舗一覧 |"):])
    faq = re.search(r"LIFEMAKE" + re.escape(nm) + r"の営業時間と定休日を教えてください。 \| (.+?) \|", s).group(1)
    acc = re.search(r"\| 電車でお越しの方 \| (.+?) \|", s)
    o = {"src": u, "name": nm, "address": m.group(1).replace(" | ", " "), "hours": m.group(2), "closed": lst.group(3),
         "access": ((acc.group(1).split("。")[0] + "。") if "分" in acc.group(1).split("。")[0] else "".join(x + "。" for x in acc.group(1).split("。")[:2])) if acc else "",
         "hours_memo": f"店舗ページ上部「営業時間：{m.group(2)}」、店舗一覧「営業時間：{lst.group(2)}／定休日：{lst.group(3)}」、FAQ「{faq}」",
         "campaign": {"text": "体験トレーニング 通常価格6,600円 → 初回限定無料（先着10名様）", "src": u, "until": "2026年12月末まで"}}
    if "最終受付は21:00開始" in faq: o["hours"] += "（FAQ：最終受付は21:00開始）"
    if acc and o["access"] != acc.group(1): o["access_memo"] = "店舗ページ「電車でお越しの方」の最初の文。全文：" + acc.group(1)
    if not acc: o["access_memo"] = "店舗ページの道順は車（犬山方面・岐阜蘇原方面から）のみで、最寄駅・徒歩分数の記載なし"
    if k == "gifuhashimaten": o["address_memo"] = "店舗ページ上部は「舟橋町宮北3丁目19番地　南館1F」、店舗一覧は「舟橋町宮北3丁目19　南館1F」（同じ番地）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lifemake.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", o["hours_memo"])
