#!/usr/bin/env python3
"""PALMS（/gyms/palms/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25：公式サイト https://www.palms-gym.com/ は curl（fetch_pages.sh、UA Mozilla/5.0）に HTTP 400（空の本文・Cloudflare）を返し、
/robots.txt も 400。本文を読めないため全店 nostore（回避はしない・推測で埋めない）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
L = "https://www.palms-gym.com/"
MEMO = "公式サイト（https://www.palms-gym.com/）がトップ・/robots.txt とも HTTP 400（Cloudflare・本文なし）を返し、自動取得では本文を確認できない（2026-12-25・fetch_pages.sh で再試行1回）"
out = {"brand": "palms", "list_url": L, "common": {}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/palms.json"), encoding="utf-8"))["stores"]):
    out["stores"][p] = {"status": "nostore", "src": L, "memo": MEMO}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/palms.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out["stores"]), "stores nostore")
