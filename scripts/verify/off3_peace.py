#!/usr/bin/env python3
"""BodymakeGym Peace（/gyms/peace/*）の公式の値を書き写す（区分③やり直し）。
公式：www.bodymakegympeace.com/lp/（1ページのLP。アクセス欄に全5店、料金システム・入会の流れ・よくあるご質問）
・ライト（週1回50分）8回114,400円〜／ベーシック（週2回50分）16回205,920円〜／コンプリート（週2回80分）16回308,880円〜、ペア2種。入会金一律33,000円（税込）
・営業時間は「朝7時～夜23時まで営業」（全店共通の表記）。定休日の記載なし
・無料カウンセリング時に無料体験（事前申込）。支払い：銀行振り込み・クレジット決済（分割もあり）、月謝払い・継続課金も相談可
・シューズ無料レンタル（ウェアは持参）
・料金ページ peace.hp.peraichi.com/price は「各店舗5名様限定 入会キャンペーン実施中」の文字のみで、金額は画像（画面の文字では読めない）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; L = "https://www.bodymakegympeace.com/lp/"; PR = "https://peace.hp.peraichi.com/price"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
s = rd("www_bodymakegympeace_com_lp_.html")
def num(x): return int(x.replace(",", ""))
PL = []
for lab, freq, mins, nxt in (("ライトプラン", "週1回50分", 50, "ベーシックプラン"), ("ベーシックプラン", "週2回50分", 50, "コンプリートプラン"),
                              ("コンプリートプラン", "週2回80分", 80, "ペア・ベーシックプラン"), ("ペア・ベーシックプラン", "週2回50分", 50, "ペア・コンプリートプラン"),
                              ("ペア・コンプリートプラン", "週2回80分", 80, "入会金")):
    i = s.find("| " + lab + " | " + freq); seg = s[i:s.find("| " + nxt + " |", i + 5)]
    assert i >= 0, lab
    for c, mo, p in re.findall(r"(\d+)回 \| \((\d+ヶ月)\) \| ([\d,]+) \| 円", seg):
        PL.append({"label": f"{lab}（{freq}）{c}回（{mo}）{p}円（税込）" + ("・2人分" if lab.startswith("ペア") else ""), "count": int(c), "minutes": mins, "price": num(p)})
assert "入会金 | 一律 33,000円" in s
assert "朝7時から夜23時 | までの営業" in s
out = {"brand": "peace", "list_url": L, "common": {"price_src": L, "plans": PL,
    "fee": {"text": "入会金 一律33,000円（税込）。ペアの場合はそれぞれに入会金。キャンペーン等でお得になる場合あり", "prices": [33000]},
    "trial": {"text": "無料カウンセリングに合わせて無料体験も希望される場合は事前に申し込み（無料体験）", "prices": [0], "src": L}, "trial_src": L,
    "payment": {"text": "原則 銀行振り込み・クレジット決済（分割もあり）。ほかに月謝払い・継続課金も相談可（Visa、Mastercard、JCB、American Express、Diners Club対応可能 ※分割はVISA、Mastercardのみ）",
                "kinds": ["銀行振込", "クレジットカード", "分割・ローン"]},
    "payment_src": L,
    "rental": {"text": "シューズとミネラルウォーターは無料、ウェアだけご持参でOK", "items": {"シューズ": "無料"}},
    "campaign": {"text": "各店舗5名様限定 入会キャンペーン実施中（内容・金額は料金ページの画像のみで、画面の文字では読めない）。LPにはモニター会員の特別価格（条件付き）もあり", "src": PR, "until": None},
    },
    "stores": {}}
acc = s[s.find("| 天神店 | 西鉄"):s.find("| Step1．")]
NAME = {"tenjin": "天神店", "hakata": "博多店", "nakagawa": "那珂川店", "kurume": "久留米店", "hiroshima": "広島店"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/peace.json"), encoding="utf-8"))["stores"]):
    n = NAME[p.split("/")[-1]]
    m = re.search(r"\| " + n + r" \| (.+?) \| 〒([\d\-]+) \| (.+?)(?= \| \S+店 \| | \|?$)", acc + " |")
    body = m.group(1); addr = m.group(3).strip(" |")
    parts = [x for x in body.split(" | ")]
    a = []; memo = []
    for i in range(0, len(parts)):
        x = parts[i]
        if x.startswith("※"): memo.append(x); continue
        if x.startswith("徒歩"): a[-1] += " " + x; continue
        a.append(re.sub(r"\s+", " ", x).strip())
    o = {"src": L, "name": n, "address": addr, "access": "／".join(a), "hours": "朝7時～夜23時まで営業", "closed": None,
         "hours_memo": "公式LPの「通いやすさへのこだわり」に全店舗共通として「朝7時～夜23時まで営業」。店舗別の営業時間・定休日の記載なし"}
    if memo: o["access_memo"] = "公式に「" + "・".join(memo) + "」"
    if n == "博多店":
        o["address_memo"] = "公式は「博多区博多駅南1丁目7-14 ボイス博多ビル608号」。当サイトは「博多駅前1-7-14」（区名なし・町名が駅前）。公式LPの他店に博多駅前1-7-14は無い"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/peace.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o.get("access_memo", ""))
