#!/usr/bin/env python3
"""textmatch 用の設定を作る：公式の店舗URL候補を取得し、当サイトの各店舗に割り当てる。
割り当て：①URL末尾のスラッグが当サイトのスラッグと同じ ②候補ページ本文に当サイトの番地がある ③候補ページの店名が一致
使い方：python3 make_cfg.py <brand> <保存先フォルダ> <候補URLを1行1件で書いたファイル> [extra URL ...]
"""
import sys, os, re, json, subprocess, time, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
br, out, lst = sys.argv[1], sys.argv[2], sys.argv[3]; extra = sys.argv[4:]
PREFER = {u.rstrip("/") for u in os.environ.get("PREFER", "").split() if u}
os.makedirs(os.path.join(out, "pages"), exist_ok=True)
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
cands = []
for l in open(lst):  # 末尾スラッシュ違いの重複を除く
    l = l.strip()
    if l and l.rstrip("/") not in {c.rstrip("/") for c in cands}: cands.append(l)
for u in cands + extra:
    p = os.path.join(out, "pages", fn(u) + ".html")
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        subprocess.run(["curl", "-s", "-L", "-m", "25", "-A", "Mozilla/5.0", "-o", p, u]); time.sleep(1)
def R(u):
    p = os.path.join(out, "pages", fn(u) + ".html")
    return norm(text(open(p, encoding="utf-8", errors="ignore").read())) if os.path.exists(p) and os.path.getsize(p) > 500 else ""
T = {u: R(u) for u in cands}
S = {k: v for k, v in stores().items() if k.startswith(f"/gyms/{br}/")}
res = {}; how = {}
for path, v in S.items():
    slug = path.split("/")[-1].lower(); hit = [u for u in cands if u.rstrip("/").split("/")[-1].lower() in (slug, slug.replace("-", ""), f"gym-{slug}")]
    if len(hit) == 1: res[path] = hit[0]; how[path] = "slug"; continue
    cut = re.sub(r"^.*?[市区町村郡]", "", re.sub(r"^.*?[都道府県]", "", addr_core(v.get("address", "")))).split("(")[0]
    hit = [u for u, t in T.items() if len(cut) >= 5 and norm(cut) in t]
    if len(hit) > 1:  # 店舗一覧がフッターにあるサイトは全候補に番地が出る→ページ冒頭に番地か店名がある候補に絞る
        base0 = norm(re.sub(r"店$", "", v.get("name", "")))
        hit = [u for u in hit if norm(cut) in T[u][:1500] or (len(base0) >= 2 and base0 in T[u][:600])] or hit
    if len(hit) > 1:  # まだ複数：店舗一覧（PREFER）→ URLが最も短いページ（単店サイトのトップ等）
        # 番地が本文の最も前に出るページ（フッターの店舗一覧ではなく本文に住所がある店舗ページ）。同位なら店舗一覧→URLが短い順
        hit = sorted(hit, key=lambda u: (bool(re.search(r"legal|terms|kiyaku|outline|reserve|claim|company|about|guide|form|inquiry|entry|trial|counsel", u)), T[u].find(norm(cut)), u.rstrip("/") not in PREFER, len(u)))[:1]
        how[path] = "address-multi"; res[path] = hit[0]; continue
    if len(hit) == 1: res[path] = hit[0]; how[path] = "address"; continue
    base = norm(re.sub(r"店$", "", v.get("name", "")))
    hit = [u for u, t in T.items() if len(base) >= 2 and (base + "店") in t[:3000]]
    # 店名だけの一致はナビ・フッターで誤割当が出る（soragym で発生）ため採用しない
    res[path] = ""; how[path] = "none"
from collections import Counter
cfg = {"brand": br, "kubun": "③その他", "stores": res, "extra": extra, "list_url": cands[0] if cands else ""}
json.dump(cfg, open(os.path.join(out, "cfg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(br, len(S), Counter(how.values()), [p for p, h in how.items() if h == "none"])
