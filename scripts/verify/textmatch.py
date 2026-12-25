#!/usr/bin/env python3
"""ブランド別の本文照合（区分③の多ブランド向け。group2.py と同じ方式）。
設定 JSON：{"brand": slug, "kubun": "③その他", "note": 規約・robots の確認メモ, "stores": {店舗パス: 公式店舗URL or ""}, "extra": [料金ページ等のURL], "memo": {項目: 追記メモ}}
取得HTMLは <dir>/pages/<URLをファイル名化>.html（fetch_pages.sh で作成）
当サイトの値が公式ページ本文にある → 一致／無い → 公式に記載なし（要目視）。店舗URLが無い店 → 照合できない
使い方：python3 scripts/verify/textmatch.py <設定JSON> <取得HTMLフォルダ>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
cfg = json.load(open(sys.argv[1], encoding="utf-8")); SRC = sys.argv[2]; DATE = "2026-12-25"
BR = cfg["brand"]; K = cfg.get("kubun", "③その他"); MEMO = cfg.get("memo", {})
W = Writer(BR, DATE)
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def R(u):
    p = os.path.join(SRC, "pages", fn(u) + ".html")
    if not u or not os.path.exists(p) or os.path.getsize(p) < 500: return ""
    t = text(open(p, encoding="utf-8", errors="ignore").read())
    if re.search(r"404|ページが見つかりません|Not Found|NOT_FOUND|お探しのページ", t[:200]): return ""  # 公式側で削除されたページ
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))
EX = "".join(R(u) for u in cfg.get("extra", []))
S = stores(); summary = {}
def yen(x): return {f"{x:,}", str(x)}
for path in sorted(cfg["stores"]):
    url = cfg["stores"][path]; v = S.get(path, {}); nm = v.get("name", "")
    raw = R(url)
    if not url and cfg.get("skip_unmatched"): continue  # 自動割当で見つからない店は「残り」のまま（手作業で再確認）
    if not raw:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", cfg.get("store_src", {}).get(path) or url or cfg.get("list_url", ""), cfg.get("store_memo", {}).get(path) or (MEMO.get("nostore", "公式の店舗一覧に該当する店舗ページが無い") if not url else "公式の店舗ページを取得できない"))
        summary[path] = "照合できない"; continue
    page = norm(raw); allraw = raw + EX; pool = page + norm(EX); srcs = " ／ ".join([url] + cfg.get("extra", []))
    base = re.sub(r"店$", "", nm.split("・")[0].split("（")[0]); hit = norm(base) in page
    W.add(path, nm, K, "店舗名", nm, nm if hit else "", "一致" if hit else "公式に記載なし", url, "" if hit else "公式ページ本文に店名が見つからない（要目視）")
    oa = cfg.get("official_addr", {}).get(path)
    if oa:  # 手作業で公式ページから写した住所がある店：番地まで比べて一致／不一致
        strip = lambda x: re.sub(r"^.*?[市区町村郡]", "", re.sub(r"^.*?[都道府県]", "", addr_core(re.sub(r"〒?\s*\d{3}-?\d{4}", "", x)))).split("(")[0]
        def key(x):  # (町名の末尾3字, 番地) 。漢数字の丁目・部首字・通り名・郵便番号の揺れを吸収
            x = re.sub(r"〒?\s*\d{3}-?\d{4}", "", unicodedata.normalize("NFKC", x).replace("⻄", "西")); x = re.sub(r"(\d)\s+(\d)", r"\1-\2", x)
            for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目")
            n = norm(x); m = re.search(r"(\D{1,3}?)(\d+(?:-\d+)*)", re.sub(r"^.*?[都道府県]|^.*?[市郡](?=.)", "", n)) and re.search(r"([^\d-]{1,3})(\d+(?:-\d+)*)", n)
            return (m.group(1)[-2:], m.group(2)) if m else (n, "")
        ka, ko = key(v.get("address", "")), key(oa)
        a = v.get("address", ""); same = ka[0] == ko[0] and (ka[1] == ko[1] or ka[1].startswith(ko[1] + "-") or ko[1].startswith(ka[1] + "-"))
        onpage = norm(strip(oa))[:6] in page
        W.add(path, nm, K, "住所", a, oa, "一致" if same else "不一致", url, ("番地まで一致" if same else "公式の所在地と番地が違う（移転の可能性）") + ("" if onpage else "（公式ページの表記揺れで機械照合は未確認・目視で転記）") + cfg.get("store_memo", {}).get(path, ""))
    a = v.get("address", "") if not oa else ""; cut = re.sub(r"^.*?[都道府県]", "", addr_core(a)).split("(")[0]
    if oa: pass
    elif not a: W.add(path, nm, K, "住所", "", "", "照合できない", url, "当サイトに住所の記載なし")
    else:
        hit = bool(cut) and norm(cut) in page
        if not hit:  # 都道府県・市区町村を除いた町名＋番地でも探す
            c2 = re.sub(r"^.*?[市区町村郡]", "", cut); hit = len(c2) >= 4 and norm(c2) in page
        W.add(path, nm, K, "住所", a, cut if hit else "", "一致" if hit else "公式に記載なし", url, ("番地まで一致（建物名は未照合）" if hit else "公式ページ本文に同じ番地が見つからない（要目視）") + cfg.get("store_memo", {}).get(path, ""))
    acc = access_parts(v.get("access", ""))
    if not acc: W.add(path, nm, K, "アクセス", v.get("access", ""), "", "照合できない", url, "当サイトの表記から駅と徒歩分数を読み取れない" if v.get("access") else "当サイトにアクセスの記載なし")
    else:
        miss = [f"{s}駅{m}分" for s, m in acc if not re.search(re.escape(norm(s)) + r"[^分]{0,40}?" + rf"(?<!\d){m}分", page)]
        W.add(path, nm, K, "アクセス", v.get("access", ""), "" if miss else v.get("access", ""), "一致" if not miss else "公式に記載なし", url, ("本文に同じ駅・分数が見つからない：" + "・".join(miss)) if miss else "")
    oh = v.get("openingHours", ""); times = sorted(set(re.findall(r"\d{1,2}:\d{2}", norm(oh))))
    if not times: W.add(path, nm, K, "営業時間", oh, "", "照合できない" if oh else "公式に記載なし", url, "当サイトに時刻の記載なし")
    else:
        miss = [t for t in times if not re.search(rf"(?<!\d)0?{re.escape(t.lstrip('0') or t)}", pool)]
        W.add(path, nm, K, "営業時間", oh, "" if miss else oh, "一致" if not miss else "公式に記載なし", url, ("本文に見つからない時刻：" + "・".join(miss)) if miss else "")
    for p in v.get("pricePlans") or []:
        if p.get("price") is None: continue
        hit = any(x in allraw for x in yen(p["price"]))
        W.add(path, nm, K, "料金プラン", f'{p["name"]}：{p["price"]:,}円', f'{p["price"]:,}円' if hit else "", "一致" if hit else "公式に記載なし", srcs, ("金額のみ照合（プラン名の対応は未確認）" if hit else "公式ページ本文に同じ金額が見つからない（要目視）" + MEMO.get("price", "")))
    for x in sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee")}):
        hit = any(y in allraw for y in yen(x))
        W.add(path, nm, K, "入会金", f"{x:,}円", f"{x:,}円" if hit else "", "一致" if hit else "公式に記載なし", srcs)
    tp = v.get("trialPlan1Price")
    if tp not in (None, ""):
        tp = int(tp); hit = (tp == 0 and ("無料" in allraw or "0円" in allraw)) or (tp > 0 and any(y in allraw for y in yen(tp)))
        W.add(path, nm, K, "体験", f"{tp:,}円", f"{tp:,}円" if hit else "", "一致" if hit else "公式に記載なし", srcs, "0円は「無料」の記載で確認" if hit and tp == 0 else "")
    if cfg.get("require_addr") and not oa and not any(r[0] == path and r[3] == "住所" and r[6] == "一致" for r in W.rows):
        continue  # 住所が公式本文で確認できない店は店舗の同定が弱いので「残り」（手作業で確認）
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, f"docs/verify-2026/results/{BR}.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.makedirs(os.path.join(ROOT, "docs/verify-2026/config"), exist_ok=True)
json.dump(cfg, open(os.path.join(ROOT, f"docs/verify-2026/config/{BR}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(BR, Counter(summary.values()), dict(Counter((r[3], r[6]) for r in W.rows)))
