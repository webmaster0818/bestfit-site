#!/usr/bin/env python3
"""chf（/gyms/chf/naha）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト cocohackgym.com（検索結果で COCO HACK FITNESS の公式とされるURL）の robots.txt が「User-agent: * / Disallow: /」のため取得しない（2026-12-25）。なお第三者サイトでは住所が国場686-1と真地171エコパレスイラハ205で食い違う
→ status "refused"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "chf", "list_url": "https://cocohackgym.com/", "common": {}, "stores": {"/gyms/chf/naha": {"status": "refused", "src": "https://cocohackgym.com/", "memo": "公式サイト cocohackgym.com（検索結果で COCO HACK FITNESS の公式とされるURL）の robots.txt が「User-agent: * / Disallow: /」のため取得しない（2026-12-25）。なお第三者サイトでは住所が国場686-1と真地171エコパレスイラハ205で食い違う"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/chf.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
