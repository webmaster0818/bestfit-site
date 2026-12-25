#!/usr/bin/env python3
"""HEB GYM（/gyms/hebgym/*）の公式の値を書き写す（区分③やり直し）。当サイト1店舗（西宮店＝住所は尼崎市東園田町）。
公式：heb-gym.com（1ページ構成：料金プラン・入会金・無料体験・店舗一覧〔塚口・沖縄那覇・垂水・園田〕・FAQ）
・当サイトの「西宮店」の住所（尼崎市東園田町5丁目33-2）は公式の「パーソナルジム HEB GYM 園田店」。公式の店名は園田店
・パーソナルトレーニング 月4回33,000円・月6回46,800円・月8回60,000円・単発10,000円（税込）。パーソナルストレッチは除く（那覇・塚口・垂水店のみ）
・入会金33,000円（園田店・沖縄那覇店のみ0円）。無料体験0円（約60分）。最寄駅・支払い方法・レンタルの記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://heb-gym.com/"
top = " | ".join(text(open(os.path.join(SRC, "pages", "heb-gym_com_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def num(x): return int(x.replace(",", ""))
PL = [{"label": f"パーソナルトレーニング 月{c}回 {p}円（税込）", "count": int(c), "minutes": None, "price": num(p)} for c, p in re.findall(r"パーソナルトレーニング 月(\d)回 \| ¥([\d,]+)（税込）", top)]
p = re.search(r"【単発利用】 \| パーソナルトレーニング \| ¥([\d,]+)（税込）", top).group(1)
PL.append({"label": f"単発利用 パーソナルトレーニング {p}円（税込）", "count": 1, "minutes": None, "price": num(p)})
assert len(PL) == 4, PL
assert "【入会金】 | ¥33,000（税込） | 園田店 沖縄那覇店のみ0円！！ | 【無料体験】 | ¥0" in top and "所要時間：約60分" in top
assert "A 動きやすい服装のみで大丈夫です。シューズは保管可能です。" in top
m = re.search(r"パーソナルジム HEB GYM　(園田店) \| 〒[\d\-]+ \| (.+?) \| \[営業時間\] \| (.+?) \| (.+?) \| \[定休日\] (\S+) \|", top)
lst = "・".join(re.findall(r"パーソナルジム HEB GYM\s*(\S+店)", top))
out = {"brand": "hebgym", "list_url": B, "common": {}, "stores": {"/gyms/hebgym/nishinomiya": {
    "src": B, "name": "パーソナルジム HEB GYM " + m.group(1), "name_mismatch": True,
    "name_memo": "当サイトの店名「西宮店」は公式の店舗一覧（" + lst + "）に無い。当サイトの住所（尼崎市東園田町5丁目33-2）は公式の「園田店」",
    "address": m.group(2), "address_memo": "公式は「兵庫県尼崎市東園田町5-33-2」（建物名・部屋番号なし）。当サイトは「ペンタゴラ106」付き",
    "access": "", "access_memo": "公式に最寄駅の記載なし",
    "hours": m.group(3) + "／" + m.group(4), "closed": m.group(5),
    "price_src": B, "plans": PL, "plans_memo": "パーソナルストレッチ（那覇・塚口・垂水店のみ）は除いた",
    "fee": {"text": "入会金 ¥33,000（税込）。園田店・沖縄那覇店のみ0円", "prices": [33000, 0], "src": B},
    "trial": {"text": "無料体験 ¥0（カウンセリング・姿勢チェック・ストレッチ体験・トレーニング体験／約60分）", "prices": [0], "src": B}, "trial_src": B,
    "payment": None, "payment_memo": "公式に支払い方法の記載なし",
    "rental": None, "rental_memo": "レンタルの記載なし（持ち物は「動きやすい服装のみで大丈夫」「シューズは保管可能」）"}}}
# tomomi-2 1585966832647413781：店名は「園田店」。所在地は尼崎市（西宮市ではない）
_o = out["stores"]["/gyms/hebgym/nishinomiya"]
_o["name"] = "園田店"; _o["name_memo"] = "公式は「パーソナルジム HEB GYM 園田店」。店名の欄は「園田店」だけにする（ジム名と重ねない）。URL（/nishinomiya）は今のまま"
_o["city"] = "尼崎市"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/hebgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/hebgym/nishinomiya"]; print(o["name"], o["address"], "|", o["hours"], o["closed"], [(q["count"], q["price"]) for q in PL], lst)
