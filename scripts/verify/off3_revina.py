#!/usr/bin/env python3
"""ReViNa（/gyms/revina/*）の公式の値を書き写す（区分③やり直し）。
公式：revina-personalgym.com/<店>/ の店舗ページ。料金・入会金・オプション・支払い方法・店舗情報（住所・最寄駅・営業時間）が店舗ごとに載っている
画面の文字（HTMLコメント・非表示要素を除く）から店舗ごとに抜き出す。確認日 2026-12-25
使い方：python3 scripts/verify/off3_revina.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/revina.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def yen(s): return int(s.replace(",", ""))
out = {"brand": "revina", "note": cfg.get("note", ""), "list_url": cfg.get("list_url", ""), "common": {}, "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    f = os.path.join(SRC, "pages", fn(u) + ".html") if u else ""
    if not u or not os.path.exists(f):
        out["stores"][p] = {"status": "nostore", "src": cfg.get("list_url", ""), "memo": cfg.get("store_memo", {}).get(p) or "公式の店舗一覧に該当する店舗ページが無い"}; continue
    L = text(open(f, encoding="utf-8", errors="ignore").read()).split("\n"); s = " | ".join(L)
    o = {"src": u}
    m = re.search(r"パーソナルジムReViNa\s*(\S+店) \| 住所 \| (?:〒[\d\-]+ \| )?(.+?) \| 電話番号", s)
    if not m: o["status"] = "nostore"; o["memo"] = "店舗ページに店舗情報欄が見つからない"; out["stores"][p] = o; continue
    o["name"] = m.group(1); o["address"] = m.group(2).strip().replace(" | ", " ")
    m = re.search(r"最寄駅 \| (.+?) \| (?:駐車場|営業時間)", s); o["access"] = m.group(1).replace(" | ", "／") if m else ""
    m = re.search(r"営業時間 \| (.+?) \| (?:定休日 \| (.+?) \| )?(?:設備|お支払い方法)", s); o["hours"] = m.group(1) if m else ""
    o["closed"] = m.group(2) if m and m.group(2) else None
    # 料金（店舗ページの料金欄）
    plans = []
    mb = re.search(r"マンスリー・プランは(.+?)ダイエット・プランは", s); ms = mb.group(1) if mb else ""
    for kind, mins, blk in re.findall(r"(ライト|スタンダード)（(\d+)分） \| (.+?)(?= \| (?:Standard|圧倒的|人気|ダイエット)|$)", ms):
        for c, tx in re.findall(r"月(\d+)回 \| ¥ \| [\d,]+ \| （税込¥([\d,]+)）", blk):
            plans.append({"label": f"マンスリー・プラン {kind}（{mins}分）月{c}回 {yen(tx):,}円（税込）", "count": int(c), "minutes": int(mins), "price": yen(tx)})
    md = re.search(r"ダイエット・プランは(.+?)便利なオプション", s); ds = md.group(1) if md else ""
    for nm, w, mins, months, c, tx in re.findall(r"(部分痩せコース|フルチェンジコース|プレミアムコース) \| 週(\d)回 / (\d+)分 \| (\d)ヶ月(\d+)回〜 \| ¥ \| [\d,]+ \| （税込¥([\d,]+)）/月", ds):
        plans.append({"label": f"ダイエット・プラン {nm}（週{w}回・{mins}分・{months}ヶ月{c}回〜）月額 {yen(tx):,}円（税込）", "count": int(w) * 4, "minutes": int(mins), "price": yen(tx), "memo": f"公式は月額表示（{months}ヶ月{c}回〜）"})
    o["plans"] = plans; o["price_src"] = u + "#price"
    fees = re.findall(r"入会金 \| ¥ \| [\d,]+ \| （税込¥([\d,]+)）", s)
    if len(fees) >= 2: o["fee"] = {"text": f"マンスリー・プラン {yen(fees[0]):,}円／ダイエット・プラン {yen(fees[1]):,}円（税込）", "prices": [yen(fees[0]), yen(fees[1])]}
    elif fees: o["fee"] = {"text": f"{yen(fees[0]):,}円（税込）", "prices": [yen(fees[0])]}
    o["trial"] = {"text": "体験型カウンセリング（カウンセリング・骨格姿勢チェック・体験トレーニング）全て無料", "price": 0} if re.search(r"全て無料 \| で行っております|すべて無料で受けられます", s) else None
    m = re.search(r"ウェア・タオルレンタル \| ¥[\d,]+ \| （税込¥([\d,]+)）/回", s)
    o["rental"] = {"text": f"ウェア・タオルレンタル {yen(m.group(1)):,}円（税込）/回（シューズの記載なし）", "items": {"ウェア": "有料", "タオル": "有料"}} if m else None
    mp = re.search(r"PAYMENT \| お支払い方法 \| (.+?) \| どのプランが合うか", s)
    if mp:
        t = mp.group(1); kinds = []
        if "銀行振込" in t: kinds.append("銀行振込")
        if "クレジットカード" in t: kinds.append("クレジットカード")
        if "PayPay" in t: kinds.append("PayPay")
        if "Alipay" in t: kinds.append("Alipay")
        if "分割" in t: kinds.append("分割・ローン")
        o["payment"] = {"text": "・".join(kinds).replace("分割・ローン", "分割払い（月々4,000円〜・最大36回）"), "kinds": kinds}
    else: o["payment"] = None
    out["stores"][p] = o
# 目で確かめた補足
out["stores"]["/gyms/revina/hashimoto"]["address_same"] = "公式の「3丁目19-213-B」は「19-21」と部屋番号「3-B」が続けて書かれたもの。当サイトの3-19-21（3-B）と同じ所在地"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/revina.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), o.get("closed"), "| plans", len(o.get("plans") or []), "| fee", (o.get("fee") or {}).get("prices"), "| rent", bool(o.get("rental")), "| pay", (o.get("payment") or {}).get("kinds"))
