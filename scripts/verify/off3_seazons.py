#!/usr/bin/env python3
"""seazons（シーズンズ）大宮店（/gyms/seazons/omiya）の公式の値を書き写す（区分③やり直し・batch5）。
公式サイトとして第三者サイトに掲載される https://seazons.jp/ は 2026-12-25 に DNS で NXDOMAIN（ドメインが存在しない）。公式ページを読めないため nostore。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "seazons", "list_url": "https://seazons.jp/", "common": {}, "stores": {"/gyms/seazons/omiya": {"status": "nostore", "src": "https://seazons.jp/",
    "memo": "公式サイト（第三者サイトが公式として掲載する https://seazons.jp/）は DNS で NXDOMAIN（ドメインが存在しない）・2026-12-25 確認。当サイトの住所（さいたま市大宮区宮町4丁目116-1 第16ナミキビル2F）と照合できる公式ページが無い。同じ住所は現在 BumpUp 大宮本店（bumpup-japan.com/omiya/）の公式住所として検索に出る（閉店・入替の可能性。公式の告知は確認できない）。値は転記していない"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/seazons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["stores"])
