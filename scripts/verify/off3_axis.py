#!/usr/bin/env python3
"""AXIS Training Studio（/gyms/axis/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25：公式サイト http://www.axis-ts.com/（比較サイトの公式リンク・YouTube説明欄の株式会社AXIS HP）は
ドメインが名前解決できず取得できない。別名の候補（axistrainingstudio.com＝米国フロリダの別事業者、axis-ichinomiya.com＝柔術道場）は別物。
MUKTA の「AXIS TRAINING STUDIO 一宮店／岐阜店／可児店」ページ（mukta6910.com/stores/...）は 404、MUKTA の店舗一覧にも無い。
公式の文字が無いため全店 nostore（推測で埋めない）。
使い方：python3 off3_axis.py <保存先>（取得したページは無い。引数は他ブランドと揃えるためだけ）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
L = "http://www.axis-ts.com/"
MEMO = ("公式サイト（http://www.axis-ts.com/）のドメインが名前解決できず（DNS応答なし）、公式ページを確認できない（2026-12-25）。"
        "MUKTA の『AXIS TRAINING STUDIO 一宮店・岐阜店・可児店』ページも404で、MUKTA の店舗一覧に無い。閉店か移転かは公式の文字で確認できない")
out = {"brand": "axis", "list_url": L, "common": {}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/axis.json"), encoding="utf-8"))["stores"]):
    out["stores"][p] = {"status": "nostore", "src": L, "memo": MEMO}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/axis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["stores"]), "stores nostore")
