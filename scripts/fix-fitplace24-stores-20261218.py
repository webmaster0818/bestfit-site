#!/usr/bin/env python3
"""FIT PLACE24 の掲載5店舗（三宮・上野・平塚・獨協大学前・大分高城）の料金を公式の店舗ページ（2026-12-18確認）に合わせる。
記事HTML（エリア記事5本）と article-gyms.json の listed ブロックの両方を同じ規則で直す。"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = "2026年12月18日"
PRICE = (f"月1回+24時間ジム使い放題：月額10,780円（税込）\n"
         f"月4回+24時間ジム使い放題：月額24,200円（税込）\n"
         f"※{D}に公式の店舗ページで確認")
NYUKAI = "公式の店舗ページに記載がありません（体験時に店舗でご確認ください）"
LINK = ('<p style="text-align: left">FIT PLACE24 全体の料金・違約金・退会の締め日は'
        '<a href="/articles/brand/fit-place24">FIT PLACE24（フィットプレイス24）の料金・口コミ・評判</a>にまとめています。</p>')
MARKERS = ["FIT PLACE24（フィットプレイス24）は", "FIT PLACE24は、<strong>"]
TEXT = [
    ("1回4,500円～（税込4,950円～）とリーズナブルな料金設定",
     f"月1回10,780円・月4回24,200円（税込・{D}に公式の店舗ページで確認）という料金設定"),
    ("1回4,500円（税込4,950円）とリーズナブルな価格で",
     f"月1回10,780円・月4回24,200円（税込・{D}に公式の店舗ページで確認）の料金で"),
    ("1回あたり業界最安級の4,500円（税込4,950円）",
     f"月4回24,200円（税込・1回あたり6,050円）または月1回10,780円（{D}に公式の店舗ページで確認）"),
    ("FIT PLACE24は全国に約160店舗を展開",
     f"公式サイトの店舗サイトマップには、{D}時点でパーソナルの店舗ページが227件掲載されています（当サイト集計）"),
]


def cell(seg, label, new):
    pat = re.compile(r'(>' + label + r'</th><td[^>]*>)(.*?)(</td>)', re.S)
    m = pat.search(seg)
    if not m:
        return seg, None
    return seg[:m.start(2)] + new + seg[m.end(2):], m.group(2)


def fix(h, name):
    idx = [h.find(k) for k in MARKERS if h.count(k) == 1]
    idx = [i for i in idx if i >= 0]
    if len(idx) != 1:
        raise SystemExit(f"{name}: marker count {idx}")
    s = idx[0]
    t = h.find("料金／コース内容／形式", s)
    e = h.find("</table>", t)
    if t < 0 or e < 0:
        raise SystemExit(f"{name}: table not found")
    e = h.find("</div></div>", e) + len("</div></div>")
    seg = h[s:e]
    log = []
    for a, b in TEXT:
        if a in seg:
            seg = seg.replace(a, b); log.append(f"text:{a[:12]}")
    seg, old = cell(seg, "入会金", NYUKAI); log.append(f"入会金:{old}")
    seg, old = cell(seg, "コース料金", PRICE); log.append(f"料金:{old}")
    if "40分／8回（併設の24時間ジム無料）" in seg:
        seg = seg.replace("40分／8回（併設の24時間ジム無料）", "月1回または月4回（契約中は併設の24時間ジムを利用可）"); log.append("内容")
    if "/articles/brand/fit-place24" not in seg:
        seg += LINK; log.append("link")
    print(name, " / ".join(log))
    return h[:s] + seg + h[e:]


ARTS = ["city__kobe", "city__soka", "station__ueno", "station__hiratsuka", "pref__oita"]
for a in ARTS:
    p = ROOT / "data" / "article-html" / f"articles__{a}.html"
    p.write_text(fix(p.read_text(), a))

jp = ROOT / "data" / "article-gyms.json"
d = json.loads(jp.read_text())
for slug in ["fit-place24", "fit-place24-2", "fit-place24-3", "fit-place24-4", "fit-place24-5"]:
    d["listed"][slug]["block"] = fix(d["listed"][slug]["block"], slug)
jp.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
