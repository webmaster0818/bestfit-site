#!/usr/bin/env python3
"""crategym（/gyms/crategym/hakata）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト候補 millgym.jp（「MILL GYM 福岡天神」）は Studio.Design の JavaScript 描画で、curl で得た HTML に本文（住所・料金）が無い（text() でタイトルのみ）。当サイトの住所（博多区中洲5-1-22 松月堂ビル4F）と公式の店舗を照合できない。robots.txt は許可
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "crategym", "list_url": "https://millgym.jp/", "common": {}, "stores": {"/gyms/crategym/hakata": {"status": "nostore", "src": "https://millgym.jp/", "memo": "公式サイト候補 millgym.jp（「MILL GYM 福岡天神」）は Studio.Design の JavaScript 描画で、curl で得た HTML に本文（住所・料金）が無い（text() でタイトルのみ）。当サイトの住所（博多区中洲5-1-22 松月堂ビル4F）と公式の店舗を照合できない。robots.txt は許可"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/crategym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
