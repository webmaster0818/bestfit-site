#!/usr/bin/env python3
"""OUTLINE（/gyms/outline/*）の公式の値を書き写す（区分①やり直し）。
公式：www.outline-gym.com。店舗ページ /gym/<店> の末尾「店舗情報」（店舗名・住所・アクセス・営業時間・定休日）と
「来店前によくあるご質問」の所在地、店舗一覧 /gym（住所・アクセス）、料金 /service（本文の表。店舗ページの料金表画像 price.PNG も同じ金額）、
特定商取引法表記 /tokushoho（支払い方法）。
・店舗一覧 /gym とフッターの店舗は 横浜・新宿・池袋・恵比寿・北千住・蒲田・練馬・千葉・船橋・宇都宮 の10店。
  藤沢（/gym/fujisawa は 410）・錦糸町・なんば・戸塚（404）は一覧に無い → closed
・池袋店はフランチャイズ。店舗ページは「池袋店の料金・入会金・コース内容は店舗へお問い合わせください」→ 料金は記載なし
・店舗ページ冒頭の「1ヶ月4回17,000円〜」は料金ページ /service の表に無い金額 → plans_memo に書く（プランには入れない）
使い方：python3 scripts/verify/off1_outline.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://www.outline-gym.com"; LIST = B + "/gym"; SV = B + "/service"; TK = B + "/tokushoho"; FAQ = B + "/faq"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/outline_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def raw(u): return open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()
def lines(u): return [l for l in text(raw(u)).split("\n") if l.strip()]
def nk(x): return re.sub(r"\s", "", unicodedata.normalize("NFKC", x)).replace("−", "-").replace("ー", "-")

# 店舗一覧：見出し「OUT LINE　〇〇店【女性専用】」→ 住所（〒の次の行から「詳細を見る」の前まで）
LL = lines(LIST); SL = {}
for i, l in enumerate(LL):
    m = re.match(r"OUT LINE\s+(\S+?)【女性専用】", l)
    if m:
        blk = []
        for x in LL[i + 1:]:
            if x == "詳細を見る": break
            blk.append(x)
        SL[m.group(1)] = blk
LISTED = list(SL)

PLANS = [
    {"label": "フルサポートコース 16回 184,800円（税込・1回11,550円）", "count": 16, "minutes": None, "price": 184800},
    {"label": "フルサポートコース 24回 264,000円（税込・1回11,000円）", "count": 24, "minutes": None, "price": 264000},
    {"label": "フルサポートコース 32回 334,400円（税込・1回10,450円）", "count": 32, "minutes": None, "price": 334400},
    {"label": "通常コース 16回 220,000円（税込・1回13,750円）", "count": 16, "minutes": None, "price": 220000},
    {"label": "通常コース 24回 316,800円（税込・1回13,200円）", "count": 24, "minutes": None, "price": 316800},
    {"label": "通常コース 32回 404,800円（税込・1回12,650円）", "count": 32, "minutes": None, "price": 404800},
    {"label": "ミニマムコース 30分・1回5,500円（税込・遺伝子検査・よもぎ蒸しは含まれません）", "count": 1, "minutes": 30, "price": 5500},
]
SVS = " | ".join(lines(SV))
for q in PLANS:  # 料金ページの本文にその金額があることを確かめる
    assert f"{q['price']:,}円" in SVS, q
TKS = " | ".join(lines(TK))
assert "クレジットカードまたは銀行振込でお支払いいただけます。" in TKS
PAY = {"text": "クレジットカードまたは銀行振込でお支払いいただけます。コース代金はサービスのご利用前にお支払いください。（特定商取引法表記）／分割払いは可能です（よくある質問「分割払いは可能ですのでご安心下さい。」）",
       "kinds": ["クレジットカード", "銀行振込", "分割・ローン"], "src": TK}
FEE = {"text": "入会金 0円（料金ページ「入会金 0円」・特定商取引法表記「入会金は0円です。」）", "prices": [0]}
RENTAL = {"text": "ウェア・タオルのレンタル：各回のトレーニングで無料利用できます（料金ページ「コースに含まれるサービス」）。設備やサービスの提供状況は店舗ごとに異なります",
          "items": {"ウェア": "無料", "タオル": "無料"}, "src": SV}

def after(L, lbl, start=0):
    idx = [i for i in range(start, len(L)) if L[i] == lbl and i + 1 < len(L)]
    return idx[-1] + 1 if idx else None

def store(p, u):
    slug = p.split("/")[-1]
    L = lines(u); s = " | ".join(L)
    if "店舗情報" not in L or after(L, "住所") is None or "Google マップで開く" not in L:
        return {"status": "closed", "src": u, "evidence": "公式の店舗一覧（/gym）：" + "・".join(LISTED),
                "memo": f"店舗ページ {u} は存在しない（HTTP 404/410）。公式の店舗一覧（/gym）とフッターの店舗一覧に無い"}
    o = {"src": u, "price_src": SV, "trial_src": u}
    gi = L.index("Google マップで開く")
    i = after(L, "住所", gi); o["address"] = re.sub(r"^〒[\d\-]+\s*", "", L[i])
    j = after(L, "アクセス", gi); k = after(L, "営業時間", gi)
    o["access"] = "／".join(L[j:k - 1])
    o["hours"] = L[k]
    c = after(L, "定休日", gi); o["closed"] = L[c] if c else None
    t = re.search(r"女性専用パーソナルジム OUTLINE\s?(\S+店)｜", s)
    title_name = t.group(1) if t else ""
    nm_i = after(L, "店舗名", gi)
    info_name = L[nm_i] if nm_i else ""
    o["name"] = title_name
    memo = []
    if info_name and title_name not in info_name: memo.append(f"店舗情報の店舗名は「{info_name}」")
    ln = [k2 for k2 in SL if k2 == title_name]
    if not ln:
        near = [k2 for k2 in SL if k2[:2] == title_name[:2]]
        if near: memo.append(f"店舗一覧の見出しは「{near[0]}」")
    foot = re.search(r"\| 店舗一覧 \| (横浜店 \| .*?宇都宮店) \|", s)
    fl = [x for x in foot.group(1).split(" | ") if x[:2] == title_name[:2]] if foot else []
    if fl and title_name not in foot.group(1).split(" | "):
        memo.append("フッターの店舗一覧の表記は「" + fl[0] + "」")
    if memo: o["name_memo"] = "公式の中で店名の表記が複数：ページの見出しは「" + title_name + "」、" + "、".join(memo)
    # 「来店前によくあるご質問」の所在地・店舗一覧の住所と比べる
    am = []
    q = [L[x + 1] for x in range(len(L) - 1) if L[x].endswith("の所在地は？")]
    lk = SL.get(title_name) or next((v for k2, v in SL.items() if k2[:2] == title_name[:2]), None)
    def core(a): return addr_core(re.sub(r"^〒?[\d\-]+\s*", "", a))
    if q and core(q[0].split("。")[0]) != core(o["address"]): am.append(f"来店前によくあるご質問の所在地は「{q[0].split('。')[0]}」")
    if lk:
        al = [re.sub(r"^\d{3}-\d{4}\s*", "", x) for x in lk]
        st = next(n for n, x in enumerate(al) if re.match(r"(東京都|北海道|(?:京都|大阪)府|.{2,3}県)", x))
        la = " ".join(x for x in al[st:] if "徒歩" not in x)
        if core(la) != core(o["address"]): am.append(f"店舗一覧（/gym）は「{la}」")
        lacc = [x for x in lk if "徒歩" in x]
        def mins(a): return sorted((re.sub(r"^.*/\s*|駅.*$", "", x), int(m)) for x in re.split(r"[／、]", nk(a)) for m in re.findall(r"徒歩(\d+)分", x))
        if lacc and mins("／".join(lacc)) != mins(o["access"]):
            o["access_memo"] = "店舗一覧（/gym）のアクセスは「" + "／".join(lacc) + "」"
    else: am.append("店舗一覧に同じ店が見つからない")
    if am:
        o["address_memo"] = "公式の中で住所が食い違う：店舗情報は「" + o["address"] + "」、" + "、".join(am) + "。どちらが正しいかは決めていない"
        o["hold"] = "公式の中で住所が食い違う（店舗ページと店舗一覧等）"
    if "店舗へお問い合わせください" in s and "の料金・入会金・コース内容は" in s:
        o["plans"] = []; o["plans_unlisted"] = "池袋店（フランチャイズ）の店舗ページは「池袋店の料金・入会金・コース内容は店舗へお問い合わせください」。料金ページ /service の店舗リンクにも池袋店は無い"
        o["price_src"] = u; o["fee"] = None; o["trial"] = None; o["payment"] = None; o["rental"] = None
        if "（フランチャイズ）" in SL.get(title_name, []): o["name_memo"] = (o.get("name_memo", "") + "　店舗一覧に「（フランチャイズ）」の記載").strip()
        return o
    o["plans"] = PLANS
    if "1ヶ月4回17,000円〜" in L:
        o["plans_memo"] = "店舗ページ冒頭に「1ヶ月4回17,000円〜」とあるが、料金ページ /service の表（コース・クラブメンバー月額）に同じ金額のプランは無い。プランには入れていない"
    o["fee"] = FEE
    o["trial"] = {"text": "今ならカウンセリング・体験料金3,300円分が無料（店舗ページ）", "prices": [0], "src": u} if "今ならカウンセリング・体験料金3,300円分が無料" in L else None
    o["payment"] = PAY; o["rental"] = RENTAL
    return o

out = {"brand": "outline", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(p, u)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/outline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o.get("status", "ok"), "|", o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), o.get("closed"), "|", len(o.get("plans") or []), "|", o.get("name_memo", ""), "|", o.get("address_memo", ""), o.get("access_memo", ""))
