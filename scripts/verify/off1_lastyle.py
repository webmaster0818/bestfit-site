#!/usr/bin/env python3
"""Lastyle（/gyms/lastyle/ikebukuro）の公式の値を書き写す（区分①やり直し）。
公式：www.last-style.com。池袋東口本店ページ /ikebukuro/（店舗情報・よくある質問・体験の申込欄）。
・料金表は画像だけ。画面に出ているのは assets/img/course-img.png（スタンダード16回コース 1回60分・入会金25,000円(27,500円)・1回単価12,000円(13,200円)）。
  ほかの course60-img-*・course-img-0* は HTML コメント内で画面に出ないため使わない。16回の総額は画像に無い → price は None
・括弧内の金額（27,500円・13,200円）に「税込」の文字は無いが、10%を足した額
使い方：python3 scripts/verify/off1_lastyle.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://www.last-style.com/ikebukuro/"; IMG = "https://www.last-style.com/ikebukuro/assets/img/course-img.png"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
H = open(os.path.join(SRC, "pages", fn(U) + ".html"), encoding="utf-8").read()
L = [l for l in text(H).split("\n") if l.strip()]; s = " | ".join(L)
assert '<img src="./assets/img/course-img.png" alt="16回コース"' in H
for x in ("銀行振込、クレジットカード決済が可能でございます。", "トレーニングウェアやシューズ、靴下、タオルは全て無料でレンタルできるので", "無料カウンセリング＋体験トレーニング(60分) | 通常8,800円 | (税込) | →0円(税込)"):
    assert x in s, x
i = max(n for n, l in enumerate(L) if l == "住所"); h = L.index("営業時間", i); a = L.index("アクセス", h)
acc = []
for x in L[a + 1:]:
    if "徒歩" not in x: break
    acc.append(x)
M = f"画像から書き写し：{IMG}"
o = {"src": U, "price_src": U, "trial_src": U, "name": "池袋東口本店",
     "address": L[i + 1], "access": "／".join(acc), "hours": "／".join(L[h + 1:h + 3]), "closed": None,
     "hours_memo": L[h + 3] if L[h + 3].startswith("※") else "",
     "plans": [{"label": "スタンダード16回コース 1回60分 1回単価12,000円（13,200円）（16回の総額の記載なし）", "count": 16, "minutes": 60, "price": None, "memo": M}],
     "plans_memo": "料金表は画像だけ。総額の記載が無く、1回単価12,000円（13,200円）のみ。キャッシュバック適用条件の欄に「購入額の最低金額 133,100円」「8回コース」「16回コース」の記載あり（8回コースの金額は記載なし）",
     "fee": {"text": "入会金 25,000円（27,500円）（料金表の画像。括弧内に税込の文字なし）", "prices": [27500], "memo": M + "　括弧内の27,500円を税込として入れた（画像に「税込」の文字は無い）"},
     "trial": {"text": "無料カウンセリング＋体験トレーニング(60分) 通常8,800円(税込)→0円(税込)", "prices": [8800, 0], "src": U},
     "payment": {"text": "銀行振込、クレジットカード決済が可能でございます。（よくある質問）", "kinds": ["銀行振込", "クレジットカード"], "src": U},
     "rental": {"text": "トレーニングウェアやシューズ、靴下、タオルは全て無料でレンタルできる", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": U}}
out = {"brand": "lastyle", "checked": "2026-12-25", "list_url": "https://www.last-style.com/", "common": {}, "stores": {"/gyms/lastyle/ikebukuro": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/lastyle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o["address"], "|", o["access"], "|", o["hours"], "|", o["hours_memo"])
