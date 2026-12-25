#!/usr/bin/env python3
"""ivy（/gyms/ivy/sannnomiya）は公式サイト・公式の店舗ページを特定できないため status nostore を書く（区分③やり直し・batch5）。
理由は config/ivy.json の store_memo。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/ivy.json"), encoding="utf-8"))
out = {"brand": "ivy", "list_url": cfg.get("list_url", ""), "common": {},
       "stores": {p: {"status": "nostore", "src": u or cfg.get("list_url", ""), "memo": cfg["store_memo"][p]} for p, u in cfg["stores"].items()}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/ivy.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ivy", list(out["stores"]))
