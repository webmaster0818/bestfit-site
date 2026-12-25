#!/usr/bin/env python3
"""bravo（/gyms/bravo/hamamatsucho）の公式の状態を記録する（区分③やり直し・2026-12-25）。
公式サイト studio-bravo.jp（STUDIO BRAVO。検索結果では浜松町店＝芝1-9-6 マツラビル2F）は curl で接続エラー（HTTP/2 PROTOCOL_ERROR・HTTP/1.1でも応答なし）。値は転記していない（2026-12-25）
→ status "nostore"（推測で値を埋めない）
"""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
out = {"brand": "bravo", "list_url": "https://www.studio-bravo.jp/", "common": {}, "stores": {"/gyms/bravo/hamamatsucho": {"status": "nostore", "src": "https://www.studio-bravo.jp/", "memo": "公式サイト studio-bravo.jp（STUDIO BRAVO。検索結果では浜松町店＝芝1-9-6 マツラビル2F）は curl で接続エラー（HTTP/2 PROTOCOL_ERROR・HTTP/1.1でも応答なし）。値は転記していない（2026-12-25）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bravo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
