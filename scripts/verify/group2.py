#!/usr/bin/env python3
"""区分② 問い合わせで新規作成した店舗（26店・8ブランド）の公式照合。
方法：データ内の公式URL（店舗ページ）と各ブランドの料金ページを取得し、当サイトの値が公式ページ本文にあるかを確認する。
  見つかった → 一致／番地・時刻・金額が見つからない → 「公式に記載なし」（メモに「本文に同じ値が見つからない」）
  ※ 値の不一致を自動では断定しない。食い違いの疑いはメモに書き、目視で確かめる
規約：各サイトの robots.txt は店舗・料金ページを許可（2026-12-25 確認。dandy-house-dc.jp は /wp-content/ 等のみ不許可）
使い方：python3 scripts/verify/group2.py <取得済みHTMLのフォルダ>（pages/ と extra/）
"""
import sys, os, re, json, glob, csv
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; W = Writer("group2", DATE); K = "②問い合わせから新規作成"
def fn(u): return re.sub(r"[/.]", "_", re.sub(r"^https?://", "https:__", u))
import unicodedata
def R(p):
    try: return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text(open(p, encoding="utf-8", errors="ignore").read())))
    except FileNotFoundError: return ""
def T(p): return norm(R(p))
EXTRA = {"bodyhl": ["https://bodyhackerslab.com/"], "dandyhouse": ["https://www.dandy-house-dc.jp/price/"], "estretch": ["https://e-stretch.jp/price"],
         "feerie": ["https://feerie-gym.com/"], "fitjaemi": ["https://fitjaemi.jp/menu/", "https://fitjaemi.jp/menu/visitor/", "https://fitjaemi.jp/menu/membership/"],
         "gymgym": ["https://gymgym.net/plan/"], "quickpersonal": ["https://quick-personal.jp/price/"], "repupgym": []}
def extra_path(u):
    a = os.path.join(SRC, "extra", fn(u) + ".html"); b = os.path.join(SRC, "extra", re.sub(r"[/.]", "_", re.sub(r"^https?://", "", u)) + ".html")
    return a if os.path.exists(a) else b
G = {r["店舗URL"]: r for r in csv.DictReader(open(os.path.join(ROOT, "docs/verify-2026/stores-groups-20261225.csv"), encoding="utf-8-sig")) if r["区分"].startswith("②")}
done = {}
for f in glob.glob(os.path.join(ROOT, "docs/verify-2026/results/*.status.json")):
    if not f.endswith("group2.status.json"): done.update(json.load(open(f)))
BRAND_MEMO = {"bodyhl": "。公式トップの料金表は月2回コースのみ（最低7か月21,890円・最低3か月26,290円・継続条件なし32,890円／税込）。当サイトの週1回の額はそれぞれの2倍で、週1回・週2回の料金は公式本文に無い",
              "repupgym": "。店舗ページの料金（#course）は本文テキストに無く、金額を確認できない（画像の可能性）"}
S = stores(); summary = {}
def yen_forms(x): return {f"{x:,}", str(x)}
for path, g in sorted(G.items()):
    if path in done: continue
    v = S.get(path, {}); nm = v.get("name", g["店舗名"]); br = path.split("/")[2]; url = g["公式URL(データ内)"]
    page = T(os.path.join(SRC, "pages", fn(url) + ".html"))
    if not page: W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", url, "公式ページを取得できない"); summary[path] = "照合できない"; continue
    pool = page + "".join(T(extra_path(u)) for u in EXTRA.get(br, []))
    raw = R(os.path.join(SRC, "pages", fn(url) + ".html")) + "".join(R(extra_path(u)) for u in EXTRA.get(br, []))
    srcs = " ／ ".join([url] + EXTRA.get(br, []))
    # 店舗名
    base = re.sub(r"店$", "", nm.split("・")[0]); hit = norm(base) in page
    W.add(path, nm, K, "店舗名", nm, nm if hit else "", "一致" if hit else "公式に記載なし", url, "" if hit else "公式ページ本文に店名が見つからない")
    # 住所（番地まで）
    a = v.get("address", ""); core = addr_core(a); core_tail = re.sub(r"^.*?[都道府県]", "", core)
    cut = core_tail.split("(")[0]
    if "記載がありません" in a: W.add(path, nm, K, "住所", a, "", "公式に記載なし", url, "当サイトも「番地以下は公式サイトに記載がありません」と記載")
    else:
        hit = norm(cut) in pool
        W.add(path, nm, K, "住所", a, cut if hit else "", "一致" if hit else "公式に記載なし", url, "番地まで一致（建物名は未照合）" if hit else "公式ページ本文に同じ番地が見つからない（要目視）")
    # アクセス
    acc = access_parts(v.get("access", ""))
    if not acc: W.add(path, nm, K, "アクセス", v.get("access", ""), "", "照合できない", url, "当サイトの表記から駅と徒歩分数を読み取れない" if v.get("access") else "当サイトにアクセスの記載なし")
    else:
        miss = [f"{s}駅{m}分" for s, m in acc if not re.search(re.escape(norm(s)) + r"[^分]{0,40}?" + rf"(?<!\d){m}分", pool)]
        W.add(path, nm, K, "アクセス", v.get("access", ""), "" if miss else v.get("access", ""), "一致" if not miss else "公式に記載なし", url, ("本文に同じ駅・分数が見つからない：" + "・".join(miss)) if miss else "")
    # 営業時間
    oh = v.get("openingHours", ""); times = sorted(set(re.findall(r"\d{1,2}:\d{2}", unicodedata_norm(oh)))) if False else sorted(set(re.findall(r"\d{1,2}:\d{2}", norm(oh))))
    if not times: W.add(path, nm, K, "営業時間", oh, "", "照合できない" if oh else "公式に記載なし", url, "当サイトに時刻の記載なし" if oh else "")
    else:
        miss = [t for t in times if t not in pool and t.lstrip("0") not in pool and ("0" + t) not in pool]
        W.add(path, nm, K, "営業時間", oh, "" if miss else oh, "一致" if not miss else "公式に記載なし", url, ("本文に見つからない時刻：" + "・".join(miss)) if miss else "")
    # 料金・入会金・体験
    for p in v.get("pricePlans") or []:
        if p.get("price") is None: continue
        hit = any(x in raw for x in yen_forms(p["price"]))
        W.add(path, nm, K, "料金プラン", f'{p["name"]}：{p["price"]:,}円', f'{p["price"]:,}円' if hit else "", "一致" if hit else "公式に記載なし", srcs, "金額のみ照合（プラン名の対応は未確認）" if hit else "公式ページ本文に同じ金額が見つからない（要目視）" + BRAND_MEMO.get(br, ""))
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee")})
    for x in fees:
        hit = any(y in raw for y in yen_forms(x))
        W.add(path, nm, K, "入会金", f"{x:,}円", f"{x:,}円" if hit else "", "一致" if hit else "公式に記載なし", srcs)
    tp = v.get("trialPlan1Price")
    if tp not in (None, ""):
        tp = int(tp); hit = (tp == 0 and ("無料" in pool or "0円" in pool)) or (tp > 0 and any(y in raw for y in yen_forms(tp)))
        W.add(path, nm, K, "体験", f"{tp:,}円", f"{tp:,}円" if hit else "", "一致" if hit else "公式に記載なし", srcs, "0円は「無料」の記載で確認" if hit and tp == 0 else "")
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/group2.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows))
