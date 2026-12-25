#!/usr/bin/env python3
"""PLAYGRAND（/gyms/playgrand/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：playgrand.jp（トップ・/price/・/access/ とも本文を JavaScript（renewal-top.js）で描画。curl で得た HTML の画面の文字は記事一覧のみ）
・店舗情報は HTML 内の構造化データ（JSON-LD：木月1-30-31 清田ビル2F）にしか無く、画面の文字ではないため採らない → nostore（crategym と同じ扱い）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "https://playgrand.jp/"
s = text(open(os.path.join(SRC, "pages", "playgrand_jp_.html"), encoding="utf-8", errors="ignore").read())
assert "PLAYGRAND JOURNAL" in s and "木月" not in s
out = {"brand": "playgrand", "list_url": T, "common": {}, "stores": {"/gyms/playgrand/motosumiyoshi": {"status": "nostore", "src": T,
    "memo": "公式サイト playgrand.jp はトップ・/price/・/access/ とも本文を JavaScript で描画し、curl で得た HTML の画面の文字（text()）は記事一覧（PLAYGRAND JOURNAL）だけ。住所・料金・営業時間を画面の文字で照合できない。HTML 内の構造化データ（JSON-LD）には「PLAYGRAND 元住吉」木月1-30-31 清田ビル2F（当サイトと同じ）・月水木金土日 10:00〜22:00 があるが、画面の文字ではないため転記していない。robots.txt は許可（2026-12-25）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/playgrand.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["stores"])
