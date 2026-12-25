#!/usr/bin/env python3
"""drenchworks 札幌店（/gyms/drenchworks/sapporo）の公式の値を書き写す（区分③やり直し）。
公式：customworks.jp（トップ＝店舗情報・アクセス、/price/＝コース一覧・料金・支払い）。店名 drenchworks[ドレンチワークス]・住所 南3条西3丁目10 三信ビル8F で一致。
・ダイエットコース 1ヶ月（8回）114,400円〜／2ヶ月（16回）222,000円〜（税込・60/80/100分）、入会金22,000円
・月額コース（トレーニングorピラティス・40分）通常 2回19,600円／4回31,700円、一年契約 2回17,400円／4回27,300円、入会金11,000円
・チケット制（60分）1回11,000円／4回41,600円／6回61,200円／8回80,000円、入会金11,000円（月額・チケットは税込の表記なし）
・体験コース 4,400円（40分・終了時にいずれかのコースに入会で無料）。支払：銀行振込・クレジットカード（一括or分割、月額はカードのみ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://customworks.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("customworks_jp_.html"); pr = rd("customworks_jp_price_.html")
m = re.search(r"店舗名 \| ドレンチワークス \| 住所 \| 〒[\d-]+ \| (.+?) \| 最寄り駅 .+? 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", top)
acc = re.search(r"(地下鉄すすきの駅から徒歩１分。大通り駅からでも徒歩5分)", top).group(1).replace("。", "／")
def num(x): return int(x.replace(",", ""))
d = pr[pr.find("ダイエットコース | 入会金"):pr.find("月額コース（トレーニングorピラティス）")]
PL = [{"label": f"ダイエットコース {mo}ヶ月（{c}回）{p}円〜（税込・60分/80分/100分）", "count": int(c), "minutes": None, "price": num(p)} for mo, c, p in re.findall(r"(\d)ヶ月（(\d+)回）： \| ([\d,]+)", d)]
mo_ = pr[pr.find("月額コース（トレーニングorピラティス）"):pr.find("チケット制コース")]
for kind in ("通常契約", "一年契約"):
    seg = mo_[mo_.find(kind):]; seg = seg[:seg.find("|", seg.find("|") + 1)]
    PL += [{"label": f"月額コース（トレーニングorピラティス）{kind} 月{c}回 {p}円（40分・税込の表記なし）", "count": int(c), "minutes": 40, "price": num(p)} for c, p in re.findall(r"(\d+)回 ([\d,]+)円", seg)]
tk = pr[pr.find("チケット制コース"):pr.find("体験コース")]
PL += [{"label": f"チケット制コース {c}回 {p}円（60分・税込の表記なし）", "count": int(c), "minutes": 60, "price": num(p)} for c, p in re.findall(r"(\d+)回 ([\d,]+)円", tk)]
assert len(PL) == 10, PL
assert "体験コース | 料金 | 4,400円（税込） | トレーニング時間 | 40分" in pr and "料金無料！" in pr
assert "ウェア・シューズ・タオル等、必要なものは全て無料で貸し出し" in top
o = {"src": B, "name_memo": "公式の店名は「drenchworks[ドレンチワークス]」（1店舗・支店名なし）。店名の照合はしない",
     "address": m.group(1), "access": acc, "hours": m.group(2), "closed": m.group(3)}
out = {"brand": "drenchworks", "list_url": B, "common": {"price_src": B + "price/", "plans": PL,
    "fee": {"text": "入会金：ダイエットコース22,000円(税込)／月額コース・チケット制コース11,000円(税込)", "prices": [22000, 11000]},
    "trial": {"text": "体験コース4,400円（税込・40分）。トレーニング終了時にダイエット・月額・チケット制いずれかのご入会で料金無料", "prices": [4400, 0], "src": B + "price/"},
    "payment": {"text": "銀行振込（一括or分割）・クレジットカード（一括or分割）。月額コースはクレジットカード払いのみ", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"], "src": B + "price/"},
    "rental": {"text": "ウェア・シューズ・タオル等、必要なものは全て無料で貸し出し", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B}},
    "stores": {"/gyms/drenchworks/sapporo": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/drenchworks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o); [print(q["label"]) for q in PL]
