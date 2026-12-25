#!/usr/bin/env python3
"""出典URLのページにその数字があるかを確かめ、無ければ値が実際に載っているページに出典URLを差し替える（tomomi-2 1585955201142095963）。
・対象：redo/g3/<brand>.csv の「公式の値」にある3桁以上の数字（金額・郵便番号・番地の一部など。カンマは除いて比べる）
・出典URLのページ（保存した HTML を text() に通したもの）に全部あれば、そのまま
・無ければ、同じブランドの保存ページ（同じホスト）から全部の数字が載っているページを探し、出典URLを差し替える（複数なら「 ／ 」で併記。数字ごとに別ページなら、それぞれのページを併記）
・どのページにも無い数字はメモに「⚠出典ページで数字を確認できず：…」と書く（画像だけの値など）
使い方：python3 scripts/verify/verify_src.py <brand> [...]   （redo3.py の後に実行。CSV を上書き）
"""
import csv, glob, os, re, sys
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, text
import unicodedata
S = "/private/tmp/claude-501/s/998897644518/scratchpad"
G1 = "--g1" in sys.argv
if G1: sys.argv.remove("--g1")
G2 = "--g2" in sys.argv
if G2: sys.argv.remove("--g2")
G = os.path.join(ROOT, "docs/verify-2026/redo/g1" if G1 else "docs/verify-2026/redo/g2" if G2 else "docs/verify-2026/redo/g3")
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u.split("#")[0]))
IDX = {}
for p in glob.glob(f"{S}/*/pages*/*.html"): IDX.setdefault(os.path.basename(p)[:-5], p)
IDXT = {}
for p in glob.glob(f"{S}/*/rendered/*.html"): IDXT.setdefault(os.path.basename(p)[:-5], []).append(p)  # ブラウザで描画した HTML（miles など）
for p in glob.glob(f"{S}/*/pages*/*.txt"): IDXT.setdefault(os.path.basename(p)[:-4], []).append(p)  # 本文の写し（ブラウザで描画した crategym など）も合わせて読む
IDX2 = {}
for k, p in IDX.items(): IDX2.setdefault(re.sub(r"[^A-Za-z0-9]", "", k), p)
_T = {}
def _read(p):
    """文字コードを meta charset から判定して読む（Shift_JIS のページを UTF-8 として読まない）"""
    b = open(p, "rb").read()
    m = re.search(rb'charset=["\']?([A-Za-z0-9_-]+)', b[:3000])
    enc = (m.group(1).decode().lower() if m else "utf-8")
    enc = {"shift_jis": "cp932", "x-sjis": "cp932", "sjis": "cp932", "windows-31j": "cp932", "euc-jp": "euc_jp"}.get(enc, enc)
    try: return b.decode(enc, errors="ignore")
    except LookupError: return b.decode("utf-8", errors="ignore")
def page_text(key):
    if key not in _T:
        p = IDX.get(key) or IDX.get(key + "_") or IDX.get(key.rstrip("_")) or IDX2.get(re.sub(r"[^A-Za-z0-9]", "", key))
        t = text(_read(p)) if p else ""
        for k2 in (key, key + "_", key.rstrip("_")):
            for q in IDXT.get(k2, []): t += "\n" + (text(_read(q)) if q.endswith(".html") else _read(q))
        _T[key] = unicodedata.normalize("NFKC", t).replace(",", "") if t else None
    return _T[key]
def url_of(key, host_urls):
    return host_urls.get(key)
def nums(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"https?://\S+", "", s)
    return sorted({x.replace(",", "") for x in re.findall(r"(?<![/\d])\d[\d,]{2,}(?!\d)", s) if len(x.replace(",", "")) >= 3})
import json
URLMAP = {}
def _walk(x):
    if isinstance(x, dict): [ _walk(v) for v in x.values() ]
    elif isinstance(x, list): [ _walk(v) for v in x ]
    elif isinstance(x, str):
        for u in re.findall(r"https?://[^\s\"'）)、，,|]+", x): URLMAP.setdefault(fn(u), u)
for jf in glob.glob(os.path.join(ROOT, "docs/verify-2026/config/*.json")) + glob.glob(os.path.join(ROOT, "docs/verify-2026/official3/*.json")) + glob.glob(os.path.join(ROOT, "docs/verify-2026/official1/*.json")) + glob.glob(os.path.join(ROOT, "docs/verify-2026/official2/*.json")):
    try: _walk(json.load(open(jf, encoding="utf-8")))
    except Exception: pass
