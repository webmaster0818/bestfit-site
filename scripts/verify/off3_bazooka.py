#!/usr/bin/env python3
"""STUDIO BAZOOKA（/gyms/bazooka/*）の公式の値を書き写す（区分③やり直し）。
公式：www.studiobazooka.com。各店舗ページの「店舗情報」（住所・営業時間・休日・最寄駅）と「CAMPAIGN」、/course（ご利用方法・入会金・無料サービス）、/plan（スタンダードプラン）、/access（店舗一覧）。
・セッション数ごとの金額（16/32/48セッション等）は画面の文字に無い（ご利用例は画像）。文字は「1セッションあたり¥5,500〜」「1セッション30分・1日2セッション（60分）から」のみ
・入会金33,000円。体験料11,000円（体験キャンペーン 毎月先着で5,500円、入会金半額／乗り換えキャンペーンは入会金0円）
・支払い：/plan に「分割払い可能（店舗へ対応可否ご確認ください）」のみ。無料サービスにバスタオル・フェイスタオル等（店舗毎に異なる場合あり）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.studiobazooka.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
co = rd("www_studiobazooka_com_course_.html"); pl = rd("www_studiobazooka_com_plan_.html"); lst = rd("www_studiobazooka_com_access_.html")
assert "別途、入会金は | 33,000 | 円がかかります。" in co and "１セッションあたり、30 | 分" in co
assert "​1セッションあたり¥5,500〜" in pl and "分割払い可能（店舗へ対応可否ご確認ください）" in pl
assert "無料サービス | バスタオル​ | ミネラルウォーター | フェイスタオル | プロテイン" in co
out = {"brand": "bazooka", "list_url": B + "access", "common": {"price_src": B + "plan",
    "plans": [{"label": "スタンダードプラン 1セッション（30分）あたり¥5,500〜（ご利用は1日2セッション＝60分から。税込・税別の表記なし）", "count": 1, "minutes": 30, "price": 5500,
               "memo": "セッション数ごとの金額は公式では画像（ご利用例）のみで文字に無い。税込・税別の表記なし"}],
    "plans_unlisted": "16・32・48セッション等の金額は公式に記載なし（2026-12-25 /course・/plan をブラウザで描画して確認：「ご利用例 48セッションをご購入の方」の下は空で、金額の文字も画像も無い）",
    "fee": {"text": "入会金33,000円（体験キャンペーンで半額、乗り換えキャンペーンで0円）", "prices": [33000, 0], "src": B + "course"},
    "trial": {"text": "体験料11,000円（体験キャンペーン：毎月先着で5,500円）", "prices": [11000, 5500], "src": B + "course"}, "trial_src": B + "course",
    "payment": {"text": "分割払い可能（店舗へ対応可否ご確認ください）", "kinds": ["分割・ローン"], "src": B + "plan"}, "payment_src": B + "plan",
    "rental": {"text": "無料サービス：バスタオル・ミネラルウォーター・フェイスタオル・プロテイン（※店舗毎にサービス内容が異なる場合あり）。ウェア・シューズの記載なし", "items": {"タオル": "無料"}, "src": B + "course"}, "rental_src": B + "course"},
    "stores": {}}
PG = {"jiyugaoka": "jiyugaoka_", "toritsuuniv": "toritsudai", "shibuya": "shibuya_", "nakano": "nakano-kita_"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bazooka.json"), encoding="utf-8"))["stores"]):
    k = PG[p.split("/")[-1]]; s = rd(f"www_studiobazooka_com_{k}.html")
    m = re.search(r"ACCESS \| 店舗情報 \| (\S+店) \| 〒[\d\-]+ \| (.+?) \| Tel：(?: \| )?[\d\-]+ \| 営業時間：(.+?) \| ※時間外応相談 \| 休日： \| (.+?) \| 最寄駅： \| (.+?) \| 駐車場：", s)
    nm, ad, hr, cl, ac = m.groups()
    c = re.search(r"CAMPAIGN \| \S+のお得なキャンペーン情報 \| (.+?) \| 詳しくは、お気軽に店舗までお問い合わせください！", s).group(1)
    sen = re.search(r"毎月先着 \| (\d+) \| 名", c).group(1)
    cp = f"体験キャンペーン（毎月先着{sen}名）体験料11,000円→5,500円・入会金33,000円→半額／乗り換えキャンペーン 体験料11,000円→5,500円・入会金33,000円→0円（乗り換えの条件を満たす方に限る）"
    assert "体験料 | 11,000 | 円 | → | 5,500 | 円 | 入会金 | 33,000 | 円 | → | 半額" in c and "入会金 | 33,000 | 円 | → | 0 | 円" in c
    o = {"src": B + k.rstrip("_"), "name": nm, "address": ad.replace(" | ", " "), "access": ac.replace("　", " "), "hours": hr + "（※時間外応相談）", "closed": cl,
         "campaign": {"text": cp, "src": B + k.rstrip("_"), "until": None}}
    if "新規のお客様の受付を制限" in c:
        o["campaign"]["text"] += "。※現在、中野店は新規のお客様の受付を制限（ご入会はキャンセル待ち）"
        o["hours_memo"] = "店舗ページのキャンペーン欄に「現在、中野店は新規のお客様の受付を制限しております」「ご入会はキャンセル待ち」とある"
    if k == "nakano-kita_": o["access_memo"] = "店舗一覧（/access）では「JR線「中野駅」 徒歩7分」"
    out["stores"][p] = o
# 受付状況（tomomi-2 1585955201142095963：公開時に載せる）
_n = " | ".join(text(open(os.path.join(SRC, "pages", "www_studiobazooka_com_nakano-kita_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
assert "中野店は新規のお客様の受付を制限" in _n and "キャンセル待ち" in _n
out["stores"]["/gyms/bazooka/nakano"]["notice"] = {"text": "現在、新規のお客様の受付を制限中（入会はキャンセル待ちでの案内）", "src": "https://www.studiobazooka.com/nakano-kita"}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bazooka.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", o["campaign"]["text"][:30])
