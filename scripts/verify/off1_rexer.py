#!/usr/bin/env python3
"""ReXeR（/gyms/rexer/*）の公式の値を書き写す（区分①やり直し）。
公式：personal.rexer-group.com（※ rexer.jp は別事業）。店舗ページ /store/<店> の
「住所・電話番号・営業時間・アクセス」、店舗ごとの「コース・料金」（月額コース・回数券コース・食事管理コース。金額は店ごとに違う）、
冒頭の「Winterキャンペーン」（入会金・体験料）、店舗ページのよくある質問「費用のお支払方法を教えてください」（店ごとに文言が違う）。
店舗一覧 /store/ の住所・アクセスとも比べる。
・本町店（/store/honmachi は 404）は店舗一覧（6店）に無い → closed
・営業時間の行は「10：00～22：00(最終受付21：00)年中無休」の形。hours は時刻の部分、closed は「年中無休」と次の行の「※年末年始休暇を除く」
使い方：python3 scripts/verify/off1_rexer.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://personal.rexer-group.com"; LIST = B + "/store/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/rexer_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u):
    p = os.path.join(SRC, "pages", fn(u) + ".html")
    return [l for l in text(open(p, encoding="utf-8").read()).split("\n") if l.strip()] if os.path.exists(p) else []
def num(x): return int(re.sub(r"\D", "", x))

# 店舗一覧：店名 → (住所, アクセス)
LL = lines(LIST); SL = {}
for i, l in enumerate(LL):
    if l == "住所" and i > 0:
        nm = LL[i - 1]; j = LL.index("アクセス", i)
        k = j + 1; acc = []
        while LL[k] not in ("LINEで予約する",): acc.append(LL[k]); k += 1
        SL[nm] = (" ".join(LL[i + 1:j]), "／".join(acc))
LISTED = list(SL)

def store(p, u):
    L = lines(u); s = " | ".join(L)
    if not L or "住所" not in L:
        return {"status": "closed", "src": u, "evidence": "公式の店舗一覧（/store/）：" + "・".join(LISTED),
                "memo": f"店舗ページ {u} は 404。公式の店舗一覧（6店）に本町店は無い"}
    o = {"src": u, "price_src": u, "trial_src": u}
    t = re.search(r"\| 店舗一覧 \| > \| レクサーパーソナルジム\s?(\S+店) \|", s)
    o["name"] = t.group(1) if t else ""
    i = L.index("住所"); j = L.index("電話番号", i)
    o["address"] = " ".join(x for x in L[i + 1:j] if not x.startswith("〒"))
    h = L[L.index("営業時間", i) + 1]
    m = re.match(r"(.+?\))\s*(年中無休.*)$", h)
    o["hours"] = m.group(1) if m else h
    nx = L[L.index("営業時間", i) + 2]
    o["closed"] = (m.group(2) if m else "") or None
    if nx.startswith("※"): o["hours_memo"] = "営業時間の次の行に「" + nx + "」"
    a = L.index("アクセス", i); acc = []
    for x in L[a + 1:]:
        if "道順" in x or "近隣の店舗" in x or x.startswith("レクサーパーソナル") or x == "NEWS": break
        acc.append(x)
    o["access"] = "／".join(acc)
    if "年中無休" not in h: o["hours_memo"] = (o.get("hours_memo", "") + "　営業時間の行：" + h).strip()
    # 店舗一覧と比べる
    lk = next((v for k, v in SL.items() if o["name"] and (o["name"] in k or k in o["name"])), None)
    if lk:
        if addr_core(lk[0]) != addr_core(o["address"]):
            o["address_memo"] = f"公式の中で住所が食い違う：店舗ページは「{o['address']}」、店舗一覧（/store/）は「{lk[0]}」。どちらが正しいかは決めていない"
            o["hold"] = "公式の中で住所が食い違う（店舗ページと店舗一覧）"
        elif re.sub(r"\s", "", unicodedata.normalize("NFKC", lk[0])) != re.sub(r"\s", "", unicodedata.normalize("NFKC", o["address"])):
            o["address_memo"] = f"番地は同じ。店舗一覧（/store/）の表記は「{lk[0]}」"
    hero = re.search(r"キャンペーン開催中 \| ([^|]*徒歩\d+分[^|]*) \|", s)
    if hero: o["access_memo"] = "ページ冒頭の表示は「" + hero.group(1) + "」"
    # 料金（店舗ページの「コース・料金」）
    c0 = next(n for n, x in enumerate(L) if x.endswith("のコース・料金"))
    c1 = L.index("オプション", c0); P = L[c0:c1]; ps = " | ".join(P)
    PL = []
    mm = re.search(r"月額料金（税抜） \| ([\d,]+) \| 円 \| （税込 ([\d,]+)円） \| \+ \| 都度料金（税抜） \| ※1回あたり \| ([\d,]+) \| 円 \| （税込 ([\d,]+)円）", ps)
    if mm:
        PL.append({"label": f"月額コース 月額料金 {mm.group(2)}円（税込）＋都度料金 1回あたり{mm.group(4)}円（税込）・トレーニング約55分", "count": None, "minutes": 55, "price": num(mm.group(2)),
                   "memo": f"月額料金（税抜{mm.group(1)}円・税込{mm.group(2)}円）とは別に1回ごとの都度料金（税抜{mm.group(3)}円・税込{mm.group(4)}円）。「※都度料金は店舗により異なります。」"})
    for n, ex, inc, per in re.findall(r"\| (\d+) \| 回券 \| ([\d,]+) \| 円 \| （税込 ([\d,]+)円） \| ([\d,]+) \| 円", ps):
        PL.append({"label": f"回数券コース {n}回券 {inc}円（税込・税抜{ex}円・1回あたり{per}円）・トレーニング約55分", "count": int(n), "minutes": 55, "price": num(inc)})
    for n, per_, ex, inc in re.findall(r"\| (\d+) \| 回（([^）]+)） \| ([\d,]+) \| 円 \| （税込 ([\d,]+)円）", ps):
        PL.append({"label": f"食事管理コース {n}回（{per_}） {inc}円（税込・税抜{ex}円）・トレーニング約55分", "count": int(n), "minutes": 55, "price": num(inc)})
    o["plans"] = PL
    if "（約55分）" not in ps: o["plans_memo"] = "トレーニング時間の記載なし"
    # キャンペーン（入会金・体験料）
    cm = re.search(r"Winterキャンペーン \| 開催中 \| .*? \| (先着\d+名様限定) \| 特典 \| 1 \| 入会金 \| ([\d,]+) \| 円（税込） \| (.+?) \| 特典 \| 2 \| 体験料 \| ([\d,]+) \| 円（税込） \| (.+?) \| レクサー", s)
    if cm:
        lim, fee, fee_c, tr, tr_c = cm.groups(); fee_c = fee_c.replace(" | ", ""); tr_c = tr_c.replace(" | ", "")
        fc = re.search(r"([\d,]+)円$", fee_c)
        fprices = [num(fee)] + ([num(fc.group(1))] if fc else [0] if "無料" in fee_c else [])
        o["fee"] = {"text": f"入会金 {fee}円（税込）。Winterキャンペーン（{lim}）：{fee_c}", "prices": fprices}
        tc = re.search(r"([\d,]+)円$", tr_c)
        o["trial"] = {"text": f"体験料 {tr}円（税込）。Winterキャンペーン（{lim}）：{tr_c}", "prices": [num(tr)] + ([num(tc.group(1))] if tc else []), "src": u,
                      "memo": "同じページに「無料体験のご予約は、LINE・予約フォーム・お電話にて承っております。」とも書かれている" if "無料体験のご予約は、" in L else ""}
        o["campaign"] = {"text": f"Winterキャンペーン（{lim}）：入会金 {fee}円→{fee_c}、体験料 {tr}円→{tr_c}", "src": u, "until": None}
    else: o["fee"] = None; o["trial"] = None
    # 支払い方法（店舗ページのよくある質問）
    q = L.index("費用のお支払方法を教えてください") if "費用のお支払方法を教えてください" in L else None
    if q is not None:
        t2 = L[q + 1]; kinds = []
        for k, lab in (("現金", "現金"), ("振込", "銀行振込"), ("クレジットカード", "クレジットカード"), ("電子マネー", "電子マネー"), ("QRコード決済", "QRコード決済")):
            if k in t2: kinds.append(lab)
        o["payment"] = {"text": t2 + "（店舗ページのよくある質問）", "kinds": kinds, "src": u}
    else: o["payment"] = None
    if "ウェア、タオル" in ps and "ウェア・タオルの無料レンタル" in s:
        o["rental"] = {"text": "ウェア、タオル 貸し出し（コース・料金のサービス内容）／「ウェア・タオルの無料レンタルなど、追加費用を抑えたサービスも充実しています。」", "items": {"ウェア": "無料", "タオル": "無料"}, "src": u}
    else: o["rental"] = None
    return o

out = {"brand": "rexer", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(p, u)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/rexer.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o.get("status", "ok"), "|", o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), "|", [q["price"] for q in o.get("plans") or []], "|", (o.get("fee") or {}).get("prices"), (o.get("trial") or {}).get("prices"), "|", (o.get("payment") or {}).get("kinds"), "|", o.get("address_memo", ""))
