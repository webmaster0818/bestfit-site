#!/usr/bin/env python3
"""blc（/gyms/blc/nogizaka）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト blc-personalgym.jp（ClassPass掲載の公式URL・住所 赤坂9-6-30 乃木坂プレース401）は fetch_pages.sh（curl, UA Mozilla/5.0）で HTTP 403。robots.txt も403で読めない。値は転記していない（2026-12-25）
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "blc", "list_url": "https://blc-personalgym.jp/", "common": {}, "stores": {"/gyms/blc/nogizaka": {"status": "nostore", "src": "https://blc-personalgym.jp/", "memo": "公式サイト blc-personalgym.jp（ClassPass掲載の公式URL・住所 赤坂9-6-30 乃木坂プレース401）は fetch_pages.sh（curl, UA Mozilla/5.0）で HTTP 403。robots.txt も403で読めない。値は転記していない（2026-12-25）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/blc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
