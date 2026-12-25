#!/usr/bin/env python3
"""INRC（/gyms/inrc/*）の公式の値を書き写す（区分③やり直し）。1店舗（王子）。
公式：intlnrc.com /facility-information-and-access/（施設案内：王子駅から徒歩3分・王将右横の階段の3階）、/price/（料金・入会金）、/trial/（無料体験）、トップのQ&A（支払い・持ち物）
・公式に番地・営業時間・定休日の記載なし（住所は「王子駅から徒歩３分」「王将さん右横の階段を上って、３階正面」のみ）
・月額 45分/60分/90分×月2・4・6回、回数券 1回券・11回券（有効期限5カ月）。税込。ペアトレーニングの追加料金は除く
・入会金11,000円（公式サイト限定：無料カウンセリング／無料体験当日の入会で無料）。無料体験（30分/50分/80分）
・/price/ は同じ表が2回（PC/スマホ用）出るため1つ目を採る
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://intlnrc.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "intlnrc_com_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
fa = rd("facility-information-and-access_.html"); pr = rd("price_.html"); top = rd(".html"); tr = rd("trial_.html")
def num(x): return int(x.replace(",", ""))
Z = str.maketrans("０１２３４５６７８９", "0123456789")
pr1 = pr[pr.find("～月額プラン～"):pr.find("～ペアトレーニング～")]
PL = []
mon = pr1[:pr1.find("～回数券プラン～")]; tic = pr1[pr1.find("～回数券プラン～"):]
for seg, kind in ((mon, "月額"), (tic, "回数券")):
    for nm, mn, body in re.findall(r"(ショートコーディネーション|スタンダード|プレミアム) -(\d+)分- \| (.*?)(?= \| (?:ショートコーディネーション|スタンダード|プレミアム) -|$)", seg):
        if kind == "月額":
            for c, p in re.findall(r"月(\S)回コース \| ¥([\d,]+)\(", body):
                c = int(c.translate(Z)); PL.append({"label": f"月額プラン {nm}（{mn}分）月{c}回コース {p}円（税込）", "count": c, "minutes": int(mn), "price": num(p)})
        else:
            for c, p in re.findall(r"(\S+?)回券 \| ¥([\d,]+)", body):
                c = int(c.translate(Z)); PL.append({"label": f"回数券プラン {nm}（{mn}分）{c}回券 {p}円（税込）" + ("（有効期限5カ月）" if c == 11 else ""), "count": c, "minutes": int(mn), "price": num(p)})
assert len(PL) == 15, PL
assert "入会金　￥11,000 | 特典１ | 【公式サイト限定】 | 無料カウンセリングまたは無料体験当日のご入会で、入会金が無料になります！" in pr and "※価格は全て税込になります。" in pr
assert "無料体験セッション | ３つのコースから選べる無料体験セッション！" in tr
assert "現金、クレジットカードをご利用いただけます。 | ※クレジットカードは、回数券プランの５万円以上のコースにはご利用できませんので、ご了承ください。" in top
assert "トレーニングウェアとインシューズ、タオルをお持ちください。" in top
assert "王子駅から徒歩３分の場所にあります。 | 王将さん右横の階段を上って、３階正面が当店になります。" in fa
out = {"brand": "inrc", "list_url": B, "common": {}, "stores": {"/gyms/inrc/oji": {
    "src": B + "facility-information-and-access/", "name": "INRC", "name_memo": "公式は1店舗のみ（王子のパーソナルトレーニングジム INRC）で「王子店」の表記なし",
    "address": "", "address_memo": "公式に番地の記載なし（施設案内は「王子駅から徒歩３分の場所にあります。王将さん右横の階段を上って、３階正面が当店になります。」のみ）",
    "access": "王子駅から徒歩３分", "hours": "", "closed": None, "hours_memo": "公式に営業時間・定休日の記載なし（キャンセル受付は前日22:30まで）",
    "price_src": B + "price/", "plans": PL, "plans_memo": "ペアトレーニング（+1人・+2人の追加料金）は除いた",
    "fee": {"text": "入会金 ￥11,000（税込）。公式サイト限定：無料カウンセリングまたは無料体験当日のご入会で入会金無料", "prices": [11000, 0], "src": B + "price/"},
    "trial": {"text": "無料体験セッション（30分／50分／80分の3コース）", "prices": [0], "src": B + "trial/"}, "trial_src": B + "trial/",
    "payment": {"text": "現金、クレジットカード（回数券プランの5万円以上のコースはクレジットカード不可）", "kinds": ["現金", "クレジットカード"], "src": B},
    "rental": None, "rental_memo": "レンタルの記載なし（体験の持ち物：トレーニングウェアとインシューズ、タオル）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/inrc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"][:22], q["price"]) for q in PL])