def candidates(urls):
    hosts = {urlparse(u).netloc for u in urls if u.startswith("http")}
    out = {}
    for k in IDX:
        for h in hosts:
            if k.startswith(re.sub(r"[^A-Za-z0-9_-]", "_", h)): out[k] = URLMAP.get(k) or ("https://" + h + "/" + k[len(re.sub(r"[^A-Za-z0-9_-]", "_", h)):].strip("_").replace("_", "/") + "/（推定）")
    return out
KW = {"入会金": r"入会|事務手数料|登録費|会員登録|年会費", "体験": r"体験|トライアル|お試し|カウンセリング", "レンタル": r"レンタル|タオル|ウェア|シューズ|アメニティ|手ぶら",
      "支払い方法": r"支払|決済|カード|振込", "キャンペーン": r"キャンペーン|OFF|割|無料|限定|お試し|今だけ|先着|モニター|→|周年|通常"}
def has(k, n, item):
    t = page_text(k)
    if not t or n not in t: return False
    kw = KW.get(item)
    if not kw: return True
    return any(re.search(kw, t[max(0, m.start() - 60): m.end() + 60]) for m in re.finditer(re.escape(n), t))
def run(brand):
    f = os.path.join(G, f"{brand}.csv")
    R = list(csv.reader(open(f, encoding="utf-8-sig"))); H = R[0]; ix = {h: i for i, h in enumerate(H)}
    ch = miss = 0
    allsrc = sorted({u.strip() for r in R[1:] for u in r[ix["出典URL"]].split("／") if u.strip().startswith("http")})
    cand = candidates(allsrc)
    store_urls = {}
    for r in R[1:]:
        for u in r[ix["出典URL"]].split("／"):
            if u.strip().startswith("http"): store_urls.setdefault(r[0], []).append(fn(u.strip()))
    for r in R[1:]:
        if r[ix["判定"]] not in ("一致", "不一致", "当サイト未掲載"): continue
        item = r[ix["項目"]]
        ns = nums(r[ix["公式の値"]])
        if not ns: continue
        if "画像から書き写し" in r[ix["メモ"]] or "画像の表記" in r[ix["公式の値"]] or "で計算" in r[ix["メモ"]]: continue  # 画像を目で読んだ値・計算した税込額  # 画像を目で読んだ値（メモに画像URL。tomomi-2 が画像で確かめる）
        srcs = [u.strip() for u in r[ix["出典URL"]].split("／") if u.strip()]
        keys = [fn(u) for u in srcs]
        if not any(page_text(k) for k in keys): continue  # 出典を保存していない（判定できない）
        lack = [n for n in ns if not any(has(k, n, item) for k in keys)]
        if item.startswith("キャンペーン"):  # 旧→新の組で出る金額は、引いた出典ページにあればよい（取り消し線の表など語が離れる）
            lack = [n for n in lack if not any(n in (page_text(k) or "") for k in keys)]
        if not lack: continue
        own = list(dict.fromkeys(store_urls.get(r[0], [])))
        order = [k for k in own if k in cand or page_text(k)] + [k for k in cand if k not in own and k in URLMAP] + [k for k in cand if k not in own and k not in URLMAP]
        name = lambda k: URLMAP.get(k) or cand.get(k) or k
        one = [k for k in order if all(has(k, n, item) for n in ns)]
        if one: new = [name(one[0])]
        else:
            new = [u for u, k in zip(srcs, keys) if any(has(k, n, item) for n in ns)]; unk = []
            for n in lack:
                ps = [k for k in order if has(k, n, item)]
                if ps:
                    if name(ps[0]) not in new: new.append(name(ps[0]))
                else: unk.append(n)
            if unk:
                r[ix["メモ"]] = (r[ix["メモ"]] + "　⚠出典ページで数字を確認できず：" + "・".join(unk)).strip(); miss += 1
            if not new: new = srcs
        if new != srcs: r[ix["出典URL"]] = " ／ ".join(new); ch += 1
    with open(f, "w", newline="", encoding="utf-8-sig") as fo:
        csv.writer(fo, lineterminator="\n").writerows(R)
    print(brand, "出典URLを差し替え", ch, "／ 数字を確認できず", miss)
for b in sys.argv[1:]: run(b)
