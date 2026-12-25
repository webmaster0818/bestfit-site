#!/usr/bin/env python3
"""24/7Workout（/gyms/247workout/*）の公式の値を書き写す（区分①やり直し）。
公式：247-sports.jp/workout/。店舗ページ /workout/gym/<地方>/<県>/<店>.html（住所・対応時間・アクセス。定休日の記載なし）、
料金 /workout/course/（固定・フリー・一括プラン、入会金不要）、支払い /workout/course/payment/、よくある質問 /workout/qa/。
・全店の店舗ページの「料金・プラン」欄は同じ金額（2026-12-25 全97件で確認）。料金・入会金・支払いは common
・店舗ごとの値（店名・住所・アクセス・対応時間）は店舗ページから
使い方：python3 scripts/verify/off1_247workout.py <保存先>（pages/ に fetch_pages.sh と同じ名前で保存済み）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://247-sports.jp"
COURSE = f"{B}/workout/course/"; PAY = f"{B}/workout/course/payment/"; QA = f"{B}/workout/qa/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def raw(u): return open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()
def lines(u): return [l.strip() for l in text(raw(u)).split("\n") if l.strip()]
def yen(x): return int(x.replace(",", ""))

# 料金ページ：固定・フリーは月の回数ごとの表、一括は「1回〜」
cl = lines(COURSE)
PL = []
for nm, nxt in (("固定プラン", "フリープラン"), ("フリープラン", "一括プラン")):
    a = cl.index(nm, cl.index("基本のコース・料金", cl.index("基本のコース・料金") + 1)); b = cl.index(nxt, a)
    seg = cl[a:b]
    for i, l in enumerate(seg):
        m = re.fullmatch(r"(\d+)回", l)
        if m and i + 2 < len(seg) and re.fullmatch(r"[\d,]+円", seg[i + 1]):
            tx = re.fullmatch(r"\(税込([\d,]+)円\)", seg[i + 2]).group(1)
            PL.append({"label": f"{nm} 月{m.group(1)}回 {yen(tx):,}円（税込・税抜{seg[i + 1]}・1回50分）", "count": int(m.group(1)), "minutes": 50, "price": yen(tx)})
a = cl.index("一括プラン", cl.index("フリープラン", cl.index("基本のコース・料金", cl.index("基本のコース・料金") + 1)))
assert cl[a + 2] == "1回9,500円～" and cl[a + 3] == "(税込10,450円～)", cl[a:a + 6]
PL.append({"label": "一括プラン 1回10,450円～（税込・税抜9,500円～・1回50分。枚数は1～100枚／月から選べる）", "count": None, "minutes": 50, "price": 10450,
           "memo": "1回あたりの最低額のみ記載。回数ごとの総額は公式に記載なし"})
assert "入会金　不要" in cl and "※一部店舗で異なる" in cl
pl_ = lines(PAY); i = pl_.index("ご予算やご入金方法もご希望に合わせてお選びいただけます。")
kinds = pl_[i + 1:i + 4]; assert kinds == ["クレジットカード払い", "口座振替", "銀行振込"], kinds
assert "月払い" in pl_ and "一括払い" in pl_
assert "月払いでのお支払いになるため、分割払いはございません。" in cl
assert "ウェア/タオル/靴下/シューズは有料（月8回以上のコースで無料）ですが、個室シャワー・水素水は無料提供をしており、基本的には頂いておりません。" in cl
ql = lines(QA)
assert "ウェア/タオル/靴下/シューズは有料（一部コースで無料）ですが、個室シャワー・水素水は無料提供をしており、基本的には頂いておりません。" in ql

common = {
    "price_src": COURSE, "plans": PL,
    "fee": {"text": "入会金　不要（新規ご入会で豪華3大入会特典付き！ ※一部店舗で異なる）", "prices": [0], "src": COURSE,
            "memo": "「※一部店舗で異なる」が入会金と入会特典のどちらに掛かるかは書かれていない。店舗ページの比較表も入会金「不要」"},
    "trial": {"text": "無料カウンセリング（体験トレーニングの記載なし）", "prices": [0], "src": COURSE,
              "memo": "公式は「無料カウンセリング」のみ。所要時間・体験トレーニングの有無は記載なし"},
    "payment": {"text": "月払い・一括払い。クレジットカード払い・口座振替・銀行振込（料金のよくある質問：月払いでのお支払いになるため、分割払いはございません）",
                "kinds": ["クレジットカード", "口座振替", "銀行振込"], "src": PAY,
                "memo": "カード名は画面に無い（HTMLコメント内の古い表にだけ VISA 等の記載）"},
    "rental": {"text": "ウェア/タオル/靴下/シューズは有料（月8回以上のコースで無料）。個室シャワー・水素水は無料提供",
               "items": {"ウェア": "有料", "シューズ": "有料", "タオル": "有料"}, "src": COURSE,
               "memo": "公式の中で表記が違う：よくある質問は「有料（一部コースで無料）」、支払いページのよくある質問は「ウェアレンタル…の無料提供」、店舗ページのよくある質問は「全てレンタルしております」（料金の記載なし）"},
}

urls = [B + u.strip() for u in open(os.path.join(SRC, "stores.txt")) if u.strip()]
OFF = {}
for u in urls:
    h = raw(u); L = lines(u)
    t = re.search(r"<title>(.*?)｜", h, re.S).group(1).strip()
    j = L.index("＼30秒で予約完了！／")
    k = max(i for i in range(j) if L[i] == t)  # 店名の行の後ろから「30秒で予約完了」までがアクセス
    acc_l = L[k + 1:j]; acc = []
    for l in acc_l:
        if acc and not re.search(r"\d+\s*分|直結|すぐ", acc[-1]): acc[-1] += " " + l
        else: acc.append(l)
    open_note = [l for l in L[k - 3:k] if "オープン" in l or "募集開始" in l]
    ai = L.index("住所")
    hi = L.index("対応時間")
    o = {"src": u, "name": t, "address": L[ai + 1], "access": "／".join(acc), "hours": L[hi + 1], "closed": None,
         "hours_memo": "公式は「対応時間」の表記（料金欄の比較表に「※3 トレーナーの勤務時間によって変動する場合があります」）"}
    park = [l for l in L[ai + 2:hi]]
    if park: o["access_memo"] = "店舗情報に「" + " ".join(park) + "」"
    if open_note: o["name_memo"] = "店舗ページに「" + " ".join(open_note) + "」"
    OFF[u] = o

cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/247workout_g1.json"), encoding="utf-8"))
S = stores()
AMEMO = {  # 番地の切り出しで食い違って見えるが、目で比べた結果（2026-12-25）
    "higashikawaguchi": "当サイトの住所は「戸塚」の「戸」が文字化け（?塚）。番地・建物名は公式と同じ",
    "sanshine": "", "tennouji": "",  # 表記の違いだけ（二丁目1番地＝2-1／都道府県名の有無）
    "kyoto": "当サイトは「塩屋町（河原町通）327-1」、公式は「河原町通蛸薬師下る塩屋町327」。建物名（三條サクラヤビル7階）は同じ",
    "kannai": "当サイトは羽衣町3丁目76-4（建物名なし）、公式は76-3 アクセラ21ビル8F",
}
allc = {addr_core(o["address"]): o for o in OFF.values()}
# 神奈川県の店舗一覧（新丸子店の閉店判定の根拠）
kl = lines(f"{B}/workout/gym/kantou/kanagawa/")
kan = [o["name"] for u, o in OFF.items() if "/kantou/kanagawa/" in u]
out = {"brand": "247workout", "checked": "2026-12-25", "list_url": f"{B}/workout/gym/", "common": common, "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    v = S[p]
    if not u:
        assert not any("新丸子" in l for l in kl)
        out["stores"][p] = {"status": "closed", "src": f"{B}/workout/gym/kantou/kanagawa/",
                            "evidence": "公式の神奈川県の店舗一覧：" + "・".join(kan),
                            "memo": f"{v['name']}（{v.get('address', '')}）は公式の店舗一覧・全店舗ページ（97件）に無い。料金ページ下の店舗一覧にも無い（2026-12-25確認）"}
        continue
    o = dict(OFF[u])
    ka, ko = addr_core(v.get("address", "")), addr_core(o["address"])
    if ka != ko:
        other = allc.get(ka)
        o["address_memo"] = ("当サイトの住所は公式の" + other["name"] + "のもの" if other and other is not OFF[u] else
                             f"当サイトの住所（{v.get('address', '')}）は公式の全店舗ページ（97件）のどれとも番地が合わない。公式の店舗ページに移転の記載なし")
        if p.split("/")[-1] in AMEMO: o["address_memo"] = AMEMO[p.split("/")[-1]]
        if o.get("address_memo") == "": del o["address_memo"]
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/247workout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"][:14], q["price"]) for q in PL])
for p, o in out["stores"].items():
    print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("address_memo", ""), o.get("name_memo", ""))
