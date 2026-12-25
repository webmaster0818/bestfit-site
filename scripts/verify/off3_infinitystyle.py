#!/usr/bin/env python3
"""aperfect circle beauty（/gyms/infinitystyle/*・旧 INFINITY☆STYLE）の公式の値を書き写す（区分③やり直し）。1店舗（小倉）。
公式：infinitystyle-jack.jimdofree.com（トップ：営業時間・所在地、/トレーニングコース-料金/：料金・入会金・体験・支払い、/体験ご予約-お問合せ/：アクセス欄の所在地）
・料金は全角数字で表記。美ボディダイエット2ヶ月16回192,160円・3ヶ月24回266,740円、レギュラー週2回/週1回×50分/80分、ペアトレ（お1人様分）、ビジター7,000円。税込
・入会金8,000円（税込）。体験（約120分・カウンセリング・筋膜リリース付き）3,000円（税込）
・所在地の建物名が公式の中で違う（トップ「StudieⅦ 馬借４階４B」／体験予約ページ「ジャパンクリエイトビル4階4B」）→ address_memo
・トップの Getfit 掲載の文言は使わない（決まり）
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://infinitystyle-jack.jimdofree.com/"
P = os.path.join(SRC, "pages")
def rd(k): return " | ".join(text(open(os.path.join(P, [f for f in os.listdir(P) if k in f][0]), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("jimdofree_com_.html"); pr = rd("_E6_96_99_E9_87_91_"); rv = rd("_E4_BD_93_E9_A8_93_")
def num(x): return int(unicodedata.normalize("NFKC", x).replace(",", ""))
PL = []
for m in re.finditer(r"美ボディダイエット([２３])ヶ月(?: \| )?コース \| 週２回８０分＋２０分 \| ￥([０-９，]+)（税込）(?: \| | )([０-９]+)(?: \| )?回", pr):
    PL.append({"label": f"美ボディダイエット{num(m.group(1))}ヶ月コース 週2回80分＋20分（筋膜リリース付き）{num(m.group(2)):,}円（税込）", "count": num(m.group(3)), "minutes": 80, "price": num(m.group(2))})
for w, mn, p, c in re.findall(r"レギュラー週([１２])回([５８]０)分コース \| 週[１２]回[５８]０分＋２０分 \| ￥([０-９，]+)（税込）\s+月(\d)回", pr):
    PL.append({"label": f"美ボディレギュラー週{num(w)}回{num(mn)}分コース（＋筋膜リリース20分・月{num(c)}回）{num(p):,}円（税込）", "count": num(c), "minutes": num(mn), "price": num(p)})
for w, p, c in re.findall(r"ペアトレ週([１２])回５０分コース \| 週[１２]回５０分＋２０分 \| ￥([０-９，]+)(?:（)?税込） \| 月(\d)回 お１人様分", pr):
    PL.append({"label": f"美尻シェイプペアトレ週{num(w)}回50分コース（3名様まで・月{num(c)}回・お1人様分）{num(p):,}円（税込）", "count": num(c), "minutes": 50, "price": num(p), "name_re": "ペア"})
m = re.search(r"ビジター基本料金 50分＋20分 ￥([\d,]+) 筋膜リリース付き", pr)
PL.append({"label": f"ビジター基本料金 50分＋20分（筋膜リリース付き）{m.group(1)}円（税込）", "count": 1, "minutes": 50, "price": num(m.group(1))})
assert len(PL) == 9, PL
assert "入会金 ￥8,000" in pr and "※入会金が別途￥8,000税込必要です。" in pr
assert "初回特別カウンセリング、筋膜リリース付き超体験美ボディパーソナルを￥3,000税込で行なっております。" in pr and "約１２０分 | 超体験パーソナル | ￥３，０００" in pr
assert "料金は、当日現金入金または前払い制になっております。" in pr and "トレーニング料金は当日現金一括払い" in pr
assert "ご用意頂く物 | ・ヨガウェア（なければ運動着）" in pr and "・室内シューズ" in pr
h = re.search(r"営業時間 \| (１１時〜２４時) \| 朝活早朝トレーニング枠新設 \| (６時〜８時)", top)
a = re.search(r"「aperfect circle beauty」 \| 〒[\d\-]+ \| (福岡県北九州市小倉北区馬借３-３-３７) \| (StudieⅦ 馬借４階４B)", top)
a2 = re.search(r"当スタジオまでのアクセス \| aperfect circle beauty \| 〒\S+ \| (.+?) \| (.+?) \|", rv)
out = {"brand": "infinitystyle", "list_url": B, "common": {}, "stores": {"/gyms/infinitystyle/kokura": {
    "src": B, "name": "aperfect circle beauty", "name_memo": "公式は1店舗のみで「小倉店」の表記なし（北九州市小倉北区のパーソナルジム）",
    "address": a.group(1) + " " + a.group(2),
    "address_memo": f"公式の中で建物名が違う：トップ下部「{a.group(1)} {a.group(2)}」／体験予約ページのアクセス欄「{a2.group(1)} {a2.group(2)}」。番地（馬借3-3-37・4階4B）は同じ",
    "access": "", "access_memo": "公式に最寄駅の記載なし",
    "hours": f"{h.group(1)}／朝活早朝トレーニング枠 {h.group(2)}", "closed": None, "hours_memo": "公式に定休日の記載なし",
    "price_src": B + "トレーニングコース-料金/", "plans": PL,
    "fee": {"text": "入会金 ￥8,000（税込）。レギュラーコースは初回プロテイン、サプリメント代 ￥7,000", "prices": [8000], "src": B + "トレーニングコース-料金/"},
    "trial": {"text": "無料カウンセリング付き 約120分 超体験パーソナル（筋膜リリース付き）￥3,000（税込）", "prices": [3000], "src": B + "トレーニングコース-料金/"}, "trial_src": B + "トレーニングコース-料金/",
    "payment": {"text": "料金は当日現金入金または前払い制（前払いはお振込み）。トレーニング料金は当日現金一括払い", "kinds": ["現金", "銀行振込"], "src": B + "トレーニングコース-料金/"},
    "rental": None, "rental_memo": "レンタルの記載なし（体験の持ち物：ヨガウェア（なければ運動着）・運動時に履く靴下・室内シューズ）",
    "plans_memo": "学生特別割引（学割10%OFF）あり・金額の表は無し"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/infinitystyle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/infinitystyle/kokura"]; print(o["address"], "|", o["hours"], "|", o["address_memo"]); [print(" ", q["label"]) for q in PL]
