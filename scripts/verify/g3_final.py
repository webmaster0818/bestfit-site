#!/usr/bin/env python3
"""区分③（489店）の最終集計と、公開候補以外の店舗の一覧（tomomi-2 1585969230166233242：一覧ページから外す店を MediaXAI に確認する資料）
入力：docs/verify-2026/redo/g3/batch1〜5-stores.csv、stores-groups-20261225.csv（③の店舗の母数）
出力：docs/verify-2026/redo/g3-final.csv（公開候補以外の店舗）・g3-final.txt（集計）
"""
import csv, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
V = os.path.join(ROOT, "docs/verify-2026")
GN = "1" if "--g1" in sys.argv else "2" if "--g2" in sys.argv else "3"; KB = {"1": "①", "2": "②", "3": "③"}[GN]
NB = {"1": 8, "2": 1, "3": 5}[GN]  # バッチ数
allg3 = [r for r in csv.DictReader(open(f"{V}/stores-groups-20261225.csv", encoding="utf-8-sig")) if r["区分"].startswith(KB)]
st = {}
for n in range(1, NB + 1):
    for r in csv.DictReader(open(f"{V}/redo/g{GN}/batch{n}-stores.csv", encoding="utf-8-sig")): st[r["店舗URL"]] = dict(r, バッチ=f"batch{n}")
miss = [r["店舗URL"] for r in allg3 if r["店舗URL"] not in st]
C = Counter(st[r["店舗URL"]]["分類"] for r in allg3 if r["店舗URL"] in st)
rows = [[st[p]["バッチ"], st[p]["ブランド"], p, st[p]["店舗名"], st[p]["分類"], st[p]["要点"], st[p]["不一致の項目"]] for p in (r["店舗URL"] for r in allg3) if p in st and st[p]["分類"] != "公開候補"]
ORDER = {"閉店（公式で確認）": 0, "閉店・移転の疑い": 1, "確認できない": 2, "要確認（公開しない）": 3, "要修正": 4}
rows.sort(key=lambda r: (ORDER.get(r[4], 9), r[1], r[2]))
with open(f"{V}/redo/g{GN}-final.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["バッチ", "ブランド", "店舗URL", "店舗名", "分類", "理由・要点", "不一致の項目"]); w.writerows(rows)
L = [f"区分{KB} 最終集計：{len(allg3)}店（照合 {len(allg3) - len(miss)}店）", "／".join(f"{k} {v}" for k, v in C.most_common()), f"公開候補以外：{len(rows)}店（g{GN}-final.csv）"]
if miss: L.append("照合結果の無い店：" + "・".join(miss))
open(f"{V}/redo/g{GN}-final.txt", "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
