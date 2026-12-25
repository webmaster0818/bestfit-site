#!/usr/bin/env python3
"""ASP（広告主の指定）経由の修正依頼の一覧（tomomi-2 1585956782688178218：店舗ご本人の依頼とは別。①の修正案を作る前に tomomi-2 が確認）。
依頼と commit は git log から拾ったもの（REQ）。今回の照合で、依頼で直した項目に修正案（不一致）が出ていれば「ぶつかる」。
出力：docs/verify-2026/redo/asp-requests.csv"""
import csv, glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
V = os.path.join(ROOT, "docs/verify-2026")
S = json.load(open(os.path.join(ROOT, "data/stores.json"), encoding="utf-8"))
# (店舗URL or 記事の掲載欄, 店舗名, ASP・依頼, 依頼内容, commit, 依頼で直した項目)
REQ = [
 ("/gyms/beyond/kurashiki", "BEYOND 倉敷店", "A8（12/10 棚卸し）", "提携終了（12/9）：A8 リンクを外し公式店舗ページを表示", "ff4469c", ""),
 ("/gyms/beyond/kakegawa", "BEYOND 掛川店", "A8（12/10 棚卸し）", "提携終了（10/7）：A8 リンクを外し公式店舗ページを表示", "ff4469c", ""),
 ("/gyms/beyond/omotesando", "BEYOND 渋谷表参道店", "A8（12/10 棚卸し）", "店名変更：渋谷宮益坂店→渋谷表参道店", "ff4469c", "店舗名"),
 ("/gyms/beyond/wako", "BEYOND 和光市店", "A8（12/10 棚卸し）", "店名変更：和光店→和光市店", "ff4469c", "店舗名"),
 ("/gyms/rizap/omiyanishi", "RIZAP 大宮西口店", "A8（12/10 棚卸し）", "移転：住所・アクセスを新住所に", "ff4469c", "住所 アクセス"),
 ("/gyms/rizap/ishikawa", "RIZAP 金沢店", "A8（12/10 棚卸し）", "移転：住所・アクセスを新住所に", "ff4469c", "住所 アクセス"),
 ("（記事の掲載欄）ルルト新潟店", "ルルト新潟店", "felmat（12/15）", "修正依頼の内容に合わせて掲載欄を修正", "46f96dc", ""),
 ("（記事の掲載欄・店舗22件）Apple GYM", "Apple GYM", "felmat 4532（12/25 0時 提携終了）", "計測リンクを公式サイト（applegym.jp）へ戻す。文言の変更なし", "fb9f810", ""),
]
props = {}
for f in sorted(glob.glob(os.path.join(V, "redo/g3/*.csv"))) + sorted(glob.glob(os.path.join(V, "redo/g1/*.csv"))) + sorted(glob.glob(os.path.join(V, "redo/g2/*.csv"))) + sorted(glob.glob(os.path.join(V, "results/*.csv"))) + [os.path.join(V, "redo/rule45-g12.csv")]:
    if "batch" in os.path.basename(f) or "addr" in os.path.basename(f): continue
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        if r.get("判定") == "不一致": props.setdefault(r["店舗URL"], []).append((r["項目"], r.get("当サイトの値", ""), r.get("公式の値", ""), r.get("修正案", ""), os.path.basename(f)))
out = []
for p, name, asp, what, cm, items in REQ:
    st = "掲載中" if p in S else ("店舗ページなし（記事の掲載欄のみ）" if p.startswith("（") else "店舗データなし")
    ps = props.get(p, [])
    hit = [x for x in ps if items and x[0] in items.split()]
    if not ps:
        out.append([p, name, asp, what, cm, st, "", "", "", "", "修正案なし", ""])
    for x in ps:
        out.append([p, name, asp, what, cm, st, x[0], x[1][:200], x[2][:200], x[3][:200], "ぶつかる" if x in hit else "ぶつからない", x[4]])
with open(os.path.join(V, "redo/asp-requests.csv"), "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.writer(fo, lineterminator="\n")
    w.writerow(["店舗URL", "店舗名", "ASP・依頼", "依頼内容", "依頼で直したcommit", "掲載の状態", "項目", "当サイトの値", "公式の値", "修正案", "依頼との関係", "照合結果"]); w.writerows(out)
from collections import Counter
print(len(out), Counter(r[10] for r in out))
for r in out: print(r[1], "|", r[6], "|", r[10], "|", r[8][:50])
