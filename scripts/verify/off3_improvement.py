#!/usr/bin/env python3
"""improvement（/gyms/improvement/nakano）は公式サイト（improvementstudio.jp）が名前解決できず読めないため status nostore を書く（区分③やり直し・batch5）。
理由は config/improvement.json の store_memo。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/improvement.json"), encoding="utf-8"))
out = {"brand": "improvement", "list_url": cfg.get("list_url", ""), "common": {},
       "stores": {p: {"status": "nostore", "src": u or cfg.get("list_url", ""), "memo": cfg["store_memo"][p]} for p, u in cfg["stores"].items()}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/improvement.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("improvement", list(out["stores"]))
