#!/usr/bin/env python3
"""ハングアウト Hang out（/gyms/hangout/*）の公式の値を書き写す（区分③やり直し）。1店舗（横浜・神奈川駅）。
公式：hangout-diet.com（トップに店舗情報・アクセス・体験料・支払いFAQ）、/service/（コース料金）
・ダイエットコース／美ボディメイクコース 各16回/2ヶ月間 176,000円、パーソナルトレーニングコース 月8・月4・月2プラン。税込。オンラインコースは除く
・体験コース（1回75分）5,500円（税込）。入会金は「入会金+88,000円/2ヵ月分」とあるだけで入会金の金額の記載なし
・支払い：基本はクレジットカード、申し出があれば銀行振込など。レンタルの記載なし（体験は手ぶら・私服でも可）
・年末年始休業 2026/12/30〜2027/1/3（お知らせ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://hangout-diet.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "hangout-diet_com_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd(".html"); sv = rd("service_.html")
def num(x): return int(x.replace(",", ""))
PL = []
for nm in ("ダイエットコース", "美ボディメイクコース"):
    p = re.search(nm + r"料金 \| " + nm + r" \| （16回/2ヶ月間） \| ([\d,]+)円 \| （税込）", sv).group(1)
    PL.append({"label": f"{nm}（16回/2ヶ月間・1回60分）{p}円（税込）", "count": 16, "minutes": 60, "price": num(p), "name_re": "美ボディ" if nm.startswith("美") else "^(?!.*美ボディ).*ダイエット"})
for c, p in re.findall(r"パーソナルトレーニングコース \| （月(\d|２)プラン） \| ([\d,]+)円 \| 税込）", sv):
    c = int(c.replace("２", "2")); PL.append({"label": f"パーソナルトレーニングコース（月{c}プラン）{p}円（税込）", "count": c, "minutes": None, "price": num(p)})
assert len(PL) == 5, PL
assert "体験コース料金 | 体験コース | （1回75分） | 5,500円 | （税込）" in sv
assert "初期費用として入会時に入会金 +88,000円 /2ヵ月分 をお支払いただきます。" in sv
assert "A.基本的なお支払方法はクレジットカード払いとなります。 | しかし、お申し出があれば、銀行振込など柔軟に対応させていただくことは可能です。" in top
m = re.search(r"店舗情報 \| 店舗名 \| (Hang out) \| 所在地 \| 〒[\d\-]+ (.+?) \| 電話番号 \| [\d\-]+ \| アクセス \| .+? \| 営業時間 \| (.+?) \| 定休日 \| (\S+) \|", top)
acc = re.search(r"・アクセス \| (横浜駅から徒歩５分。神奈川駅から徒歩３分。)", top).group(1)
out = {"brand": "hangout", "list_url": B, "common": {}, "stores": {"/gyms/hangout/yokohama": {
    "src": B, "name": m.group(1), "name_memo": "公式は1店舗のみで「横浜店」の表記なし",
    "address": m.group(2), "access": "横浜駅から徒歩５分／神奈川駅から徒歩３分", "access_memo": "公式は「" + acc + "」",
    "hours": re.sub(r"\s*：\s*", " ", m.group(3)).replace(" | ", "／").replace(" ～ ", "～"), "closed": m.group(4),
    "hours_memo": "年末年始休業 2026年12月30日（水）～2027年1月3日（日）（公式のお知らせ）",
    "price_src": B + "service/", "plans": PL, "plans_memo": "オンラインダイエットコース・オンライン美ボディメイクコース（各17,600円）はオンラインのため除いた",
    "fee": None, "fee_memo": "美ボディメイクコースの注記に「初期費用として入会時に入会金 +88,000円 /2ヵ月分」とあるが、入会金そのものの金額の記載なし",
    "trial": {"text": "体験コース（1回75分）5,500円（税込）", "prices": [5500], "src": B + "service/"}, "trial_src": B + "service/",
    "payment": {"text": "基本的なお支払方法はクレジットカード払い。お申し出があれば銀行振込など柔軟に対応", "kinds": ["クレジットカード", "銀行振込"], "src": B},
    "rental": None, "rental_memo": "レンタルの記載なし（体験コースは「手ぶらでのご来店もOK」「私服でもご参加いただけます」）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/hangout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/hangout/yokohama"]; print(o["address"], "|", o["hours"], "|", o["closed"], [(q["count"], q["price"]) for q in PL])
