#!/usr/bin/env python3
"""TRALIA（/gyms/tralia/*）の公式の値を書き写す（区分③やり直し）。
公式：tralia-gym.com。店舗ページ /access/<店>/（アクセス欄：住所・最寄り駅・営業時間、こだわり欄：年中無休(※不定休有)）、/system/（料金・支払い・オプション）
・料金表は「シングル」「ペア」の2つ。ここではシングル（1対1）の月額プラン・回数券プラン・スペシャルプランを採る（ペアの表は人数あたりかの記載が読めないため除外）
・入会金33,000円⇨16,500円（限定キャンペーン：ご入会で入会金16,500円割引）、初回体験トレーニング・カウンセリング無料
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://tralia-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
sy = rd("tralia-gym_com_system_.html")
def n(x): return int(x.replace(",", ""))
single = sy[sy.find("シングル | ペア | 月額プラン"):]
single = single[:single.find("目標達成祝金 | 月額プラン")]  # ペアの表の手前まで
PL = []
mo = single[:single.find("回数券プラン")]
for c, b, s in re.findall(r"月(\d+)回 \| ([\d,]+) \| 円 \| 1回あたり [\d,]+円 \| ([\d,]+) \| 円", mo):
    PL.append({"label": f"月額プラン 月{c}回 Base（40分）{b}円", "count": int(c), "minutes": 40, "price": n(b)})
    PL.append({"label": f"月額プラン 月{c}回 Shape（60分）{s}円", "count": int(c), "minutes": 60, "price": n(s)})
tk = single[single.find("回数券プラン"):single.find("スペシャルプラン")]
for c, b, s in re.findall(r"\| (\d+)回 \| ([\d,]+) \| 円 \| [\d,]+円/月 \| ([\d,]+) \| 円", tk):
    PL.append({"label": f"回数券プラン {c}回 Base（40分）{b}円", "count": int(c), "minutes": 40, "price": n(b)})
    PL.append({"label": f"回数券プラン {c}回 Shape（60分）{s}円", "count": int(c), "minutes": 60, "price": n(s)})
sp = single[single.find("スペシャルプラン"):]
for c, b, s in re.findall(r"\| (\d+)回 \| ([\d,]+) \| 円 \| 1回あたり [\d,]+円 \| ([\d,]+) \| 円", sp):
    PL.append({"label": f"スペシャルプラン {c}回 ダイエットコース（40分）{b}円", "count": int(c), "minutes": 40, "price": n(b)})
    PL.append({"label": f"スペシャルプラン {c}回 ボディメイクコース（60分）{s}円", "count": int(c), "minutes": 60, "price": n(s)})
assert len(PL) == 18, len(PL)
assert "入会金： | 33,000円 | ⇨ 16,500円" in sy and "お支払い方法 | お支払い方法 | クレジットカード各種 | キャッシュレス決済 | 現金支払" in sy
assert "手ぶらセット | 1,250円 | ⇨ 1,100円 / 回" in sy and "ご入会で入会金16,500円割引 & | 初回体験トレーニング・カウンセリング無料" in sy
out = {"brand": "tralia", "list_url": B, "common": {"price_src": B + "system/", "plans": PL,
    "plans_memo": "公式の料金表にはシングル／ペアの2種類がある。ペア（例：月2回 Base 13,024円）は除外",
    "fee": {"text": "入会金：33,000円 ⇨ 16,500円（限定キャンペーン：ご入会で入会金16,500円割引）", "prices": [33000, 16500]},
    "trial": {"text": "初回体験トレーニング・カウンセリング無料（限定キャンペーン）", "prices": [0], "src": B + "system/"},
    "payment": {"text": "クレジットカード各種・キャッシュレス決済・現金支払", "kinds": ["クレジットカード", "キャッシュレス決済", "現金"]},
    "rental": {"text": "レンタルウェア・レンタルシューズ完備・レンタルタオル（店舗ページ）。オプション「手ぶらセット」1,250円⇨1,100円/回（料金ページ）", "items": {"ウェア": "あり", "シューズ": "あり", "タオル": "あり"}},
    "campaign": {"text": "限定キャンペーン：ご入会で入会金16,500円割引＆初回体験トレーニング・カウンセリング無料", "src": B + "system/", "until": None}},
    "stores": {}}
for p, k in (("/gyms/tralia/suitengu", "suitengu"), ("/gyms/tralia/kikukawa", "kikukawa")):
    s = rd(f"tralia-gym_com_access_{k}_.html")
    m = re.search(r"\| アクセス \| パーソナルジム TRALIA（トラリア）(\S+店) \| 〒[\d\-]+ \| (.+?) \| ([^|]*駅から徒歩[^|]+) \| 電話番号： \| .+? \| 営業時間：(.+?) \|", s)
    nm, ad, ac, hr = m.groups()
    assert "年中無休(※不定休有)" in s and "レンタルウェア | レンタルシューズ完備 | レンタルタオル" in s
    out["stores"][p] = {"src": B + f"access/{k}/", "name": "パーソナルジム トラリア " + nm, "address": ad.replace(" | ", " "), "access": ac.replace("、", "／"),
                        "hours": hr, "closed": "年中無休(※不定休有)"}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/tralia.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"))
print([(q["label"], q["price"]) for q in PL][:4])
