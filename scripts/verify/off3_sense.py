#!/usr/bin/env python3
"""SENSE BODY DESIGN STUDIO（/gyms/sense/*）の公式の値を書き写す（区分③やり直し）。
公式：sense-bodydesign.jp。店舗ページ（honten.html／ekimae_access.html／musashikosugi.html：住所・営業時間・定休日）、
料金ページ（price.html＝川崎本店／price_ekimae.html／musashi_kosugi_price.html）、shoplist.html（店舗一覧）、registration.html（入会案内）
・入会金22,000円（当日入会で11,000円）。初回体験40分4,400円（当日入会で50%OFFの2,200円）
・月会員4回・8回、月会員（デイタイム）4回・8回、チケット30／60／90分（1・5・11回）、2ヶ月短期集中コース 190,000円→178,000円
・セミパーソナル（ペア・3名・4名）とゴルフコンディショニング、酸素カプセル・ボディケア・回復屋は除外
・店舗ページに最寄り駅・徒歩分の記載なし（川崎本店はバス案内のみ）
・支払い：料金ページ「現金、クレジットカード、PayPay」。入会案内ページは「現金またはクレジットカード」
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://sense-bodydesign.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "sense-bodydesign_jp_" + n + "_html.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def num(x): return int(re.sub(r"[,.円]", "", x))
reg = rd("registration"); lst = rd("shoplist")
assert "お支払い方法は現金またはクレジットカードをお選びいただけます" in reg
def plans(pg):
    s = rd(pg); PL = []
    for kind, seg in (("月会員", s[s.find("月会員 ※翌月"):s.find("月会員（デイタイム）")]), ("月会員（デイタイム）", s[s.find("月会員（デイタイム）"):s.find("※ デイタイム 【")])):
        for c, p in re.findall(r"(\d+)回コース \| 1回/60分×\d+回 \| ￥([\d,]+)（税込）", nf_(seg)):
            PL.append({"label": f"{kind} {c}回コース（1回60分×{c}回）{p}円（税込）" + ("・平日13:00～17:00" if "デイ" in kind else ""), "count": int(c), "minutes": 60, "price": num(p)})
    t = s[s.find("チケット会員コース"):s.find("セミパーソナルコース")]
    for mins in ("30", "60", "90"):
        seg = t[t.find(f"{mins}分コース | 1回"):]; seg = seg[:seg.find("コースは")]
        one = re.search(r"1回 ￥([\d,]+)（税込）", seg).group(1)
        PL.append({"label": f"チケット会員 {mins}分コース 1回 {one}円（税込）", "count": 1, "minutes": int(mins), "price": num(one)})
        for c, a, b in re.findall(r"\| (\d+)回 \| ￥([\d,.]+)円? \| → \| ￥([\d,.]+)", seg):
            PL.append({"label": f"チケット会員 {mins}分コース {c}回 {a}円→{b}円（税込）", "count": int(c), "minutes": int(mins), "price": num(b)})
    m = re.search(r"2ヶ月短期集中コース \| 2ヶ月短期集中コース \| ￥([\d,]+) \| → \| ￥([\d,]+) \| （税込\)", s)
    PL.append({"label": f"2ヶ月短期集中コース（60分×16回）{m.group(1)}円→{m.group(2)}円（税込）", "count": 16, "minutes": 60, "price": num(m.group(1))})
    assert re.search(r"入会金 \| 通常 \| ￥22,000（税込） \| ※ \| 当日のご入会で￥11 ?\|? ?,? ?\|? ?000", s), pg
    assert "初回体験料 | 40分 | ￥4,400（税込） | ※ | 当日のご入会で50%OFFの￥2,200" in s
    pay = re.search(r"■ ?お支払方法 \| (.+?) \|", s).group(1)
    rent = re.search(r"\| (プロテイン￥250、BCAA￥200、ウェアー上下、シューズ、タオル無料レンタル（手ぶらでお越しください。）) \|", s)
    return PL, pay, (rent.group(1) if rent else None), m.group(2)
def nf_(x): return x.replace("８", "8")
out = {"brand": "sense", "list_url": B + "shoplist.html", "common": {
    "fee": {"text": "入会金 通常22,000円（税込）。当日のご入会で11,000円", "prices": [22000, 11000]},
    "trial": {"text": "初回体験料 40分 4,400円（税込）。当日のご入会で50%OFFの2,200円", "prices": [4400, 2200]}},
    "stores": {}}
MAP = {"honten": ("honten", "price", "川崎本店"), "ekimaeten": ("ekimae_access", "price_ekimae", "川崎駅前店"), "musashikosugi": ("musashikosugi", "musashi_kosugi_price", "武蔵小杉店")}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/sense.json"), encoding="utf-8"))["stores"]):
    sp, pp, n = MAP[p.split("/")[-1]]
    s = rd(sp)
    m = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| 定休日：(.+?) \| 電話受付", s)
    PL, pay, rent, disc = plans(pp)
    kinds = [k for k, w in (("現金", "現金"), ("クレジットカード", "クレジットカード"), ("PayPay", "PayPay")) if w in pay]
    o = {"src": B + sp + ".html", "name": n, "address": m.group(1), "hours": m.group(2).replace(" | ", " "), "closed": m.group(3), "access": "",
         "price_src": B + pp + ".html", "trial_src": B + pp + ".html", "plans": PL,
         "plans_memo": "セミパーソナル（ペア・3名・4名）・ゴルフコンディショニング・酸素カプセル・ボディケア・回復屋は除外",
         "payment": {"text": pay + "（料金ページ）。入会案内ページは「お支払い方法は現金またはクレジットカードをお選びいただけます」", "kinds": kinds}, "payment_src": B + pp + ".html",
         "rental": {"text": rent, "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + pp + ".html"} if rent else None,
         "campaign": {"text": f"2ヶ月短期集中コース 190,000円→{disc}円（税込）。モニター会員価格107,800円（掲載協力・週2回が条件）", "src": B + "fastcourse.html", "until": None}}
    if n == "川崎本店":
        b = s[s.find("バス案内 |") + 7:s.find("| TRAINING")].strip(" |").replace(" | ", " ")
        o["access_memo"] = "公式の店舗ページに最寄り駅・徒歩分の記載なし。バス案内のみ：" + b
    else:
        o["access_memo"] = "公式の店舗ページ・店舗一覧に最寄り駅・徒歩分の記載なし"
    if n == "武蔵小杉店":
        o["address_memo"] = "店舗ページ・店舗一覧は〒211-0004、入会案内ページは〒210-0004（番地・建物は同じ）"
        o["plans_memo"] += "。90分チケットの公式表記は「￥62.500」「￥135.300」（ピリオド）→62,500円・135,300円として書き写し"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/sense.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["hours"], "|", o["closed"], "|", o["payment"]["kinds"], "|", bool(o["rental"]))
    for q in o["plans"]: print("   ", q["label"], q["count"], q["minutes"], q["price"])
