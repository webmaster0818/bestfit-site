#!/usr/bin/env python3
"""VEATM GYM AZABU（/gyms/veatm/azabujuban）の公式の値を書き写す（区分③やり直し・batch5）。
公式：gym.veatm.com/azabu/（トップに料金・体験・入会金・特典・住所・営業時間）、/plan-e/（選手育成プラン）、/commercial-law（特商法：支払い方法）
・ストレッチ料金は除く。最寄駅・定休日の記載なし（アクセス欄は地図のみ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://gym.veatm.com/azabu/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
t = rd("gym_veatm_com_azabu_.html"); pe = rd("gym_veatm_com_azabu_plan-e_.html"); cl = rd("gym_veatm_com_azabu_commercial-law.html")
a = re.search(r"〒106-0045 (.+?) \| (.+?) \| TEL", t)
o = {"src": B, "name": "VEATM GYM AZABU", "address": a.group(1) + " " + a.group(2)}
hh = re.search(r"営業時間\s+(\S+)｜スタッフアワー\s+(\S+)", t)
o["hours"] = hh.group(1); o["hours_memo"] = f"スタッフアワー {hh.group(2)}"; o["closed"] = None
o["access"] = None; o["access_memo"] = "公式のアクセス欄は地図のみで最寄駅・徒歩分の文字なし"
need(t, "※価格はすべて税込み表記です。")
PL = []
for c, p in re.findall(r"週\d回（月(\d+)回）50分・・・([\d,]+)円", t):
    PL.append({"label": f"個室ルームのパーソナルトレーニング 月{c}回 50分 {p}円（税込）", "count": int(c), "minutes": 50, "price": int(p.replace(",", ""))})
for c, p in re.findall(r"月(\d+)回　50分・・・([\d,]+)円", t):
    PL.append({"label": f"VIPプラン（VIPルーム貸切）月{c}回 50分 {p}円（税込）", "count": int(c), "minutes": 50, "price": int(p.replace(",", ""))})
for n, p in re.findall(r"(\d)枚 \| ([\d,]+)円", pe):
    PL.append({"label": f"選手育成プラン（コンテスト出場者限定）チケット{n}枚 {p}円（税込・50分/回）", "count": int(n), "minutes": 50, "price": int(p.replace(",", ""))})
need(t, "スタンダードルーム・・・3,300円 | VIPルーム・・・5,500円", "入会金 | 入会金 | 33,000円", "ウェア一式（上下・靴下）、シューズ、フェイスタオル、シャワー＆バスタオルセット、ミネラルウォーター、各種アメニティのご利用が無料", "無料レンタルのウェア・タオル・シューズをご用意しております")
need(cl, "お支払い方法 | カード決済・現金決済・口座振替")
out = {"brand": "veatm", "list_url": B, "common": {"price_src": B + "#price", "plans": PL, "plans_memo": "トレーナー指名料1,100円/1セッションが別途",
    "fee": {"text": "入会金33,000円（税込）", "prices": [33000]},
    "trial": {"text": "カウンセリング＆体験トレーニング60分：スタンダードルーム3,300円・VIPルーム5,500円（税込）", "prices": [3300, 5500], "src": B + "#price"}, "trial_src": B + "#price",
    "payment": {"text": "カード決済・現金決済・口座振替（月会費はカード決済、都度利用はカード・現金）", "kinds": ["クレジットカード", "現金", "口座振替"], "src": B + "commercial-law"}, "payment_src": B + "commercial-law",
    "rental": {"text": "ウェア一式（上下・靴下）、シューズ、フェイスタオル、シャワー＆バスタオルセット等が無料（体験も無料レンタル）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "#faq"}, "rental_src": B + "#faq"},
    "stores": {"/gyms/veatm/azabujuban": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/veatm.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, [(q["label"], q["price"]) for q in PL])
