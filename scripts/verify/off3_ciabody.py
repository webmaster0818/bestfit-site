#!/usr/bin/env python3
"""ciabody（/gyms/ciabody/gihu）の公式の状態を記録する（区分③やり直し・2026-12-25）。
比較サイトに載る公式URL cia-body.com が DNS で解決できない（NXDOMAIN・2026-12-25）。ほかに公式サイトを特定できず。閉店か移転かは判断できない
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "ciabody", "list_url": "https://cia-body.com/", "common": {}, "stores": {"/gyms/ciabody/gihu": {"status": "nostore", "src": "https://cia-body.com/", "memo": "比較サイトに載る公式URL cia-body.com が DNS で解決できない（NXDOMAIN・2026-12-25）。ほかに公式サイトを特定できず。閉店か移転かは判断できない"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/ciabody.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
