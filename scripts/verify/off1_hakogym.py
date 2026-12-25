#!/usr/bin/env python3
"""ハコジム（/gyms/hakogym/nakasu）の公式の値を書き写す（区分①やり直し）。
公式：hacogym.jp（24時間の個室ジム。パーソナルトレーニングはオプション）。中洲店ページ /fukuoka/nakasu の料金・所在地・アクセス。
・料金：月会費 3,800円（税込4,180円）・入会金 6,000円（税込6,600円）・オプション パーソナルトレーニング 2,980円（税込3,270円）×回数（「１時間につき2,980円（税込3,270円）」）
・ページの一部のカナが分解文字（濁点・半濁点が別の文字）なので、行を NFC で正規化してから読む
・営業時間は「24時間営業」（定休日の欄なし。本文に「24時間365日」）
使い方：python3 scripts/verify/off1_hakogym.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://hacogym.jp/fukuoka/nakasu"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
L = [unicodedata.normalize("NFC", l) for l in text(open(os.path.join(SRC, "pages", fn(U) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]; s = " | ".join(L)
for x in ("月会費 | 3,800円 | （税込4,180円）", "入会金 | 6,000円 | （税込6,600円）", "オプション: | 2,980円 | （税込3,270円） | × | パーソナルトレーニングの回数",
          "１時間につき2,980円 | （税込3,270円） | で個室にてトレーナーとマンツーマンのパーソナルトレーニングが可能です。", "パーソナルトレーニング1回体験 税込500円",
          "ハコジム中洲店は、博多区中洲のオフィス街・繁華街にある24時間営業の完全個室ジムです。", "住所： 福岡県福岡市博多区中洲5-1-1 三春堂ビル3F・4F"):
    assert x in s, x
a = L.index("住所： 福岡県福岡市博多区中洲5-1-1 三春堂ビル3F・4F"); b = next(n for n in range(a, len(L)) if L[n].startswith("駐車場"))
acc = " ".join(L[a + 1:b]).replace("主要交通機関からの距離： ", "")
acc = re.sub(r"\s*より徒歩\s*", "より徒歩", acc)
o = {"src": U, "price_src": U, "trial_src": U, "name": "中洲店",
     "address": "福岡県福岡市博多区中洲5-1-1 三春堂ビル3F・4F", "access": acc,
     "hours": "24時間営業", "closed": None, "hours_memo": "店舗概要「24時間営業の完全個室ジム」・本文「24時間365日」。定休日の欄はなし。※1日1時間までのご利用が可能",
     "plans": [{"label": "オプション：パーソナルトレーニング １時間につき2,980円（税込3,270円）×回数（月会費3,800円（税込4,180円）とは別）", "count": 1, "minutes": 60, "price": 3270,
                "memo": "同じページに「1回2980円／トレーナー付き」（税の表記なし）とも書かれている"}],
     "plans_memo": "ハコジムは24時間の個室ジム。パーソナルトレーニングは月会費3,800円（税込4,180円）の会員向けオプション",
     "fee": {"text": "入会金 6,000円（税込6,600円）", "prices": [6600]},
     "trial": {"text": "パーソナルトレーニング1回体験 税込500円（入会無しに1回）", "prices": [500], "src": U},
     "payment": None, "rental": None}
out = {"brand": "hakogym", "checked": "2026-12-25", "list_url": "https://hacogym.jp/locations", "common": {}, "stores": {"/gyms/hakogym/nakasu": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/hakogym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o["access"])
