#!/usr/bin/env python3
"""crategym（/gyms/crategym/hakata）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト候補 millgym.jp（「MILL GYM 福岡天神」）は Studio.Design の JavaScript 描画で、curl で得た HTML に本文（住所・料金）が無い（text() でタイトルのみ）。当サイトの住所（博多区中洲5-1-22 松月堂ビル4F）と公式の店舗を照合できない。robots.txt は許可
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "crategym", "list_url": "https://millgym.jp/", "common": {}, "stores": {"/gyms/crategym/hakata": {"status": "nostore", "src": "https://millgym.jp/", "memo": "公式サイト候補 millgym.jp（「MILL GYM 福岡天神」）は Studio.Design の JavaScript 描画で、curl で得た HTML に本文（住所・料金）が無い（text() でタイトルのみ）。当サイトの住所（博多区中洲5-1-22 松月堂ビル4F）と公式の店舗を照合できない。robots.txt は許可"}}}
# 2026-12-25 ブラウザで描画して読んだ（tomomi-2 1585959540984258611：robots.txt で許可・ブラウザが要るだけなら開いて住所を確かめる）
# 描画した本文の写し：scratchpad b3_crategym/pages/millgym_jp_.txt
U = "https://millgym.jp/"
out["stores"]["/gyms/crategym/hakata"] = {
    "name": "MILL GYM 福岡天神", "name_mismatch": True,
    "name_memo": "公式の店名は「MILL GYM 福岡天神」。当サイトの「博多店」とは名前が違うが、住所（中洲5-1-22 博多人形会館松月堂ビル4階）は一致",
    "address": "〒810-0801 福岡県福岡市博多区中洲5-1-22 博多人形会館松月堂ビル4階",
    "access": "地下鉄空港線「中洲川端駅」3番出口 より徒歩1分／地下鉄空港線「天神駅」15番出口 より徒歩5分／博多駅より2駅",
    "hours": "平日7:00~22:00／土日祝10:00~19:00", "closed": None,
    "src": U, "price_src": U, "trial_src": U,
    "plans": [], "plans_unlisted": "公式には「月1〜8回のプラン」とだけあり、金額の記載なし（PRICE 欄に金額の文字・画像なし。ブラウザで描画して確認）",
    "fee": None,
    "trial": {"text": "初回トレーニング（体験）無料", "prices": [0], "src": U},
    "rental": {"text": "レンタルウェアなど無料で貸し出し", "items": {"ウェア": "無料"}},
    "payment": None,
    "memo": "curl では本文が取れない（Studio.Design の JavaScript 描画）ため、ブラウザで描画して書き写した",
}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/crategym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
