#!/usr/bin/env python3
"""HABIT（/gyms/habit/*）の公式の値を書き写す（区分①やり直し）。
公式：habit-training.com。店舗ページ /studio/<店>/ の「店舗情報・営業時間」（住所・TEL・営業時間・定休日・最寄駅）、
「料金プラン」（集中ダイエットコース10/16/32回・定額コース 個人/ペアトレ 月4/6/8回・回数券4回。1回50分）、
「お支払い方法について」（完全キャッシュレス。カード名・電子マネー・QRコード決済）、レンタル（全て無料）。
入会金：料金ページ /price のよくある質問「通常30,000円（税込）ですが、現在キャンペーンにより、体験当日にご入会の方に限り0円です。」
体験：店舗ページのよくある質問「体験料0円は体験当日にご入会の方に限ります。当日ご入会されない場合は3,000円（税込）です」
店舗一覧 /studio/ の住所・最寄駅とも比べる。
使い方：python3 scripts/verify/off1_habit.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://habit-training.com"; LIST = B + "/studio/"; PRICE = B + "/price"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/habit_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return [l for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]
def num(x): return int(re.sub(r"\D", "", x))
def nk(x): return re.sub(r"\s", "", unicodedata.normalize("NFKC", x))

# 店舗一覧：住所 → 最寄駅（住所の直前の行まで）
LL = lines(LIST); SL = []
for i, l in enumerate(LL):
    if l == "住所" and i + 1 < len(LL) and LL[i + 1].startswith("〒"):
        acc = []; k = i - 1
        while k >= 0 and ("駅" in LL[k] and "徒歩" in LL[k]): acc.insert(0, LL[k]); k -= 1
        SL.append((re.sub(r"^〒[\d\-]+\s*", "", LL[i + 1]), "／".join(acc)))

PS = " | ".join(lines(PRICE))
FEE_Q = "通常30,000円（税込）ですが、現在キャンペーンにより、体験当日にご入会の方に限り0円です。"
assert FEE_Q in PS

def store(p, u):
    L = lines(u); s = " | ".join(L)
    o = {"src": u, "price_src": u, "trial_src": u}
    nm = [x for x in L if re.match(r"^HABIT PERSONAL GYM \S+店$", x)]
    o["name"] = nm[0].replace("HABIT PERSONAL GYM ", "") if nm else ""
    i = L.index("住所")
    o["address"] = re.sub(r"^〒[\d\-]+\s*", "", L[i + 1])
    h = L.index("営業時間", i); c = L.index("定休日", h); a = L.index("最寄駅", c); w = L.index("WEB予約", a)
    o["hours"] = "／".join(re.sub(r"\s+", " ", x) for x in L[h + 1:c])
    o["closed"] = L[c + 1]
    o["access"] = "／".join(L[a + 1:w])
    lk = next((v for v in SL if addr_core(v[0]) == addr_core(o["address"])), None)
    if not lk: o["address_memo"] = "店舗一覧（/studio/）に同じ番地の店が見つからない"
    else:
        if nk(lk[0]) != nk(o["address"]): o["address_memo"] = f"番地は同じ。店舗一覧の表記は「{lk[0]}」"
        if lk[1] and nk(lk[1]) != nk(o["access"]): o["access_memo"] = f"店舗一覧（/studio/）の最寄駅は「{lk[1]}」"
    # 料金プラン
    p0 = L.index("PLAN"); p1 = next(n for n in range(p0, len(L)) if L[n].startswith("オリジナルプロテイン"))
    P = L[p0:p1]; PL = []
    for n in range(len(P)):
        m = re.match(r"^集中ダイエットコース \((\d+)回\)$", P[n])
        if m and n + 4 < len(P) and P[n + 3] == "￥":
            pr = P[n + 4]; per = next((x for x in P[n + 5:n + 8] if x.startswith("一回当たり")), "")
            PL.append({"label": f"集中ダイエットコース（{m.group(1)}回） ￥{pr}（税込・{per}・トレーニング1回50分×{m.group(1)}回・食事サポート付き）", "count": int(m.group(1)), "minutes": 50, "price": num(pr)})
    k0 = P.index("定額コース"); assert P[k0 + 1:k0 + 3] == ["個人", "ペアトレ"]
    cells = P[k0 + 3:k0 + 15]
    for n in range(0, 12, 4):
        lab, pi, lab2, pp = cells[n:n + 4]; cnt = int(re.search(r"月(\d)", lab).group(1))
        PL.append({"label": f"定額コース 個人 {lab} {pi}", "count": cnt, "minutes": 50, "price": num(pi.replace("（税込）", ""))})
        PL.append({"label": f"定額コース ペアトレ {lab2} {pp}（ふたりで受けるペアの定額コース）", "count": cnt, "minutes": 50, "price": num(pp.replace("（税込）", ""))})
    r = P.index("【回数券4回】")
    PL.append({"label": f"回数券4回 {P[r + 1]}　{P[r + 2]}", "count": 4, "minutes": 50, "price": num(P[r + 1].replace("（税込）", ""))})
    o["plans"] = PL
    o["plans_memo"] = "1回50分は料金プランの「トレーニング1回50分×〇回」と店舗ページ本文「1回のトレーニングは50分です。」"
    o["fee"] = {"text": "入会金 通常30,000円（税込）。現在キャンペーンにより、体験当日にご入会の方に限り0円（料金ページのよくある質問）", "prices": [30000, 0]}
    if "入会金30,000円（税込）" in s: o["fee"]["memo"] = "店舗ページにも「当日入会しない場合は、入会金30,000円（税込）と体験料3,000円（税込）がかかります。」"
    tq = re.search(r"体験料0円は体験当日にご入会の方に限ります。当日ご入会されない場合は3,000円（税込）です", s)
    tn = "体験料は3,000円（税込）ですが、体験の日に入会される方はかかりません。" in s
    o["trial"] = {"text": "体験レッスン（カウンセリング・体組成測定・トレーニング体験、約60分）体験料3,000円（税込）。体験当日にご入会の方は0円", "prices": [3000, 0], "src": u} if (tq or tn) else None
    # 支払い方法
    if "PAYMENT" in L:
        q0 = L.index("PAYMENT"); Q = []
        for x in L[q0 + 2:]:
            if x == "FOR YOU" or (Q and Q[-1].startswith("※") and not x.startswith("※")): break
            if x != "クレジットカード会社": Q.append(x)
        o["payment"] = {"text": "／".join(Q), "kinds": ["クレジットカード", "電子マネー", "QRコード決済", "PayPay", "分割・ローン"], "src": u}
    else: o["payment"] = None
    if re.search(r"レンタル \| 全て無料！ \| ・手ぶらセット \| ・ウェア上 \| ・ウェア下 \| ・靴下 \| ・シューズ \| ・バスタオル \| ・フェイスタオル", s):
        o["rental"] = {"text": "レンタル 全て無料！（手ぶらセット・ウェア上・ウェア下・靴下・シューズ・バスタオル・フェイスタオル）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": u}
    else: o["rental"] = None
    return o

out = {"brand": "habit", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(p, u)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/habit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", [q["price"] for q in o["plans"]], "|", bool(o["trial"]), "|", (o["payment"] or {}).get("text", "")[:50], "|", o.get("address_memo", ""), o.get("access_memo", ""))
