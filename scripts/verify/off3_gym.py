#!/usr/bin/env python3
"""JIYUGAOKA GYM PLAYGRAND（/gyms/gym/*・当サイトのブランド名 JIYUGAOKA GYM）の公式の値を書き写す（区分③やり直し）。1店舗（自由が丘・奥沢）。
公式：jiyugaoka-gym.com /access/（所在地・アクセス・営業時間・定休日）、/pricing/（料金・体験・支払い）、/faq/（支払い・持ち物）
・60DAYS PROGRAM 217,800円、PAIR PROGRAM 327,800円/2名様、MONTHLY 月4回・月6回×45分/60分、TICKET 45分/60分の1回・5回・10回券。すべて税込
・入会金：チケットプランは「入会金なし」。他のプランの入会金の記載なし → fee None
・体験トレーニング 6,600円（税込）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://jiyugaoka-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "jiyugaoka-gym_com_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("access_.html"); pr = rd("pricing_.html"); fq = rd("faq_.html")
def num(x): return int(x.replace(",", ""))
PL = [{"label": "60DAYS PROGRAM（2ヶ月の短期集中・食事サポート）" + re.search(r"■60DAYS PROGRAM \| ([\d,]+)円 \| （税込）", pr).group(1) + "円（税込）", "count": None, "minutes": None, "price": num(re.search(r"■60DAYS PROGRAM \| ([\d,]+)円", pr).group(1))},
      {"label": "PAIR PROGRAM " + re.search(r"■PAIR PROGRAM \| ([\d,]+)円 \| （税込） \| / 2名様", pr).group(1) + "円（税込）/2名様", "count": None, "minutes": None, "price": num(re.search(r"■PAIR PROGRAM \| ([\d,]+)円", pr).group(1)), "name_re": "ペア|PAIR|pair"}]
seg = pr[pr.find("■MONTHLY PLAN"):pr.find("■TICKET PLAN")]
for fr, c, mn, p in re.findall(r"(週1(?:＆2)?ペース)（月(\d)回） \| (\d+)分 \| ¥([\d,]+) \|", seg):
    PL.append({"label": f"MONTHLY PLAN {fr}（月{c}回）{mn}分 {p}円/月（税込）", "count": int(c), "minutes": int(mn), "price": num(p)})
assert "※お支払いはクレジットカードによる自動引落になります。" in seg
seg = pr[pr.find("■TICKET PLAN"):pr.find("オプションメニュー")]
for mn, c, p in re.findall(r"(\d+)分×(\d+)回券 \| ¥([\d,]+) \|", seg):
    PL.append({"label": f"TICKET PLAN {mn}分×{c}回券 {p}円（税込）", "count": int(c), "minutes": int(mn), "price": num(p)})
assert len(PL) == 12, PL
assert "体験トレーニング | ¥6,600 | ¥6,600" in seg and "入会金なしで、1回から専門的な指導を受けられる" in seg
pay = re.search(r"(クレジットカード（Visa, Mastercard, JCB, American Expressなど主要ブランド）、各種電子マネー、QRコード決済)などがご利用いただけます", fq).group(1)
assert "基本的には、動きやすい服装と室内シューズがあれば大丈夫です。 | PLAYGRANDでは、タオルやアメニティを完備しており" in fq
assert "基本的に手ぶらでお越しいただけますが、ご自身のトレーニングウェアやシューズをご持参いただくことも可能です。" in pr
a = re.search(r"所在地 \| 〒[\d\-]+ \| (.+?) \| アクセス \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \| (.+?) \| 定休日 \| (.+?) \| 駐車", ac)
out = {"brand": "gym", "list_url": B, "common": {}, "stores": {"/gyms/gym/jiyugaoka": {
    "src": B + "access/", "name": "JIYUGAOKA GYM PLAYGRAND（自由が丘）", "name_memo": "公式サイト名は「PLAYGRAND」（著作権表記 JIYUGAOKA GYM PLAYGRAND）。1店舗のみで「自由が丘店」の表記なし",
    "address": a.group(1), "access": a.group(2) + " " + a.group(3),
    "hours": a.group(4) + " " + a.group(5), "closed": a.group(6), "hours_memo": "全ページ下部は「10:00〜22:00（毎週火曜休）※年末年始など時期により変更する場合があります」",
    "price_src": B + "pricing/", "plans": PL,
    "fee": None, "fee_memo": "チケットプランは「入会金なし」。他のプランの入会金の記載は公式に無い",
    "trial": {"text": "体験トレーニング 6,600円（税込）。無料カウンセリングもあり", "prices": [6600], "src": B + "pricing/"}, "trial_src": B + "pricing/",
    "payment": {"text": pay + "（マンスリープランはクレジットカードによる自動引落）", "kinds": ["クレジットカード", "電子マネー", "QRコード決済"], "src": B + "faq/"},
    "rental": {"text": "タオルやアメニティを完備。持ち物は「動きやすい服装と室内シューズ」（料金ページは「基本的に手ぶらでお越しいただけますが、ご自身のトレーニングウェアやシューズをご持参いただくことも可能」）。ウェア・シューズ保管は月額550円", "items": {"タオル": "あり"}, "src": B + "faq/"},
    "rental_memo": "ウェア・シューズの貸出の有無は公式の中で書き方が分かれる（FAQは服装とシューズを持参、料金ページは手ぶらで可）ため items に入れていない"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/gym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/gym/jiyugaoka"]; print(o["address"], "|", o["access"], "|", o["hours"], o["closed"], "|", [(q["count"], q["minutes"], q["price"]) for q in PL])
