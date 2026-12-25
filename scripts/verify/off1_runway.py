#!/usr/bin/env python3
"""Runway（/gyms/runway/*）区分①やり直し：公式 fsrunway.com の robots.txt に「User-agent: GPTBot / Disallow: /」（2026-12-25確認）
→ AI エージェントの取得を断っているため取得しない。全店 status "refused"
使い方：python3 scripts/verify/off1_runway.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
M = "robots.txt に「User-agent: GPTBot」「Disallow: /」（2026-12-25確認）。AIエージェントの取得を断っているため公式ページを取得していない"
out = {"brand": "runway", "checked": "2026-12-25", "list_url": "https://fsrunway.com/", "common": {},
       "stores": {p: {"status": "refused", "src": "https://fsrunway.com/robots.txt", "memo": M} for p in ("/gyms/runway/akasaka", "/gyms/runway/ebisu")}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/runway.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
