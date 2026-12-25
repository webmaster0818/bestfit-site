#!/usr/bin/env python3
"""entwulf（/gyms/entwulf/ebisu）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト entwurf.jp／entwurf-body-design.jp（検索で特定・GranDuo恵比寿Ⅳ601）はどちらも curl で HTTP 403。値は転記していない（2026-12-25）
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "entwulf", "list_url": "https://entwurf.jp/", "common": {}, "stores": {"/gyms/entwulf/ebisu": {"status": "nostore", "src": "https://entwurf.jp/", "memo": "公式サイト entwurf.jp／entwurf-body-design.jp（検索で特定・GranDuo恵比寿Ⅳ601）はどちらも curl で HTTP 403。値は転記していない（2026-12-25）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/entwulf.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
