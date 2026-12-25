#!/usr/bin/env python3
"""B3FIT（/gyms/b3fit/*）の公式の値を書き写す（区分③やり直し）。
公式：b3fit.jp。/access/（3店：甲府国母店・城東店・都留店の住所・営業時間・定休日・電車）、/plan/（料金）、/kayoikata/（料金のFAQ）
・入会金0円。TRY 4 お試し4回 39,800円（75分×4回・お一人様1回限り）、パーソナル体験1回4,980円
・Result 2ヶ月 230,000円〜（75分×16回）、Beyond 1回券13,000円（リザルト卒業者の継続プラン）。パーソナルストレッチは除外
・ウェア、タオル レンタル無料（シューズはお預かり。体験時は室内用シューズ持参）
・/faq/ は JavaScript で読み込む形式で、保存したページの画面の文字に回答が無い → 支払い方法は記載なしとする
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://b3fit.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "b3fit_jp_" + n + "_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("access"); pl = rd("plan"); ky = rd("kayoikata")
assert "入会金 | 0 | 円" in pl and "TRY 4 お試し4回 | 39 | , | 800 | 円 | （75分×4回）" in pl and "「パーソナル体験」（4,980円）" in pl
assert "Result リザルト | 2ヶ月 | 230 | , | 000 | 円〜 | （75分×16回・食事指導込み）" in pl and "Beyond ビヨンド | 1回券 | 13 | , | 000 | 円" in pl
assert "ウェア、タオル | レンタル無料" in pl and "シューズ | お預かり" in pl
PL = [{"label": "TRY 4 お試し4回 39,800円（75分×4回＋食事指導2週間・お一人様1回限り）", "count": 4, "minutes": 75, "price": 39800},
      {"label": "Result リザルト 2ヶ月 230,000円〜（75分×16回・食事指導込み）", "count": 16, "minutes": 75, "price": 230000},
      {"label": "Beyond ビヨンド 1回券 13,000円（リザルト卒業者向け継続プラン・有効期限1年）", "count": 1, "minutes": None, "price": 13000}]
out = {"brand": "b3fit", "list_url": B + "access/", "common": {"price_src": B + "plan/", "plans": PL,
    "plans_memo": "パーソナルストレッチ（30分3,300円〜）とマシンピラティスは除外。月額プラン・上位プラン（VIP／PLATINUM）は「カウンセリングでご案内」で金額の記載なし",
    "fee": {"text": "入会金0円", "prices": [0]},
    "trial": {"text": "1回だけの「パーソナル体験」4,980円（ほかに TRY 4 お試し4回 39,800円）", "prices": [4980], "src": B + "plan/"}, "trial_src": B + "plan/",
    "payment": None, "payment_src": B + "faq/",
    "rental": {"text": "ウェア、タオル レンタル無料（新規ご入会時のサービス）。シューズはお預かり。体験トレーニングは室内用シューズ持参・ウェアはお貸しします", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "plan/"}},
    "stores": {}}
MAP = {"kokubo": ("01 | Kokubo | 甲府国母店 | 昭和通り沿い／入口・受付は1F | 昭和通り", "02 | Joto | 城東店 | 環境第一ビル 1F／城東通り沿い | タップ"),
       "joto": ("02 | Joto | 城東店 | 環境第一ビル 1F／城東通り沿い | タップ", "03 | Tsuru | 都留店 | WELLB 館内／24時間フィットネスジム | タップ")}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/b3fit.json"), encoding="utf-8"))["stores"]):
    a, b = MAP[p.split("/")[-1]]; s = ac[ac.find(a):ac.find(b)]
    nm = s.split(" | ")[2]
    ad = re.search(r"住所 \| (.+?) \| (.+?) \| 住所をコピー", s)
    hr = re.search(r"営業時間 \| (.+?) \| 完全予約制 \| 定休日 \| (.+?) \|", s)
    tr = re.search(r"電車 \| (.+?) \| 現在地からルート案内", s).group(1)
    o = {"src": B + "access/", "name": nm, "hours": hr.group(1), "closed": hr.group(2)}
    if nm == "城東店":
        o["address"] = ad.group(1) + " " + re.sub(r"（B3FIT城東店）", "", ad.group(2))
        o["access"] = tr.replace(" | ", "／")
    else:
        o["address"] = ad.group(1)
        o["access"] = tr.split(" | ")[0]
        o["access_memo"] = "公式は「JR身延線「国母駅」 駅から約2kmのため、お車がおすすめです」（徒歩分の記載なし）"
        o["address_memo"] = "公式の住所は「山梨県甲府市国母3-11-17」のみで建物名なし。「入口・受付は1階です」と記載（当サイトは ANJA2F）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/b3fit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
