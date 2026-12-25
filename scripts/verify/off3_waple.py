#!/usr/bin/env python3
"""WAPLE（/gyms/waple/*）の公式の値を書き写す（区分③やり直し）。
公式：waple.jp。店舗ページ /<店>.php（店舗詳細：住所・営業時間・定休日・アクセス、料金表、よくある質問の支払い）
・料金：月4回 税込39,160円／月8回 税込73,920円（キャンペーン期間中の入会で永久割引 税込69,520円）／月12回 税込99,000円。全コース50分
・入会金33,000円→0円、体験トレーニング5,500円→0円（キャンペーン期間中・店舗により異なる場合あり）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://waple.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).replace("\xa0", " ").split("\n"))
def n(x): return int(x.replace(",", ""))
out = {"brand": "waple", "list_url": B, "common": {}, "stores": {}}
for p, k in (("/gyms/waple/totsuka", "totsuka"), ("/gyms/waple/nakano", "nakano")):
    s = rd(f"waple_jp_{k}_php.html")
    m = re.search(r"\| ([^\s|]+?店)の店舗詳細 \| アクセス \| 住所 \| (?:〒)?[\d\-]+ (.+?) \| (.+?) \| 電話番号 \| .+? \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| アクセス \| (.+?) \| (?:戸塚駅東口|セブン)", s)
    nm, a1, a2, hr, cl, ac = m.groups()
    tb = s[s.find(nm + "の料金 | 料金表 | "):s.find("※トレーニング時間は全コース50分間です。")]
    m4 = re.search(r"月 \| 4 \| 回コース \| 1回あたり \| ¥[\d,]+- \| \(税込 ¥[\d,]+-\) \| 合計 ¥[\d,]+- \| \(税込 ¥([\d,]+)-\)", tb)
    m8 = re.search(r"月 \| 8 \| 回コース \| 1回あたり ¥[\d,]+-\(税込 ¥[\d,]+-\) \| 合計 ¥[\d,]+-\(税込 ¥([\d,]+)-\) \| 1回あたり \| ¥[\d,]+- \| \(税込 ¥[\d,]+-\) \| 合計 ¥[\d,]+- \| \(税込 ¥([\d,]+)-\) \| キャンペーン期間中の \| ご入会で \| 永久割引", tb)
    m12 = re.search(r"月 \| 12 \| 回コース \| 1回あたり \| ¥[\d,]+- \| \(税込 ¥[\d,]+-\) \| 合計 ¥[\d,]+- \| \(税込 ¥([\d,]+)-\)", tb)
    PL = [{"label": f"月4回コース 合計 税込¥{m4.group(1)}（50分）", "count": 4, "minutes": 50, "price": n(m4.group(1))},
          {"label": f"月8回コース 合計 税込¥{m8.group(1)}（50分）", "count": 8, "minutes": 50, "price": n(m8.group(1))},
          {"label": f"月12回コース 合計 税込¥{m12.group(1)}（50分）", "count": 12, "minutes": 50, "price": n(m12.group(1))}]
    assert "入会金 | 33,000円 | → | 0 | 円 | （キャンペーン期間中！！） | 体験トレーニング | 5,500円 | → | 0 | 円 | （キャンペーン期間中！！）" in s
    pay = re.search(r"どのようなお支払い方法がありますか？ \| (.+?) \| (※体験トレーニングのお支払いのみ.+?) \|", s)
    assert "上下ウェア・シューズ・ミニタオル・ミネラルウォーターを無料でご提供しています" in s
    out["stores"][p] = {"src": B + f"{k}.php", "name": "WAPLE " + nm, "address": a1 + " " + a2, "access": ac.replace(" | ", "／") if k == "totsuka" else ac.replace(" | ", ""),
        "hours": hr, "closed": cl, "price_src": B + f"{k}.php", "plans": PL,
        "fee": {"text": "入会金 33,000円→0円（キャンペーン期間中！！）", "prices": [33000, 0]},
        "trial": {"text": "体験トレーニング 5,500円→0円（キャンペーン期間中！！）", "prices": [5500, 0], "src": B + f"{k}.php"},
        "payment": {"text": pay.group(1) + pay.group(2) + "。クレジットカードを用いた分割払い可", "kinds": ["クレジットカード", "電子マネー", "交通系IC", "銀行振込", "分割・ローン"]},
        "rental": {"text": "上下ウェア・シューズ・ミニタオル・ミネラルウォーターを無料で提供", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}},
        "campaign": {"text": f"キャンペーン期間中のご入会で月8回コース永久割引（合計 税込¥{m8.group(2)}）／入会金33,000円→0円／体験トレーニング5,500円→0円（※キャンペーン内容は店舗により異なる場合がございます）", "src": B + f"{k}.php", "until": None}}
out["stores"]["/gyms/waple/totsuka"]["address_memo"] = "公式は「吉倉橋ビル2-1」（当サイトは吉倉橋ビル201）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/waple.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), [q["price"] for q in o["plans"]], o["payment"]["text"][:60])
