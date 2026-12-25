#!/usr/bin/env python3
"""日次報告用：全ブランドの照合結果を1ファイルにまとめ、店舗ごとの状態一覧を作る。
出力 docs/verify-2026/report-<日付>/ 照合結果_全件.csv・店舗別状態.csv・集計.txt"""
import csv, json, glob, os, sys, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-25"
out = os.path.join(ROOT, f"docs/verify-2026/report-{D}"); os.makedirs(out, exist_ok=True)
st, src = {}, {}
for f in sorted(glob.glob(os.path.join(ROOT, "docs/verify-2026/results/*.status.json"))):
    b = os.path.basename(f).replace(".status.json", "")
    for k, v in json.load(open(f)).items(): st[k] = v; src[k] = b
rows = []; hdr = None
for f in sorted(glob.glob(os.path.join(ROOT, "docs/verify-2026/results/*.csv"))):
    b = os.path.basename(f)[:-4]
    with open(f, encoding="utf-8-sig") as fh:
        r = list(csv.reader(fh)); hdr = ["結果ファイル"] + r[0]
        # 状態ファイルが別ブランドのもの（再照合で移った店）は除く
        rows += [[b] + x for x in r[1:] if src.get(x[0]) == b]
with open(os.path.join(out, "照合結果_全件.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(hdr); w.writerows(rows)
G = list(csv.DictReader(open(os.path.join(ROOT, "docs/verify-2026/stores-groups-20261225.csv"), encoding="utf-8-sig")))
cnt = collections.Counter(); jc = collections.Counter()
with open(os.path.join(out, "店舗別状態.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["区分", "ブランド名", "店舗名", "店舗URL", "状態", "結果ファイル", "不一致の項目"])
    bad = collections.defaultdict(set)
    for r in rows:
        if r[7] == "不一致": bad[r[1]].add(r[4])
    for g in G:
        s = st.get(g["店舗URL"], "残り"); cnt[(g["区分"][:1], s)] += 1
        w.writerow([g["区分"], g["ブランド名"], g["店舗名"], g["店舗URL"], s, src.get(g["店舗URL"], ""), "・".join(sorted(bad.get(g["店舗URL"], [])))])
for r in rows: jc[r[7]] += 1
tot = collections.Counter(); [tot.__setitem__(s, tot[s] + n) for (k, s), n in cnt.items()]
txt = f"全{len(G)}店：照合済み {tot['照合済み']}／照合できない {tot['照合できない']}／残り {tot['残り']}\n" + \
      "\n".join(f"{k}: " + "・".join(f"{s} {cnt[(k, s)]}" for s in ("照合済み", "照合できない", "残り")) for k in "①②③") + \
      f"\n項目の判定：" + "・".join(f"{k} {v}" for k, v in jc.most_common())
open(os.path.join(out, "集計.txt"), "w").write(txt + "\n"); print(txt)
