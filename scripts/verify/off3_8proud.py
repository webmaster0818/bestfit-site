#!/usr/bin/env python3
"""8proud（/gyms/8proud/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：8proud.jp。トップ（心斎橋店・京橋店の住所・アクセス）、/qa/（料金・入会金・支払い・持ち物）。
・料金は税別表記のみ（入会金だけ「¥50,000（税込み)」）→ プランの price は None
・営業時間の記載なし（電話受付「am.10:00~pm.8:00」のみ）。体験料金の記載なし。サイトの更新は2021年が最後
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://8proud.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
tp = rd("8proud_jp_.html"); qa = rd("8proud_jp_qa_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
need(qa, "■期間限定コース（税別） | 60日コース(8回) ¥120.000 | 90日コース (12回)¥180.000 | [1回60分トレーニング]",
     "■30分トレーニング（税別） | 60日コース（8回）　￥60,000 | 90日コース（12回）　￥90,000",
     "■ダイエットコース（税別） | おすすめ | -1kg ¥30,000 | -3kg ¥90,000 | -5kg ¥150,000 | -10kg ¥280,000",
     "■入会金 | ¥50,000 （税込み)", "・各種カード決済ご利用可能です。", "トレーニングウェア・シューズ・タオル・ドリンク（水やスポーツドリンクなど） | をお持ち下さい")
PL = [{"label": "期間限定コース 60日コース(8回) ¥120.000（税別・1回60分）", "count": 8, "minutes": 60, "price": None},
      {"label": "期間限定コース 90日コース (12回)¥180.000（税別・1回60分）", "count": 12, "minutes": 60, "price": None},
      {"label": "30分トレーニング 60日コース（8回） ￥60,000（税別）", "count": 8, "minutes": 30, "price": None},
      {"label": "30分トレーニング 90日コース（12回） ￥90,000（税別）", "count": 12, "minutes": 30, "price": None},
      {"label": "ダイエットコース -1kg ¥30,000／-3kg ¥90,000／-5kg ¥150,000／-10kg ¥280,000（税別）", "count": None, "minutes": None, "price": None}]
m = re.search(r"\| 心斎橋店 \| 当ジムは、.+? \| (大阪市中央区.+?) \| (.+?) \| TEL: [\d\-]+ \| 【電車でお越しの方】 \| (.+?) \| (.+?) \| (.+?) \| 【お車", tp)
o = {"src": B, "name": "心斎橋店", "address": m.group(1) + " " + m.group(2), "access": "／".join([m.group(4), m.group(5)]),
     "access_memo": f"公式は「{m.group(3)} {m.group(4)}／{m.group(5)}」で徒歩分数の記載なし",
     "hours": "", "closed": None, "hours_memo": "営業時間の記載なし（予約の電話受付「am.10:00~pm.8:00」のみ）"}
out = {"brand": "8proud", "list_url": B, "common": {"price_src": B + "qa/", "plans": PL,
    "plans_memo": "料金は全て税別表記（税込額の記載なし）。90分・120分コース（トレーニング＆ハンド半身コース10回券）・整体・English x Training は除外",
    "fee": {"text": "入会金 ¥50,000（税込み）", "prices": [50000]},
    "trial": None, "trial_src": B, "trial_memo": "「無料カウンセリング」「体験トレーニングはこちらから（京橋店）」のみで体験料金の記載なし",
    "payment": {"text": "各種カード決済ご利用可能です", "kinds": ["クレジットカード"], "src": B + "qa/"},
    "rental": {"text": "トレーニングウェア・シューズ・タオル・ドリンクをお持ち下さい（レンタルの記載なし）", "items": {}, "src": B + "qa/"}},
    "stores": {"/gyms/8proud/shinsaibashi": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/8proud.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
