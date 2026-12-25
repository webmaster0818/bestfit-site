#!/usr/bin/env python3
"""グローバルフィットネス（/gyms/globalfitness/*）の公式の値を書き写す（区分③やり直し）。
公式：globalfitness.co.jp。店舗案内（メニュー）は /tokyo/ginza/ の銀座店のみ。料金は /counseling/ と銀座店ページ（同じ表）。
・入会金 ¥50,000（税込¥55,000）、毎月5名様迄30,000円OFFキャンペーン。トップは「入会金30,000円 ※体験当日入会で無料」
・Quick40分/Muscle60分/Special80分 × 月12・8・4・2回。表は「税抜（税込/1回あたり）」の並び
・体験レッスン5,000円（入会時キャッシュバック）。支払い：現金・銀行振込・クレジットカード、一括／分割払い対応
・渋谷店（松濤1-28-6）は店舗案内に無く、会社概要の所在地として載るのみ
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://globalfitness.co.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("globalfitness_co_jp_.html"); cs = rd("globalfitness_co_jp_counseling_.html"); gz = rd("globalfitness_co_jp_tokyo_ginza_.html"); co = rd("globalfitness_co_jp_company_.html")
tbl = cs[cs.find("プラン名 | Quick"):cs.find("オプション料金")]
PL = []
for n, seg in re.findall(r"(\d+)回コース/月 \| （税込/1回あたり） \| (.+?)(?= \| \d+回コース/月| \| $|$)", tbl + " | "):
    vals = re.findall(r"[（(]([\d,]+)円/[\d,]+円[）)]", seg)
    assert len(vals) == 3, seg
    for nm, mi, v in zip(("Quick", "Muscle", "Special"), (40, 60, 80), vals):
        PL.append({"label": f"{nm} {n}回コース/月（{mi}分/回）{v}円（税込）", "count": int(n), "minutes": mi, "price": int(v.replace(",", ""))})
assert len(PL) == 12 and "入会金 | ¥50,000（税込¥55,000） | ⇢毎月5名様迄入会金30,000円OFFキャンペーン実施中" in cs
assert "入会金 | 30,000 | 円 | ※体験当日入会で無料" in top and "体験レッスン | 5,000円 | ※入会時にキャッシュバック" in top
assert "支払い方法は、現金、銀行振込、クレジットカードそれぞれに対応しております。" in cs and "一括／分割払い対応、現金の他に銀行振込・クレジットカードもご利用可能です。" in cs
out = {"brand": "globalfitness", "list_url": B + "tokyo/ginza/", "common": {"price_src": B + "counseling/", "plans": PL,
    "fee": {"text": "入会金¥50,000（税込¥55,000）。毎月5名様迄入会金30,000円OFFキャンペーン実施中（料金ページ）。トップの料金欄は「入会金30,000円 ※体験当日入会で無料」",
            "prices": [55000, 25000, 0], "memo": "公式の中で表記が2つある（料金ページ：税込55,000円・30,000円OFF／トップ：30,000円・体験当日入会で無料）"},
    "trial": {"text": "体験レッスン5,000円（税込）。入会時に5,000円キャッシュバック（実質無料）", "prices": [5000, 0], "src": B + "tokyo/ginza/"}, "trial_src": B + "tokyo/ginza/",
    "payment": {"text": "現金・銀行振込・クレジットカード。一括／分割払い対応", "kinds": ["現金", "銀行振込", "クレジットカード", "分割・ローン"]}, "payment_src": B + "counseling/",
    "rental": {"text": "レンタルウェア、バスタオル、ハンドタオル、シャワールーム、アメニティは料金に含まれる（シューズの記載なし）", "items": {"ウェア": "無料", "タオル": "無料"}},
    "campaign": {"text": "毎月5名様迄入会金30,000円OFF／銀座店限定 体験5,000円を入会時に全額キャッシュバック（創業5周年キャンペーン）", "src": B + "tokyo/ginza/", "until": None}},
    "stores": {}}
m = re.search(r"店名 \| (.+?) \| 住所 \| (.+?) \| アクセスマップ \| 最寄駅 \| (.+?) \| 営業時間 \| (.+?) \| TEL", gz)
nm, ad, ac, hr = m.groups()
out["stores"]["/gyms/globalfitness/ginza"] = {"src": B + "tokyo/ginza/", "name": nm, "address": ad, "access": ac.replace(" | ", "／"), "hours": hr,
    "closed": "年中無休" if "年中無休" in hr else None,
    "access_memo": "公式の最寄駅欄は駅名のみ（徒歩分数の記載なし）",
    "address_memo": "公式の銀座店ページの住所は銀座3-11-19。当サイトの銀座1-15-13 VORT銀座RESIDENCE 303 は公式サイト（店舗案内・会社概要・料金ページ）に見当たらない。会社概要の略歴に「2020年 銀座2号店を中央区銀座に2店舗目オープン」とあるが住所の記載なし",
    "hours_memo": "会社概要の営業時間は「7：00～24：00（最終セッション22：30～）」。銀座店ページは10:00〜23:00（年中無休）"}
assert "東京都渋谷区松濤1-28-6-201" in co
out["stores"]["/gyms/globalfitness/shibuya"] = {"status": "closed", "src": B + "tokyo/ginza/", "evidence": "公式の店舗案内：グローバルフィットネス銀座店（メニューの店舗案内・フッターとも銀座店のみ）",
    "memo": "公式サイトの店舗案内に渋谷店が無い（2026-12-25確認）。松濤1-28-6 VORT渋谷松濤RESIDENCE 201 は会社概要の所在地・個人情報の問い合わせ先として載るのみで、店舗としての案内（営業時間・アクセス）は無い。サイトのタイトルには「銀座・渋谷松濤のプライベートジム」とある。閉店の告知は保存したページに無い"}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/globalfitness.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"], q["price"]) for q in PL][:3])
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"))
