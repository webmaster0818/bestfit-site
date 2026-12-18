#!/usr/bin/env python3
"""T&Mパーソナルジム 宇都宮簗瀬店：公式サイト（2026-12-18確認）のプランを掲載ブロックに反映（記事 /articles/station/utsunomiya と listed/gym-fe959356）。"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PRICE = ("通い放題プラン（40分・食事指導込み）：月額30,000円（税込）\n"
         "ペア通い放題（2名同時）：月額40,000円（税込）\n"
         "通常トレーニングプラン（60分）：全16回 158,400円／全32回 299,200円／全48回 422,400円（税込）\n"
         "※2026年12月18日に公式サイトで確認")
NYUKAI = "11,000円（税込）※体験当日の入会で無料となる特典は、2026年12月18日時点の公式サイトの本文では確認できませんでした"
NAIYO = "40分（通い放題）または60分／16・32・48回"

def cell(seg, label, new):
    m = re.search(r'(>' + label + r'</th><td[^>]*>)(.*?)(</td>)', seg, re.S)
    assert m, label
    print(label, ':', m.group(2)[:60])
    return seg[:m.start(2)] + new + seg[m.end(2):]

def fix(h, name):
    s = h.find("T&amp;M Personal Gymは")
    assert s >= 0 and h.count("T&amp;M Personal Gymは") == 1, name
    t = h.find("料金／コース内容／形式", s); e = h.find("</table>", t)
    seg = h[s:e]
    seg = cell(seg, "入会金", NYUKAI)
    seg = cell(seg, "コース料金", PRICE)
    seg = cell(seg, "コース内容", NAIYO)
    return h[:s] + seg + h[e:]

p = ROOT / "data/article-html/articles__station__utsunomiya.html"
p.write_text(fix(p.read_text(), "utsunomiya"))
jp = ROOT / "data/article-gyms.json"
d = json.loads(jp.read_text())
d["listed"]["gym-fe959356"]["block"] = fix(d["listed"]["gym-fe959356"]["block"], "gym-fe959356")
jp.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
