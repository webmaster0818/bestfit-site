#!/usr/bin/env python3
"""Rprecious（/gyms/rprecious/*）の公式の値を書き写す（区分③やり直し）。
公式：rprecious.com（トップの「店舗情報」に全店の住所・最寄り・営業時間、料金・支払い・レンタル・体験は全店共通）
・料金：クイックコース 87,120円（50分×8回・1ヶ月・入会金22,000円）／ダイエットコース 174,240円（50分×16回・2ヶ月）／ボディメイクコース 251,240円（50分×24回・3ヶ月）
・体験：カウンセリング＆体験トレーニング 5,000円（当日入会で無料）。支払い：銀行振込・クレジットカード（VISA・Masterのみ、分割可）・ローン分割
・レンタル：ウェア・タオル 500円/回・3,000円/月
・高崎店・川口店はトップの店舗情報・STUDIO LIST に無い（川口店は予約フォームの選択肢にだけ残る）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "https://rprecious.com/"
s = " | ".join(text(open(os.path.join(SRC, "pages", "rprecious_com_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
info = s[s.find("店舗情報 | 氷川参道本店"):]
ST = {}
for m in re.finditer(r"(?:^|\| )(\S+店) \| 〒[\d\-]+ \| (.+?) \| (.+?) \| (.+?) \| 営業時間 : (.+?) \| MAP", info):
    ST[m.group(1)] = {"address": m.group(2) + " " + m.group(3), "access": m.group(4), "hours": m.group(5)}
NAME = {"honten": "氷川参道本店", "omiya": "大宮西口店", "urawa": "浦和店", "kawagoe": "川越クレアモール店", "kumagaya": "熊谷店", "takasaki": "高崎店", "kawaguchi": "川口店"}
LIST = "・".join(re.findall(r"\| (\S+店)(?= \| 〒)", info))
out = {"brand": "rprecious", "list_url": T, "common": {"price_src": T,
    "plans": [{"label": "クイックコース 87,120円（50分×8回・1ヶ月。入会金22,000円が別途）", "count": 8, "minutes": 50, "price": 87120},
              {"label": "ダイエットコース 174,240円（50分×16回・2ヶ月・リバウンドサポート3ヶ月付き）", "count": 16, "minutes": 50, "price": 174240},
              {"label": "ボディメイクコース 251,240円（50分×24回・3ヶ月・リバウンドサポート3ヶ月付き）", "count": 24, "minutes": 50, "price": 251240}],
    "fee": {"text": "クイックコースは入会金22,000円。ダイエット・ボディメイクコースは入会金の記載なし（「入会キャンペーン」の表示あり）", "prices": [22000, 0], "memo": "入会キャンペーンの内容は画面の文字では読めない"},
    "trial": {"text": "カウンセリング＆体験トレーニング（約2時間）5,000円（当日入会で無料）", "prices": [5000, 0], "fix": "5,000円を主にし、「当日入会で無料」を添える"},
    "payment": {"text": "銀行振込・クレジットカード（VISA・Masterのみ、分割可）・ローン分割", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"]},
    "rental": {"text": "ウェア・タオルレンタル 500円/回・3,000円/月（シューズの記載なし）", "items": {"ウェア": "有料", "タオル": "有料"}}},
    "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/rprecious.json"), encoding="utf-8"))["stores"]):
    n = NAME[p.split("/")[-1]]
    if n not in ST:
        memo = f"公式トップの店舗情報・STUDIO LIST（{LIST}）に{n}が無い（2026-12-25確認）"
        if n == "川口店": memo += "。トップの予約フォームの一つに「川口店」の選択肢だけが残る"
        out["stores"][p] = {"status": "closed", "src": T, "evidence": "公式の店舗情報：" + LIST, "memo": memo}; continue
    o = {"src": T, "name": n, **ST[n]}; o["closed"] = None
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rprecious.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), o.get("memo", "")[:60])
