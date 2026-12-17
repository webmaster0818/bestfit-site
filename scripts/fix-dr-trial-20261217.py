# -*- coding: utf-8 -*-
"""Dr.トレーニングの体験料金：終了した新春キャンペーンの表記を公式（12/17確認）に合わせる"""
import re, json, glob
NEW = "7,100円（税込） ※公式サイトの料金ページに「今なら0円」の表示あり（2026年12月17日確認）"
PAT = re.compile(r"(<td[^>]*>(?:<[^>/][^>]*>)*)([^<]*新春キャンペーン[^<]*)(?=<)")
def fix(h, w):
    out = []
    for b in re.split(r"(?=<h3[ >])", h):
        if "新春キャンペーン" in b:
            head = re.sub(r"<[^>]+>", "", b)[:60]
            print(w, "|", head[:45], "|", PAT.findall(b)[:1] and PAT.findall(b)[0][1], b.count("新春"))
            if "Dr.トレーニング" in head: b = PAT.sub(lambda m: m[1] + NEW, b)
        out.append(b)
    return "".join(out)
for p in sorted(glob.glob("data/article-html/*.html")):
    s = open(p, encoding="utf-8").read()
    if "新春キャンペーン" in s: open(p, "w", encoding="utf-8").write(fix(s, p[18:]))
p = "data/article-gyms.json"; raw = open(p, encoding="utf-8").read(); d = json.loads(raw)
for k, v in d["listed"].items():
    if "新春キャンペーン" in v.get("block", ""): v["block"] = fix(v["block"], k)
ind = 1 if raw.startswith("{\n ") and not raw.startswith("{\n  ") else 2 if raw.startswith("{\n") else None
open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=ind, separators=None if ind or '": ' in raw[:300] else (",", ":")) + ("\n" if raw.endswith("\n") else ""))
