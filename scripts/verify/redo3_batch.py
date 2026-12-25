#!/usr/bin/env python3
"""③やり直しのバッチ（100店ごと）の送付用ファイルを作る。
使い方：python3 scripts/verify/redo3_batch.py <番号> <brand> [<brand> ...]
出力：docs/verify-2026/redo/g3/batch<番号>.csv（項目ごと）・batch<番号>-stores.csv（店舗ごとの分類）・batch<番号>.txt（集計）
"""
import sys, os, csv, json
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
G1 = "--g1" in sys.argv
if G1: sys.argv.remove("--g1")
G2 = "--g2" in sys.argv
if G2: sys.argv.remove("--g2")
G = os.path.join(ROOT, "docs/verify-2026/redo/g1" if G1 else "docs/verify-2026/redo/g2" if G2 else "docs/verify-2026/redo/g3"); n = sys.argv[1]; B = sys.argv[2:]
rows = []; st = []; H = None
BN = []
for bt in B:
    b, _, rg = bt.partition("@")  # 「beyond@0:100」＝店舗URL順で0〜99番目だけ（100店ずつに分ける）
    R = list(csv.reader(open(f"{G}/{b}.csv", encoding="utf-8-sig"))); H = R[0]
    S = json.load(open(f"{G}/{b}.status.json", encoding="utf-8"))
    if rg:
        a, z = (int(x) if x else None for x in rg.split(":")); keep = set(sorted(S)[a:z])
        S = {k: v for k, v in S.items() if k in keep}; R = [H] + [r for r in R[1:] if r[0] in keep]
        BN.append(f"{b}（{len(S)}店）")
    else: BN.append(b)
    rows += R[1:]
    cnt = Counter((r[0], r[5]) for r in R[1:])
    for p, v in sorted(S.items()):
        bad = sorted({r[2] for r in R[1:] if r[0] == p and r[5] == "不一致"})
        st.append([b, p, R[1:][[r[0] for r in R[1:]].index(p)][1], v["分類"], cnt[(p, "一致")], cnt[(p, "不一致")], cnt[(p, "公式に記載なし")], cnt[(p, "当サイト未掲載")], "・".join(bad), v["要点"]])
with open(f"{G}/batch{n}.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(H); w.writerows(rows)
with open(f"{G}/batch{n}-stores.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["ブランド", "店舗URL", "店舗名", "分類", "一致", "不一致", "公式に記載なし", "当サイト未掲載", "不一致の項目", "要点"]); w.writerows(st)
L = [f"バッチ{n}：{len(st)}店（{'・'.join(BN)}）", "分類：" + "／".join(f"{k} {v}" for k, v in Counter(r[3] for r in st).most_common()),
     "項目の判定：" + "／".join(f"{k} {v}" for k, v in Counter(r[5] for r in rows).most_common()),
     "不一致の項目（行数）：" + "／".join(f"{k} {v}" for k, v in Counter(r[2] for r in rows if r[5] == "不一致").most_common())]
for b in dict.fromkeys(x.partition("@")[0] for x in B):
    c = Counter(r[3] for r in st if r[0] == b); L.append(f"  {b}: {sum(c.values())}店 " + "／".join(f"{k}{v}" for k, v in c.items()))
open(f"{G}/batch{n}.txt", "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
