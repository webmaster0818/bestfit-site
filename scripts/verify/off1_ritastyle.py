#!/usr/bin/env python3
"""RITA-STYLE（/gyms/ritastyle/*）の公式の値を書き写す（区分①やり直し）。
公式：rita-style.co.jp。店舗ページ /gym/<県>/<店>/ の店舗情報（住所・営業時間・定休日・アクセス）と体験トレーニング、
料金ページ /price/（短期集中コース 週1・週2・週3、卒業者限定の月額コース。入会金はコースで違う）、
よくある質問 /faq/「支払い方法は何がありますか？」、特定商取引法表記 /commercial-law/（カード名）。店舗一覧 /gym/ とも比べる。
・店舗ページの体験トレーニングは「3,980円 → 0円（当日ご入会の方に限り）」だが、同じページの特典欄は「4,378円の体験トレーニングが今だけ0円」。
  金額が2通りある（3,980円×1.1＝4,378円で税抜・税込の違いの可能性はあるが、ページに税の表記なし）→ 両方を memo に書き hold
・店舗ページの他社比較表の RITA-STYLE 欄は「入会金39,800円・料金（8回）98,000円(1回60分)」で、料金ページ（入会金43,780円・2ヶ月コース全8回107,800円（税込））と違う → 同じく memo・hold
使い方：python3 scripts/verify/off1_ritastyle.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://rita-style.co.jp"; LIST = B + "/gym/"; PR = B + "/price/"; FAQ = B + "/faq/"; TK = B + "/commercial-law/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/ritastyle_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return [l for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]
def num(x): return int(re.sub(r"\D", "", x))
def nk(x): return re.sub(r"\s", "", unicodedata.normalize("NFKC", x))

# 料金ページ：短期集中コース（週1・週2・週3）
P = lines(PR); PS = " | ".join(P)
PLANS = []
for wk, lab in (("1", "おためし"), ("2", "しっかり"), ("3", "ぜったい")):
    pass
for m in re.finditer(r"\| (\dヶ月)コース \| 全(\d+)回 \| .*? \| 合計 \| :?([\d,]+) \| 円（税込） \| 内訳 \| ・入会金 ([\d,]+)円 \| ・コース料金 ([\d,]+)円", PS):
    per, cnt, tot, fee, course = m.groups()
    PLANS.append({"label": f"短期集中コース {per}コース 全{cnt}回 コース料金{course}円＋入会金{fee}円＝合計{tot}円（税込）", "count": int(cnt), "minutes": 60, "price": num(course),
                  "memo": f"料金ページの合計{tot}円（税込）は入会金{fee}円を含む総額"})
assert len(PLANS) == 9, len(PLANS)
for cnt in (2, 4, 6):
    m = re.search(rf"\| 月{cnt}回 \| 月額 \| ([\d,]+) \| 円 \| \(税込\)", PS)
    PLANS.append({"label": f"卒業者限定 メンテナンスコース 月{cnt}回 月額{m.group(1)}円（税込）", "count": cnt, "minutes": 60, "price": num(m.group(1))})
m = re.search(r"毎日30分通い放題 \| .*? \| 月額 \| ([\d,]+)円 \| 円 \| \(税込\)", PS)
PLANS.append({"label": f"卒業者限定 通い放題コース（平日10:00～17:00の間なら毎日30分） 月額{m.group(1)}円（税込）", "count": None, "minutes": 30, "price": num(m.group(1))})
assert "『60分だけは自分だけの時間』" in PS
FEE = {"text": "入会金はコースで異なる（料金ページの内訳）：週1の1・2・3ヶ月コースと週2の2ヶ月コースは43,780円、週2の3ヶ月コースは21,890円、週2の6ヶ月コースと週3の各コースは0円。卒業者限定の月額コースは新たな入会金なし",
       "prices": [43780, 21890, 0]}
FQ = lines(FAQ); fi = FQ.index("支払い方法は何がありますか？")
TKL = lines(TK); cards = next(x for x in TKL if x.startswith("クレジットカード（"))
PAY = {"text": "集中コースのお支払：銀行振込・クレジットカード・ショッピングローン・PayPay／卒業後コースのお支払：銀行振込・クレジットカード・PayPay（よくある質問）。カード：" + cards.replace("クレジットカード", "") + "（特定商取引法表記）",
       "kinds": ["銀行振込", "クレジットカード", "分割・ローン", "PayPay"], "src": FAQ}
assert "集中コースのお支払：銀行振込・クレジットカード・ショッピングローン・PayPay" in FQ[fi:fi + 6]

LL = lines(LIST); SL = {}
for i, l in enumerate(LL):
    if l.startswith("〒") and i > 0 and LL[i - 1].startswith("RITA-STYLE"):
        SL[LL[i - 1]] = (re.sub(r"^〒[\d\-]+\s*", "", l), LL[i + 1])

def store(p, u):
    L = lines(u); s = " | ".join(L)
    o = {"src": u, "price_src": PR, "trial_src": u}
    t = re.search(r"\| SHOP INFO \| RITA-STYLE (\S+店) ?\| ?店舗情報", s) or re.search(r"\| SHOP INFO \| RITA-STYLE (\S+店) 店舗情報", s)
    tt = re.search(r"【RITA-STYLE ?(\S+店)】", L[0])
    o["name"] = t.group(1) if t else (tt.group(1) if tt else "")
    i = L.index("住所")
    o["address"] = re.sub(r"^〒[\d\-]+\s*", "", L[i + 1])
    o["hours"] = L[L.index("営業時間", i) + 1]
    o["closed"] = L[L.index("定休日", i) + 1]
    a = L.index("アクセス", i); acc = [L[a + 1]]
    for x in L[a + 2:]:
        if x.startswith("（"): acc.append(x)
        else: break
    o["access"] = " ".join(acc)
    lk = next((v for k, v in SL.items() if o["name"] and o["name"] in k), None)
    if lk and addr_core(lk[0]) != addr_core(o["address"]):
        o["address_memo"] = f"公式の中で住所が食い違う：店舗ページは「{o['address']}」、店舗一覧は「{lk[0]}」"; o["hold"] = "公式の中で住所が食い違う"
    elif not lk: o["address_memo"] = "店舗一覧（/gym/）に同じ店名が見つからない"
    o["plans"] = PLANS
    o["plans_memo"] = "1回60分は料金ページ「『60分だけは自分だけの時間』」と店舗ページの比較表「(1回60分)」から"
    o["fee"] = FEE
    holds = []
    cmp_ = re.search(r"\| RITA-STYLE \| .*? \| 入会金 \| ([\d,]+円) \| .*?料金（8回） \| ([\d,]+円\(1回\d+分\))", s)
    if cmp_:
        o["fee"] = dict(FEE, memo=f"公式の中で金額が食い違う：料金ページは入会金43,780円・2ヶ月コース全8回107,800円（税込）、店舗ページの他社比較表の RITA-STYLE 欄は入会金{cmp_.group(1)}・料金（8回）{cmp_.group(2)}（税の表記なし）。どちらかに決めていない")
        holds.append(f"公式の中で入会金・8回料金が食い違う（料金ページ43,780円・107,800円／店舗ページ比較表{cmp_.group(1)}・{cmp_.group(2)}）")
    tr = re.search(r"体験トレーニング \| （(\d+)分） \| ([\d,]+円) \| → \| 0 \| 円 \| ※当日ご入会の方にかぎり0円です。", s)
    alt = re.search(r"①([\d,]+円)の体験トレーニングが", s)
    if tr:
        tx = f"体験トレーニング（{tr.group(1)}分）{tr.group(2)}→当日ご入会の方に限り0円（それ以外の方は{tr.group(2)}）。無料カウンセリング（60分）無料"
        pr = [num(tr.group(2)), 0]
        o["trial"] = {"text": tx, "prices": pr, "src": u}
        if alt and alt.group(1) != tr.group(2):
            o["trial"]["prices"] = [num(tr.group(2)), num(alt.group(1)), 0]
            o["trial"]["memo"] = f"公式の中で体験料金が食い違う：同じ店舗ページに「体験トレーニング（{tr.group(1)}分）{tr.group(2)}→0円」と「{alt.group(1)}の体験トレーニングが今だけ0円」の2通り（税の表記なし）。どちらかに決めていない"
            holds.append(f"公式の中で体験料金が食い違う（{tr.group(2)}と{alt.group(1)}）")
    else: o["trial"] = None
    # 料金だけの食い違い → その欄を「店舗にご確認ください」にして公開候補（tomomi-2 1585972849712046132）。住所の食い違いは hold のまま
    _af = {}
    for h in holds:
        if "入会金・8回料金" in h: _af["入会金"] = o["fee"].get("memo", h); o["plans_ask_count"] = 8; o["plans_ask_label"] = "全8回の料金"; o["plans_ask_memo"] = h
        elif "体験料金" in h: _af["体験"] = (o.get("trial") or {}).get("memo", h)
    if _af: o["ask_fields"] = _af
    holds = [h for h in holds if "入会金・8回料金" not in h and "体験料金" not in h]
    if holds: o["hold"] = "／".join(holds)
    cp = re.search(r"\| 特別3大特典！ \| (.+?) \| 適応条件 \| (\d{4}年\d+月\d+日\(.\)までにご予約の方)", s)
    if cp: o["campaign"] = {"text": "特別3大特典（" + cp.group(1).replace(" | ", "") + "）適応条件：" + cp.group(2), "src": u, "until": cp.group(2).replace("までにご予約の方", "")}
    o["payment"] = PAY
    o["rental"] = {"text": "ウェア・シューズなど無料レンタル（料金ページ・全コース）", "items": {"ウェア": "無料", "シューズ": "無料"}, "src": PR} if "ウェア・シューズなど無料レンタル" in PS else None
    return o

out = {"brand": "ritastyle", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(p, u)
# tomomi-2 1585976820086603887：入会金と全8回は「店舗にご確認ください」なので、料金表の案は入会金と合計を外してコース料金だけ
for _o in out["stores"].values():
    for _q in _o.get("plans") or []:
        _q["label"] = re.sub(r"\s*コース料金([\d,]+円)＋入会金[\d,]+円＝合計[\d,]+円（税込）", r" \1（税込）", _q["label"])
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/ritastyle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], o["closed"], "|", [q["price"] for q in o["plans"]], "|", o.get("trial"), "|", o.get("campaign"), "|", o.get("hold", ""), o.get("address_memo", ""))
