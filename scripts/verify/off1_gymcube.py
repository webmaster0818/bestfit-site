#!/usr/bin/env python3
"""GYM CUBE（/gyms/gymcube/*）の公式の値を書き写す（区分①やり直し）。
公式：gym-cube.com。店舗ごとのページは無く、店舗情報 /gym の一覧（店名・住所・(アクセス)・営業時間）から。
料金 /price：月額プランは画像 img/price/202606/price.webp だけ（目で読んで書き写し。月額2回 60分 17,600円（税込）・4回 30,800円・8回 52,800円・12回 66,000円）。
本文は「1セッションの時間は45分になります。60分、90分コースもご案内可能です。」、キャンペーン（体験レッスン+カウンセリング(60分) 5,500円→0円・入会金 22,000円→0円「2026年7月31日まで 当日入会されたお客様に適用」）。
特定商取引法 /tokutei：支払い方法、営業時間「9:00～21:00」。
・店舗一覧の営業時間「10:00 – 22:00（最終受付21:00）」と特商法の「営業時間 9:00～21:00」が食い違う → 両方を hours_memo に書き hold
・キャンペーンの期限「2026年7月31日まで」は確認日（2026-12-25）より前 → campaign には入れず、fee/trial の memo に書く
使い方：python3 scripts/verify/off1_gymcube.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://gym-cube.com"; G = B + "/gym"; PR = B + "/price"; TK = B + "/tokutei"
IMG = B + "/wp-content/themes/gym-cube/img/price/202606/price.webp"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/gymcube_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def raw(u): return open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()
def lines(u): return [l for l in text(raw(u)).split("\n") if l.strip()]

GL = lines(G); PL_ = lines(PR); PS = " | ".join(PL_); TL = lines(TK); TS = " | ".join(TL)
assert "img/price/202606/price.webp" in raw(PR)
assert "1セッションの時間は45分になります。60分、90分コースもご案内可能です。" in PS
assert "体験レッスン+ | カウンセリング(60分) | 5,500 | 円 | → | 0円 | 入会金 | 22,000 | 円 | → | 0円 | 2026年7月31日まで | 当日入会されたお客様に適用させて頂きます。" in PS
pm = re.search(r"\| 支払い方法について \| ([^|]+) \|", TS); th = re.search(r"\| 営業時間 \| ([^|]+) \|", TS)
MEMO_IMG = f"画像から書き写し：{IMG}"
PLANS = [{"label": f"月額{n}回 60分 {p:,}円（税込）（1回あたり{p // n:,}円）", "count": n, "minutes": 60, "price": p, "memo": MEMO_IMG}
         for n, p in ((2, 17600), (4, 30800), (8, 52800), (12, 66000))]
EXP = "キャンペーンの記載は「2026年7月31日まで 当日入会されたお客様に適用させて頂きます。」（確認日時点で期限切れの表示のまま）"

def store(p, u):
    slug = p.split("/")[-1]; nm = {"gotanda": "五反田店", "roppongi": "六本木店", "omotesando": "表参道店"}[slug]
    i = max(n for n, l in enumerate(GL) if l == nm and n + 1 < len(GL) and GL[n + 1].startswith("東京都"))
    o = {"src": G, "price_src": PR, "trial_src": PR, "name": nm}
    o["address"] = GL[i + 1]
    o["access"] = GL[i + 2].strip("()（）")
    o["hours"] = GL[i + 3].replace("営業時間: ", "") + GL[i + 4]
    o["closed"] = None
    o["address_memo"] = "公式の住所は番地まで（建物名・部屋番号の記載なし）"
    o["hours_memo"] = f"公式の中で営業時間が食い違う：店舗情報（/gym）は「{o['hours']}」、特定商取引法表記（/tokutei）の営業時間は「{th.group(1)}」。どちらが正しいかは決めていない"
    o["hold"] = f"公式の中で営業時間が食い違う（店舗情報 {o['hours']}／特商法 {th.group(1)}）"
    o["plans"] = PLANS
    o["plans_memo"] = "月額プランの金額・回数・60分は料金ページの画像だけ。本文は「1セッションの時間は45分になります。60分、90分コースもご案内可能です。」"
    o["fee"] = {"text": "入会金 22,000円→0円（当日入会されたお客様に適用）", "prices": [22000, 0], "memo": EXP}
    o["trial"] = {"text": "体験レッスン+カウンセリング(60分) 5,500円→0円（当日入会されたお客様に適用）", "prices": [5500, 0], "src": PR, "memo": EXP}
    o["payment"] = {"text": pm.group(1) + "（特定商取引法表記）", "kinds": ["クレジットカード", "銀行振込"], "src": TK}
    o["rental"] = {"text": "ウェア、タオル、お水は無料貸し出ししているので、毎回手ぶらでOK（店舗情報）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": G} \
        if "ウェア、タオル、お水は無料貸し出ししているので、毎回手ぶらでOK。" in GL else None
    return o

out = {"brand": "gymcube", "checked": "2026-12-25", "list_url": G, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(p, u)
# tomomi-2 1585976820086603887：店舗情報と特商法が食い違うときは店舗情報を採る → 公開候補。入会金・体験の0円は 2026/7/31 で期限切れ → 通常価格だけ
for _o in out["stores"].values():
    if (_o.get("hold") or "").startswith("公式の中で営業時間が食い違う"):
        _o.pop("hold"); _o["hours_memo"] = "店舗情報（/gym）の「10:00 – 22:00（最終受付21:00）」を採る（特商法の 9:00～21:00 は運営者の表記。店舗情報と特商法が食い違うときは店舗情報：tomomi-2 1585976820086603887）"
    for _k, _n in (("fee", 22000), ("trial", 5500)):
        if _o.get(_k) and _n in _o[_k].get("prices", []):
            _o[_k]["prices"] = [_n]; _o[_k]["text"] = re.sub(r"→0円（当日入会されたお客様に適用）", "", _o[_k]["text"]); _o[_k]["memo"] = "0円のキャンペーンは2026年7月31日までで期限切れ（通常価格だけ載せる）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/gymcube.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["payment"]["text"])
