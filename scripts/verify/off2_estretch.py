#!/usr/bin/env python3
"""E-STRETCH GYM 区分②（代官山・大手町・心斎橋・白金台）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：e-stretch.jp
・店ごとの値：店舗ページ /shop/<店> の「アクセス・店舗情報」表（店舗名・住所・アクセス・営業時間・定休日）
・料金（全4店舗共通・税込・1回60分）：店舗ページ「料金」と /price/（2ヶ月全16回〜6ヶ月全48回・有効期限）。指名料（1回1,100円〜）はオプションなので除く
・入会金 33,000円（税込／税抜30,000円）。体験当日の入会で無料
・体験：初回体験 60分 3,300円（税込）。カウンセリング・姿勢分析のみは無料。体験当日の入会で体験料を全額キャッシュバック（実質0円）
・支払い：現金・各種クレジットカード（分割可）／レンタル：ウェア・タオルのレンタル一式1回300円・シューズ不要
使い方：python3 scripts/verify/off2_estretch.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://e-stretch.jp"; PR = f"{B}/price"; LIST = f"{B}/shop"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/estretch_g2.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u): return " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = page(PR)
for w in ("入会金は33,000円（税込／税抜30,000円）です。ただし初回体験当日にご入会いただいた場合は無料となり、あわせて初回体験料3,300円も全額キャッシュバックいたします。",
          "現金・各種クレジットカードに対応しています。分割払いも可能です。", "動きやすい服装のみ。シューズは必要ありません。ウェア・タオルのレンタル一式（1回300円）もご用意しています。"):
    assert w in pr, w
PL = []
LST = page(LIST)
out = {"brand": "estretch", "checked": "2026-12-25", "list_url": LIST, "common": {
    "price_src": PR,
    "fee": {"text": "入会金 33,000円（税込／税抜30,000円）。体験当日のご入会で無料", "prices": [33000, 0]},
    "trial": {"text": "初回体験 60分 3,300円（税込）。カウンセリング・姿勢分析のみは無料。体験当日のご入会で体験料を全額キャッシュバック（実質0円）", "prices": [3300, 0], "src": PR}, "trial_src": PR,
    "payment": {"text": "現金・各種クレジットカードに対応。分割払いも可能（回数は店舗またはLINEで相談）", "kinds": ["現金", "クレジットカード", "分割・ローン"], "src": PR},
    "rental": {"text": "ウェア・タオルのレンタル一式 1回300円。シューズ不要（着替えスペースあり）", "items": {"ウェア": "有料", "タオル": "有料"}, "src": PR}}, "stores": {}}
# 料金（/price/ のコース表：月数・全回数・税込・有効期限）
PL = []
for price, cnt, ex, per, lim in re.findall(r"([\d,]+) \| 円 \| 税込・全(\d+)回（税抜([\d,]+)円） \| 1回あたり ([\d,]+)円 \| 有効期限 (\d+ヶ月)", pr):
    mo = {16: 2, 24: 3, 32: 4, 48: 6}[int(cnt)]
    PL.append({"label": f"{mo}ヶ月コース 全{cnt}回 {price}円（税込・税抜{ex}円・1回あたり{per}円・1回60分・有効期限{lim}）", "count": int(cnt), "minutes": 60, "price": int(price.replace(",", ""))})
assert [q["price"] for q in PL] == [158400, 224400, 281600, 396000], PL
out["common"]["plans"] = PL
for p, u in cfg["stores"].items():
    s = page(u)
    m = re.search(r"ACCESS \| アクセス・店舗情報 \| 店舗名 \| (.+?) \| 住所 \| 〒[\d-]+ \| (.+?) \| アクセス \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| ", s)
    nm, addr, acc, hrs, cl = m.groups()
    assert "全4店舗共通・税込価格。1回60分のセッションです。" in s and "※お支払いは現金・各種クレジットカード（分割可）。" in s and "※ウェア・タオルのレンタル一式1回300円、シューズ不要。" in s
    for q in PL: assert f"全{q['count']}回 | {q['price']:,} | 円（税込）" in s, (u, q)
    assert addr in LST, (u, addr)  # 店舗一覧の住所と同じ
    out["stores"][p] = {"src": u, "name": nm.replace("E-STRETCH GYM ", ""), "address": addr, "access": acc.replace(" | ", "／"), "hours": hrs, "closed": cl}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/estretch.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p, o)
for q in PL: print(q)
