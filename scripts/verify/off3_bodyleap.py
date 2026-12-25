#!/usr/bin/env python3
"""bodyleap（/gyms/bodyleap/okazaki）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト body-leap.com（検索で特定・岡崎市緑丘2丁目8-6の Body Leap）は curl で HTTP 403（Cloudflare等のボット確認画面「Checking Your Request」）。値は転記していない（2026-12-25）
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "bodyleap", "list_url": "https://www.body-leap.com/", "common": {}, "stores": {"/gyms/bodyleap/okazaki": {"status": "nostore", "src": "https://www.body-leap.com/", "memo": "公式サイト body-leap.com（検索で特定・岡崎市緑丘2丁目8-6の Body Leap）は curl で HTTP 403（Cloudflare等のボット確認画面「Checking Your Request」）。値は転記していない（2026-12-25）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bodyleap.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
