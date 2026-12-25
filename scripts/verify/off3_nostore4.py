#!/usr/bin/env python3
"""batch4 で公式の店舗ページが読めない／公式を特定できないブランドの official3 を書く（区分③やり直し・batch4）。
使い方：python3 scripts/verify/off3_nostore4.py  （下の表のブランドすべて）
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
T = {
 "allstargym": ("https://nexus-gym.com/", {"/gyms/allstargym/tenjin": ("https://nexus-gym.com/",
    "公式サイトを特定できない（2026-12-25）。config の候補 nexus-gym.com（NEXUS）のトップには「天神南店代表トレーナー」の画像説明があるだけで、店名「天神南店」・住所「渡辺通5-24-37 天神JOEビル503」の画面表示なし。検索でも ALL STAR GYM／当サイトの住所に一致する公式ページは見つからず。名称と住所の一致を確認できないため照合しない")}),
 "bewell": ("https://www.bewell-personal.com/", {"/gyms/bewell/fukuoka": ("https://www.bewell-personal.com/",
    "公式サイト（bewell-personal.com → www.bewell-personal.com）が curl に HTTP 403「Checking Your Request」（ボット確認画面）を返し、トップ・robots.txt とも読めない（2026-12-25）")}),
 "afford": ("", {"/gyms/afford/takaido": ("", "公式サイトを特定できない（2026-12-25）。検索（「AFFORD 高井戸」「高井戸東3-27-13」）とドメイン推測で、店名「AFFORD」と住所「杉並区高井戸東3-27-13 アールトップビル3F」が一致する公式ページが見つからない（地図サイト等の掲載のみ）")}),
 "aim": ("", {"/gyms/aim/yoyogi": ("", "公式サイトを特定できない（2026-12-25）。検索で見つかるのはポータル（fitmap）の「パーソナルジム AIM」掲載のみで、公式サイトへのリンクなし。なお同掲載の住所は「代々木1-2-9アーバンパーク代々木306」で、当サイトの建物名「アボーデ代々木パークサイド306」と違う（公式で未確認）")}),
 "ales": ("", {"/gyms/ales/kawasaki": ("", "公式サイトを特定できない（2026-12-25）。検索（「ALES 川崎」「駅前本町18-2 金子ダイヤモンドビル」）とドメイン推測で、店名と住所が一致する公式ページが見つからない（比較記事の掲載のみ）")}),
 "alivegym": ("https://alive-gym.com/", {"/gyms/alivegym/sannomiya": ("https://alive-gym.com/", "公式サイトを確定できない（2026-12-25）。候補の alive-gym.com（ALIVE GYM 24H・三宮の24時間ジム）の所在地は「神戸市中央区磯上通 5-1-20 IPSX NORTH 201」で、当サイトの「御幸通6-1-31 5F」と違う。移転・別店舗の別は公式に記載がなく判断しない。ポータルには「栄町通1-1-24」とする掲載もある")}),
 "ashiyase": ("", {"/gyms/ashiyase/ikebukuro": ("", "公式サイトを特定できない（2026-12-25）。「脚やせ専門プライベートジム ASHIYASE（南池袋2-47-4 エミナス池袋）」はポータル（fitmap）掲載のみで公式サイトへのリンクなし。ashiyase.jp は別業態（脚やせ専門エステ「リフィート」）")}),
 "bejyu": ("", {"/gyms/bejyu/kannai": ("", "公式サイトを特定できない（2026-12-25）。検索（「ビジュウ 関内」「不老町1-6-9 第一HBビル」）とドメイン推測で、店名と住所が一致する公式ページが見つからない")}),
 "belion": ("", {"/gyms/belion/sakae": ("", "公式サイトを特定できない（2026-12-25）。BELION（ビリオン・名古屋の丸の内・覚王山）は比較記事・口コミサイトに掲載があるが公式サイトのURLが見つからず、栄店・住所「栄3-35-47 サン・栄三丁目ビル B101」を公式で確認できない")}),
 "belloamuscolo": ("", {"/gyms/belloamuscolo/sakae": ("", "公式サイトを特定できない（2026-12-25）。検索（「Bello a Muscolo」「栄3-23-24 NAGOYA FLAT」）とドメイン推測で、店名と住所が一致する公式ページが見つからない")}),
}
for b, (lu, st) in T.items():
    if len(sys.argv) > 1 and b not in sys.argv[1:]: continue
    out = {"brand": b, "list_url": lu, "common": {}, "stores": {p: {"status": "nostore", "src": u, "memo": m} for p, (u, m) in st.items()}}
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official3/{b}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(b, list(st))
