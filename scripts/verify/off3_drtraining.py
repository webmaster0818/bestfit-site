#!/usr/bin/env python3
"""Dr.トレーニング（/gyms/drtraining/*）の公式の値を書き写す（区分③やり直し）。
公式：drtraining.jp/location/<店>/ の店舗ページ（営業時間・住所・最寄り駅・店舗別の料金・レンタル料金）と /price/（入会金・体験の通常価格）
・入会金：/price/ に「￥35,600 → 今なら ￥0」、体験「￥7,100 → 今なら ￥0」（期限の記載なし）。店舗ページは ￥0 表記
・支払い方法：/price/ の「現金、請求書、銀行振込」は法人会員の欄のため、個人の支払い方法は公式に記載なしとする
・レンタル：ウェア上下500円・タオル大300円/小200円。シューズは不要（裸足でトレーニング）
使い方：python3 scripts/verify/off3_drtraining.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; PR = "https://drtraining.jp/price/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/drtraining.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def yen(s): return int(s.replace(",", "").replace(" ", ""))
out = {"brand": "drtraining", "list_url": cfg.get("list_url", ""), "common": {
    "fee": {"text": "通常35,600円（税込）。現在「今なら0円」（店舗ページも0円表記）", "prices": [35600, 0], "fix": f"通常35,600円を主にし、「今なら0円（キャンペーン中・2026-12-25確認・期限の記載なし）」を添える", "src": PR},
    "trial": {"text": "体験トレーニング 通常7,100円。現在「今なら0円」", "prices": [7100, 0], "fix": "通常7,100円を主にし、「今なら0円（キャンペーン中・2026-12-25確認・期限の記載なし）」を添える", "src": PR},
    "payment": None, "payment_src": PR,
    "rental": {"text": "ウェア上下500円・タオル大300円／小200円（税込）。シューズは不要（裸足でトレーニング）", "items": {"ウェア": "有料", "タオル": "有料"}}},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    f = os.path.join(SRC, "pages", fn(u) + ".html") if u else ""
    if not u or not os.path.exists(f) or os.path.getsize(f) < 500:
        out["stores"][p] = {"status": "nostore", "src": u or cfg.get("list_url", ""), "memo": cfg.get("store_memo", {}).get(p) or "公式の店舗一覧に該当する店舗ページが無い"}; continue
    s = " | ".join(text(open(f, encoding="utf-8", errors="ignore").read()).split("\n"))
    if re.search(r"404|ページが見つかりません|Not Found", s[:300]):
        out["stores"][p] = {"status": "nostore", "src": u, "memo": "公式の店舗ページが404（削除済み）"}; continue
    o = {"src": u, "price_src": u + "#price"}
    m = re.search(r"Dr\.トレーニング ?(\S+?店)(?:へのアクセス| \| \S+のパーソナル|の料金| \| 料金)", s) or re.search(r"Dr\.トレーニング ?(\S+?店)", s); o["name"] = m.group(1) if m else None
    m = re.search(r"営業時間 \| (.+?) \| 住所", s); o["hours"] = m.group(1) if m else ""
    o["closed"] = None
    m = re.search(r"住所 \| (?:〒[\d\-]+ \| )?(.+?) \| 電話番号", s); o["address"] = m.group(1).replace(" | ", " ") if m else ""
    m = re.search(r"最寄り駅 \| (.+?) \| (?:無料カウンセリング|GOOGLE)", s); o["access"] = m.group(1).replace(" | ", "／") if m else ""
    mi = re.search(r"店の(?: \| )?料金 \| PRICE", s); i = mi.start() if mi else -1; j = min([x for x in (s.find("全プラン共通", i), s.find("有料オプション", i), s.find("安心して始めていただくための", i)) if x > 0] or [len(s)])
    T = [x.strip() for x in s[i:j].split(" | ")]
    plans = []; sec = None; cnt = None; mins = None; fee = trial = None; seen_work = False; last_sec_plans = []
    def P(x):
        x = x.replace(",", "").replace(" ", "")
        m = re.fullmatch(r"[￥¥](\d+)(〜|～)?(?:(\d+))?", x)
        if m: return int(m.group(1)), (int(m.group(3)) if m.group(3) else None), bool(m.group(2))
        m = re.fullmatch(r"(\d+)回[:：](\d+)円", x)
        if m: return int(m.group(2)), None, False
        return None
    k = 0
    while k < len(T):
        t = T[k]; nx = T[k + 1] if k + 1 < len(T) else ""
        if re.match(r"入会(金|費)$", t) and P(nx): fee = P(nx)[0]; k += 2; continue
        if t.startswith("体験トレーニング") and P(nx): trial = P(nx)[0]; k += 2; continue
        if t.startswith("ライフメイクプラン"): sec = "セミパーソナル 定額" if seen_work else "ライフメイクプラン（定額）"; cnt = mins = None
        elif t.startswith("ワークアウトプラン"): sec = "ワークアウトプラン（チケット）"; seen_work = True; cnt = mins = None
        elif t == "4回スタートプラン": sec = "初回限定 4回スタートプラン"; cnt = 4; mins = None
        elif re.fullmatch(r"月(\d+)回(プラン|チケット)", t): cnt = int(re.match(r"月(\d+)", t).group(1)); mins = None
        elif re.fullmatch(r"(\d+)回チケット", t): cnt = int(re.match(r"\d+", t).group(0)); mins = None
        elif re.fullmatch(r"\d+回", t) and nx == "チケット": cnt = int(re.match(r"\d+", t).group(0)); mins = None
        elif re.fullmatch(r"(\d+)分トレーニング", t): mins = int(re.match(r"\d+", t).group(0))
        elif t in ("￥", "¥") and re.fullmatch(r"[\d,]+", nx):
            plans.append({"sec": sec, "count": cnt, "minutes": mins, "price": int(nx.replace(",", "")), "from": False}); k += 2; continue
        elif P(t) and T[k - 1] in ("月会費", "年会費・月会費"): k += 1; continue
        elif P(t) and sec != "skip":
            pr, hi, frm = P(t)
            if T[k - 1] != "1回あたり" and not t.endswith("/1回") and fee is not None or True:
                if T[k - 1] == "1回あたり": k += 1; continue
                plans.append({"sec": sec or "都度（1回）", "count": cnt if sec else 1, "minutes": mins, "price": pr, "hi": hi, "from": frm})
        m = re.match(r"※全ての回数で、(\d+)分トレーニングの場合の価格", t)
        if m:
            for q in plans:
                if q["sec"] == sec and q["minutes"] is None: q["minutes"] = int(m.group(1))
        k += 1
    o["plans"] = []
    for q in plans:
        lab = f'{q["sec"]} ' + (f'{q["count"]}回 ' if q["count"] and q["count"] > 1 else "") + (f'{q["minutes"]}分 ' if q["minutes"] else "") + f'{q["price"]:,}円' + (f'〜{q["hi"]:,}円' if q.get("hi") else "〜" if q["from"] else "") + "（税込）"
        r = {"label": lab, "count": q["count"], "minutes": q["minutes"], "price": q["price"]}
        if q.get("hi"): r["range"] = [q["price"], q["hi"]]
        if q["from"]: r["memo"] = "「〜」付きの下限価格"
        o["plans"].append(r)
    if fee is not None:
        o["fee"] = {"text": f"店舗ページ {fee:,}円" + ("（/price/ では通常35,600円→今なら0円・期限の記載なし）" if fee == 0 else "（税込）"), "prices": [fee] + ([35600] if fee == 0 else []), "fix": "通常35,600円を主にし、「今なら0円（キャンペーン中・2026-12-25確認・期限の記載なし）」を添える" if fee == 0 else ""}
    if trial is not None:
        o["trial"] = {"text": f"店舗ページ 体験トレーニング {trial:,}円" + ("（/price/ では通常7,100円→今なら0円・期限の記載なし）" if trial == 0 else "（税込）"), "prices": [trial] + ([7100] if trial == 0 else []), "fix": "通常7,100円を主にし、「今なら0円（キャンペーン中・2026-12-25確認・期限の記載なし）」を添える" if trial == 0 else ""}
    if o.get("access"): o["access"] = re.sub(r"／体験料通常.*$", "", o["access"])
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/drtraining.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", (o.get("access") or "")[:50], "|", o.get("hours"), "| plans", len(o.get("plans") or []), [q["price"] for q in o.get("plans") or []][:9], (o.get("fee") or {}).get("prices"), [q["label"] for q in o.get("plans") or []][:3])
