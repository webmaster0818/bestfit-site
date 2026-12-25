#!/usr/bin/env python3
"""パーソナルジムADJUST（/gyms/adjust/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：adjust-gym.com。/access/・/price/ の「店舗案内」（店名・住所・営業時間・定休日・アクセス）、/price/（料金・入会金・体験・レンタル）。
・料金ページに税込・税別の表記なし、1回の分数の記載なし → 書かれた金額をそのまま、minutes は None
・支払い方法の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://adjust-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("adjust-gym_com_access_.html"); pr = rd("adjust-gym_com_price_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
def num(x): return int(x.replace(",", ""))
PL = []
for title, a, b in (("ダイエットボディメイクコース（食事指導付）", "痩せたい方向け | ダイエットボディメイクコース（食事指導付）", "姿勢改善・機能改善をしたい方向け"), ("トレーニングコース", "姿勢改善・機能改善をしたい方向け | トレーニングコース", "割引特典")):
    seg = pr[pr.find(a):pr.find(b, pr.find(a) + 10)]
    for c, per, yen, _, day, _ in re.findall(r"\| (\d+) \| 回 \| (\d+ヶ月（\d+ヶ月）) \| (?:1回あたり最安 \| )?([\d,]+)円 \| ([\d,]+)円 \| ／回 \| ([\d,]+)円 \| ([\d,]+)円 \| ／回", seg):
        PL.append({"label": f"{title} {c}回 {yen}円（目安期間（有効期限）{per}。デイタイム割 平日12〜17時限定 {day}円）", "count": int(c), "minutes": None, "price": num(yen)})
    assert sum(1 for q in PL if q["label"].startswith(title)) == 4, title
seg = pr[pr.find("アフタープラン | コース終了後も続けたい方へ"):pr.find("COMPARISON")]
sub = seg[:seg.find("回数券")]; tk = seg[seg.find("回数券"):]
for c, yen in re.findall(r"\| (\d+)回 \| ([\d,]+)円 \| 1回あたり", sub):
    PL.append({"label": f"アフタープラン 月額制（サブスク） {c}回 {yen}円", "count": int(c), "minutes": None, "price": num(yen), "memo": "コース終了後も続けたい方へ"})
for c, yen in re.findall(r"\| (\d+)回 \| ([\d,]+)円 \| 1回あたり", tk):
    PL.append({"label": f"アフタープラン 回数券 {c}回 {yen}円", "count": int(c), "minutes": None, "price": num(yen), "memo": "コース終了後も続けたい方へ"})
assert len(PL) == 15, len(PL)
need(pr, "期間限定 | 体験トレーニング＋カウンセリング | 通常 5,500円 | 990 | 円 | 当日入会で体験料無料（12/31まで）", "入会金 | 33,000円 | 当日入会で無料キャンペーン中", "入会金 | 33,000円 | カウンセリング | 無料")
need(ac, "JR京浜東北線・横浜市営地下鉄 | 関内駅 | 徒歩 | 8 | 分", "ウェア・シューズ・タオルは無料でレンタルしています。")
m = re.search(r"店舗名 \| (.+?) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 電話番号 \| [\d\-]+ \| 営業時間 \| (.+?) \| (.+?) \| 定休日 \| (.+?) \| アクセス \| (.+?) \| (.+?) \| (.+?) \| Google", ac)
o = {"src": B + "access/", "name": m.group(1).replace("パーソナルジムADJUST ", ""), "name_memo": "公式の表記は「" + m.group(1) + "」",
     "address": m.group(2), "access": "／".join(m.group(6, 7, 8)) + "／JR京浜東北線・横浜市営地下鉄 関内駅 徒歩8分", "access_memo": "関内駅は店舗案内の表に無く、アクセスページの駅別案内（関内駅 徒歩8分）から",
     "hours": m.group(3) + "／" + m.group(4), "closed": m.group(5)}
out = {"brand": "adjust", "list_url": B + "access/", "common": {"price_src": B + "price/", "plans": PL,
    "plans_memo": "料金ページに税込・税別の表記なし、1回あたりの時間の記載なし（書かれた金額をそのまま記録）",
    "fee": {"text": "入会金33,000円（当日入会で無料キャンペーン中）", "prices": [33000, 0], "memo": "税込・税別の表記なし"},
    "trial": {"text": "体験トレーニング＋カウンセリング 通常5,500円 → 期間限定990円。当日入会で体験料無料（12/31まで）。カウンセリングは無料", "prices": [5500, 990, 0], "src": B + "price/"},
    "trial_src": B + "price/", "payment": None, "payment_src": B + "price/",
    "rental": {"text": "ウェア・シューズ・タオルは無料でレンタル", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "access/"},
    "campaign": {"text": "体験トレーニング＋カウンセリング 期間限定990円（通常5,500円）・当日入会で体験料無料／入会金 当日入会で無料キャンペーン中", "src": B + "price/", "until": "12/31（体験料無料）"}},
    "stores": {"/gyms/adjust/sakuragicho": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/adjust.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"])
print(o)
