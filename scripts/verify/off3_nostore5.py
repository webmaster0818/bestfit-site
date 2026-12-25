#!/usr/bin/env python3
"""batch5 で公式の店舗ページが読めない／公式を特定できないブランドの official3 を書く（区分③やり直し・batch5）。
使い方：python3 scripts/verify/off3_nostore5.py [brand ...]
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
T = {
 "tommy": ("https://tommyworkout.jp/", {"/gyms/tommy/meguro": ("https://tommyworkout.jp/",
    "公式サイト（https://tommyworkout.jp/）が curl にトップ・robots.txt とも HTTP 403 を返し本文を読めない（2026-12-25）。検索ではランキング記事に「TOMMY WORKOUT GYM 目黒店」の掲載はあるが住所の記載がなく、当サイトの「下目黒3-4-2 タムラビル1F」との一致を公式で確認できない")}),
 "trainforlife": ("", {"/gyms/trainforlife/nagoya": ("",
    "公式サイトを特定できない（2026-12-25）。検索（「Train For Life 名古屋 鶴舞」「千代田3-18-6」）とドメイン推測（trainforlife.jp・trainforlife-nagoya.com 等は応答なし）で、店名と住所が一致する公式ページが見つからない")}),
 "unkibakuage": ("", {"/gyms/unkibakuage/yokohama": ("",
    "公式サイトを特定できない（2026-12-25）。検索（「運気爆上げジム 横浜」「台町13-20 カーサブランカ601」）とドメイン推測（unkibakuage.com 等は応答なし）で、店名と住所が一致する公式ページが見つからない。なお当サイトの閉店確認用データ（Google）ではこの店の照合先が別店（MIYAZAKI GYM横浜店・鶴屋町2-9-7）になっている")}),
 "ver": ("", {"/gyms/ver/umesima": ("",
    "公式サイトを特定できない（2026-12-25）。Google の店舗情報には「身体新変論VER【ヴェル】足立区栗原3-10-14 上村・山崎共同ビル1階」があるが、検索（「身体新変論 VER 西新井」「栗原3-10-14」）とドメイン推測で公式サイトが見つからない（ポータルのみ）")}),
 "w": ("", {"/gyms/w/roppongi": ("",
    "公式サイトを特定できない（2026-12-25）。検索（「パーソナルトレーニング W 六本木」「六本木3-17-12 朝日サテライト六本木302」）とドメイン推測（personal-w.com 等は該当なし）で、店名と住所が一致する公式ページが見つからない。当サイトの閉店確認用データ（Google）の照合先は別店（Woot! 六本木・六本木4-12-12）で、Google の口コミは1件（5年前）のみ")}),
}
for b, (lu, st) in T.items():
    if len(sys.argv) > 1 and b not in sys.argv[1:]: continue
    out = {"brand": b, "list_url": lu, "common": {}, "stores": {p: {"status": "nostore", "src": u, "memo": m} for p, (u, m) in st.items()}}
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official3/{b}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(b, list(st))
