#!/usr/bin/env python3
"""batch5 で公式の店舗ページが読めない／公式を特定できないブランドの official3 を書く（区分③やり直し・batch5）。
使い方：python3 scripts/verify/off3_nostore5i.py  （下の表のブランドすべて。ブランド名を渡すとそのブランドだけ）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
T = {
 "kenz": ("", {"/gyms/kenz/shinjyuku": ("",
    "公式サイトを特定できない（2026-12-25）。kenz-gym.com は名前解決できない（NXDOMAIN）、kenz.tokyo は江戸川区の別会社、www.kenz-gym.jp は Xserver の初期ページ（中身なし）。検索（「KENZ 新宿」「新宿2-5-11 千寿新宿ビル」）で見つかるのはポータル（fitmap）掲載のみで、店名と住所が一致する公式ページなし")}),
 "kogym": ("", {"/gyms/kogym/yokohama": ("",
    "公式サイトを特定できない（2026-12-25）。検索（「K.O.GYM 横浜」「山下町28-2 ライオンズプラザ山下公園」）で見つかるのはポータル（住所のみ）と予約サイト（reserva.be）だけ。ko-gym.com は調布・高幡不動のキックボクシングジム「KNOCK OUT GYM」で別のジム")}),
 "kokyu": ("https://kokyu.life/", {"/gyms/kokyu/osaka": ("https://kokyu.life/shop/base_info",
    "公式の店舗ページなし（2026-12-25）。kokyu.life は運営会社（株式会社KOKYU）の化粧品通販サイトで、会社所在地（福島区福島3-14-29 アルティジア新福島ビル4F）は当サイトの住所と一致し、パーソナルトレーニング事業の記載もあるが、ジムの店舗ページ・営業時間・料金の記載なし。照合できる値がない")}),
 "makeinbody": ("https://www.make-inbody.com/", {"/gyms/makeinbody/fukuoka": ("https://www.make-inbody.com/",
    "公式サイトが読めない（2026-12-25）。make-inbody.com・www.make-inbody.com とも名前解決できず接続不可。プレスリリースで運営会社が当サイトと同じ住所（天神4-4-18 ヒット天神ビル）にあることは確認できるが、ジムの営業時間・料金を公式で確認できない")}),
 "memott": ("https://me-mott-gym.com/", {"/gyms/memott/nakano": ("https://me-mott-gym.com/",
    "公式サイトが読めない（2026-12-25）。me-mott-gym.com が robots.txt・トップとも HTTP 403（Xserver のアクセス拒否画面）を返す（http・https とも）。公式の値を確認できない")}),
}
for b, (lu, st) in T.items():
    if len(sys.argv) > 1 and b not in sys.argv[1:]: continue
    out = {"brand": b, "list_url": lu, "common": {}, "stores": {p: {"status": "nostore", "src": u, "memo": m} for p, (u, m) in st.items()}}
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official3/{b}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(b, list(st))
