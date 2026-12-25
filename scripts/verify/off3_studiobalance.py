#!/usr/bin/env python3
"""studio balance.（/gyms/studiobalance/tenma）の公式の値を書き写す（区分③やり直し・batch5）。
公式：sss-balance.com。お知らせ「谷町四丁目・寺田町にスタジオを移転しました！」（2025.11.14）で
「2025年5月末までは天満エリアで営業」と告知。/access/ は本町店・谷町四丁目店・寺田町店・天満店（準備中：天神橋4-7-11）。
当サイトの天満店（池田町9-7 3階）は公式で営業終了が告知された旧スタジオ → status closed（closed_confirmed）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://sss-balance.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
ac = rd("sss-balance_com_access_.html"); rl = rd("sss-balance_com_relocation_.html")
need(rl, "2025年5月末までは天満エリアで営業しておりましたが、8月以降は | ２ヶ所のエリア | で営業再開しております")
need(ac, "天満店（準備中） | 〒530-0041 | 大阪市北区天神橋4-7-11 | KAISEI HIGASHI UMEDA（6F）")
lst = re.findall(r"\| (\S+店(?:（準備中）)?) \| 〒 ?\|? ?([\d\-]+) \| ([^|]+)", ac)
ev = "公式のアクセス（店舗一覧）：" + "・".join(f"{n}（{a.strip()}）" for n, _, a in lst)
out = {"brand": "studiobalance", "list_url": B + "access/", "common": {},
    "stores": {"/gyms/studiobalance/tenma": {"status": "closed", "closed_confirmed": True, "src": B + "relocation/", "evidence": ev,
        "memo": "公式のお知らせ「谷町四丁目・寺田町にスタジオを移転しました！」（2025.11.14、" + B + "relocation/）に「2025年5月末までは天満エリアで営業しておりましたが、8月以降は２ヶ所のエリアで営業再開」とあり、当サイトの天満店（北区池田町9-7 3階）は営業終了。公式のアクセスには別住所の「天満店（準備中）大阪市北区天神橋4-7-11 KAISEI HIGASHI UMEDA（6F）」があるが準備中（2026-12-25確認）。新しい天満店の開業後に別店舗として載せ直すかは判断待ち"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/studiobalance.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(ev)
