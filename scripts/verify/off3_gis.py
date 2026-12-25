#!/usr/bin/env python3
"""パーソナルトレーニングジム・整体gis飯田橋（/gyms/gis/*）の公式の値を書き写す（区分③やり直し）。1店舗。
公式：getinshape21.com（トップに料金表・共通料金・支払い・住所・最寄り駅・営業時間）、/price/*（各コースの詳細・レンタル）
・定額制ショート（30分）月額40,000円、定額制基本（60分）月額66,000円、回数券30分/60分/90分の8回・12回。税込
・初回トレーニング体験（2回）10,000円、入会金20,000円。現金またはクレジットカード
・営業時間はアクセス欄「24時間営業（当日22時～翌7時の予約は17時までの受付）」、本文の見出しには「営業時間が6時-24時」→ hours_memo。定休日の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://getinshape21.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("getinshape21_com_.html")
def num(x): return int(x.replace(",", ""))
seg = top[top.find("system | システム・料金表"):top.find("共通料金のご案内")]
PL = []
for nm, mn, p in re.findall(r"(定額制\S+コース)（(\d+)分） \|[^¥]*?回数 \| 金額 \| 月額制 \| ([\d,]+)円", seg):
    PL.append({"label": f"{nm}（{mn}分）月額制 {p}円（税込）", "count": None, "minutes": int(mn), "price": num(p)})
for nm, mn, body in re.findall(r"(回数券\S+コース)（(\d+)分） \|.*?回数 \| 金額 \| 単価 \| (.*?) \| 詳細はこちら", seg):
    for c, p in re.findall(r"(\d+|８)回 \| ([\d,]+)円 \| [\d,]+円", body):
        c = int(c.replace("８", "8"))
        PL.append({"label": f"{nm}（{mn}分）{c}回 {p}円（税込）", "count": c, "minutes": int(mn), "price": num(p)})
assert len(PL) == 8, PL
assert "初回トレーニング体験（２回） | 10,000円 | 入会金 | 20,000円 | カウンセリング | 無料 | 詳細はこちら | ※料金は税込表示です。 | ※各種カードに対応しています。" in top
assert "現金またはクレジットカードでのお支払いに対応しております。" in top
assert "トレーニングシャツ・ハーフパンツ・靴下・シューズ・タオルのほか、ドリンク・サプリメントがすべて無料。" in top
assert "営業時間が6時-24時！" in top
a = re.search(r"概要・アクセス \| 住所 \| 〒[\d\-]+ \| (.+?) \| 最寄り駅 \| (.+?) \| 営業時間 \| (.+?) \| (※.+?) \| お問い合わせ", top)
out = {"brand": "gis", "list_url": B, "common": {}, "stores": {"/gyms/gis/iidabashi": {
    "src": B, "name": "パーソナルトレーニングジム・整体gis飯田橋", "name_memo": "公式は1店舗のみ（gis飯田橋）",
    "address": re.sub(r"\s+", " ", a.group(1)), "access": a.group(2).replace(" | ", "／"),
    "hours": a.group(3) + "（" + a.group(4).replace("※ ", "") + "）", "closed": None,
    "hours_memo": "公式のアクセス欄は「24時間営業」、同じトップの本文見出しは「営業時間が6時-24時！」で食い違う。定休日の記載なし",
    "price_src": B, "plans": PL,
    "fee": {"text": "入会金 20,000円（税込）", "prices": [20000], "src": B},
    "trial": {"text": "初回トレーニング体験（2回）10,000円（税込）・カウンセリング無料", "prices": [10000], "src": B}, "trial_src": B,
    "payment": {"text": "現金またはクレジットカード（各種カードに対応）", "kinds": ["現金", "クレジットカード"], "src": B},
    "rental": {"text": "トレーニングシャツ・ハーフパンツ・靴下・シューズ・タオル、ドリンク・サプリメントがすべて無料", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/gis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/gis/iidabashi"]; print(o["address"], "|", o["access"], "|", o["hours"], "|", [(q["label"][:12], q["price"]) for q in PL])
