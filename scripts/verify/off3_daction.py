#!/usr/bin/env python3
"""D'ACTION 表参道店（/gyms/daction/omotesando）の公式の状態を記録する（区分③やり直し）。
公式：d-action.co。同じ住所（神宮前5-3-16 カサデルレイF号室）で、現在のサイトは「整体サロン」のみ（トップ・メニュー・アクセス）。
パーソナルジムの案内だった /studio/ は 404（2026-12-25確認）。メニューにパーソナルトレーニングの記載なし → 閉店・業態変更の疑い（status closed）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://d-action.co/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("d-action_co_.html"); ac = rd("d-action_co_access_.html"); mn = rd("d-action_co_menu_.html")
assert "整体サロン" in top and "東京都渋谷区神宮前5-3-16 カサデルレイF号室" in ac
assert not re.search(r"パーソナル|ジム|トレーニング", top + mn)
assert not os.path.exists(os.path.join(SRC, "pages", "d-action_co_studio_.html"))
out = {"brand": "daction", "list_url": B, "common": {}, "stores": {"/gyms/daction/omotesando": {
    "status": "closed", "src": B + "access/",
    "evidence": "公式 d-action.co の表題「d'action | 表参道駅徒歩4分 整体サロン」。同住所（神宮前5-3-16 カサデルレイF号室）は整体サロンとして案内",
    "memo": "公式サイトは整体サロンのみで、トップ・メニューにパーソナルジム／パーソナルトレーニングの記載なし。以前のジム案内ページ d-action.co/studio/ は404（2026-12-25確認）。ジムの閉鎖・業態変更の疑い"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/daction.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out)
