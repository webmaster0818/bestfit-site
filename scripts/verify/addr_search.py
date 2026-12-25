#!/usr/bin/env python3
"""住所が「番地が違う」になった店について、移転と書く前に、同じブランドの公式ページ（保存済みの全ページ）から
当サイトの住所と同じ番地の店を探す。見つかれば店舗の取り違えの疑い。
使い方：python3 scripts/verify/addr_search.py <brand>=<保存フォルダ> ...
"""
import sys, os, re, csv, glob, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
G1 = "--g1" in sys.argv
if G1: sys.argv.remove("--g1")
R1 = "--redo1" in sys.argv  # ①のやり直し（redo/g1）
if R1: sys.argv.remove("--redo1")
R2 = "--redo2" in sys.argv  # ②のやり直し（redo/g2）
if R2: sys.argv.remove("--redo2")
G = os.path.join(ROOT, "docs/verify-2026/redo/g2" if R2 else "docs/verify-2026/redo/g1" if R1 else "docs/verify-2026/results" if G1 else "docs/verify-2026/redo/g3")
def nz(x):
    x = unicodedata.normalize("NFKC", x)
    for a, b in (("丁目", "-"), ("番地", "-"), ("番", "-"), ("号", ""), ("−", "-"), ("ー", "-"), ("‐", "-"), ("–", "-")): x = x.replace(a, b)
    x = re.sub(r"[一二三四五六七八九十]+(?=-)", lambda m: str("一二三四五六七八九".index(m.group()) + 1) if len(m.group()) == 1 and m.group() != "十" else m.group(), x)
    return re.sub(r"\s", "", x)
AF = os.path.join(G, "addr_search_g1.csv" if G1 else "addr_search.csv")
res = {}
if os.path.exists(AF):
    for r in csv.DictReader(open(AF, encoding="utf-8-sig")): res[r["店舗URL"]] = r
for arg in sys.argv[1:]:
    b, d = arg.split("=")
    pages = {}
    for f in glob.glob(os.path.join(d, "**", "*.html"), recursive=True):
        pages[f] = nz(text(open(f, encoding="utf-8", errors="ignore").read()))
    for r in csv.DictReader(open(f"{G}/{b}.csv", encoding="utf-8-sig")):
        if r["項目"] != "住所" or r["判定"] != "不一致" or "番地は一致" in r.get("メモ", "") or (G1 and "①" not in r.get("区分", "")): continue
        a = nz(r["当サイトの値"])
        m = re.search(r"([^\d\s都道府県市区郡]{2,}?)(\d+-\d+(?:-\d+)?)", a)
        if not m:
            m2 = re.search(r"([^\d\s都道府県市区郡]{2,}?)(\d{3,})", a)
            if not m2: print(b, r["店舗URL"], "住所を分解できない", a); continue
            m = m2
        town, ban = m.group(1)[-2:], m.group(2)
        hits = [os.path.basename(f) for f, t in pages.items() if re.search(re.escape(town) + r"\d*-?" + re.escape(ban) + r"(?!\d)", t) or re.search(re.escape(town) + re.escape(ban) + r"(?!\d)", t)]
        print(b, r["店舗URL"], r["店舗名"], "|", a, "|", town, ban, "→", hits[:5] or "公式の保存ページに同じ番地なし")
        srcu = r.get("出典URL", "").rstrip("/").split("/")[-1].lower()
        own = [h for h in hits if srcu and (re.sub(r"^gym-|\.html$", "", h).lower() in srcu or srcu in h.lower() or srcu.replace("_", "-") in h.lower())]
        if own:
            memo = f"比べた店舗ページ（{own[0]}）にも当サイトと同じ番地がある → 表記の違いによる誤判定。一致に直す"
        else:
          memo = (f"当サイトの住所（{town}{ban}）が公式の別ページ（{'・'.join(hits[:3])}）に出ている → 店舗の取り違えか公式内の食い違い。比べる店舗ページを確認" if hits else
                  f"番地が違う。公式の保存ページ{len(pages)}件に当サイトと同じ番地の店は無く、公式の店舗ページの住所は1つ → 公式の住所に更新する案")
        res[r["店舗URL"]] = {"ブランド": b, "店舗URL": r["店舗URL"], "当サイトの住所": a, "検索した番地": town + ban, "見つかったページ": "・".join(hits), "メモ": memo}

with open(AF, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, ["ブランド", "店舗URL", "当サイトの住所", "検索した番地", "見つかったページ", "メモ"], lineterminator="\n"); w.writeheader(); w.writerows(res.values())
