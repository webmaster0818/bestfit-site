#!/usr/bin/env python3
"""REBO GYM 千葉店（/gyms/rebogym/chiba）の公式の値を書き写す（区分③やり直し・batch5）。
公式サイトとして第三者サイトに掲載される https://rebogym.com/ は 2026-12-25 に DNS で NXDOMAIN（ドメインが存在しない）。公式ページを読めないため nostore。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "rebogym", "list_url": "https://rebogym.com/", "common": {}, "stores": {"/gyms/rebogym/chiba": {"status": "nostore", "src": "https://rebogym.com/",
    "memo": "公式サイト（第三者サイトが公式として掲載する https://rebogym.com/）は DNS で NXDOMAIN（ドメインが存在しない）・2026-12-25 確認。当サイトの住所（千葉市中央区登戸1-1-1 登戸K1ビル4階）と照合できる公式ページが無い。Instagram（@rebo_personalgym）は存在するが公式サイトではないため照合に使っていない。値は転記していない"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rebogym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["stores"])
