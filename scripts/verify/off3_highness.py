#!/usr/bin/env python3
"""プライベートジムHighness（ハイネス）（/gyms/highness/*）の公式の値を書き写す（区分③やり直し）。1店舗（難波）。
公式：hqf.osaka /access/（店舗名・所在地・営業時間・定休日・アクセス）、/course/（コース料金・入会金・支払い・レンタル）
・スタンダード 1ヶ月8回99,000円・2ヶ月16回176,000円・3ヶ月24回231,000円（50分/回）。モニター・通い放題・ハードゲイナーは通常価格とキャンペーン価格（「2026春のダイエット応援キャンペーン」・経過写真の掲載協力が条件）
・入会金11,000円（体験当日入会で0円）。体験はナビ・下部の「無料体験予約」「LINEで無料予約」のみ（金額の記載は無料のみ）
・料金ページの「2026春のダイエット応援キャンペーン」は12月時点でも掲載されたまま（期限の記載なし）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://hqf.osaka/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "hqf_osaka_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("access_.html"); co = rd("course_.html")
def num(x): return int(x.replace(",", ""))
PL = []
CAMP = "2026春のダイエット応援キャンペーン"
for nm, desc, cnt, a, b, cond in (("2ヶ月モニターコース", "トレーニング 11回/2ヶ月（50分/回）", 11, "限定5名 | 2ヶ月モニターコース", "スタンダードコース | 分割OK", "限定5名・モニター"),
                                  ("通い放題コース", "トレーニング 通い放題（50分/回）・3ヶ月", None, "通い放題コース | 分割OK", "限定3名 | ハードゲイナーコース", "期間限定"),
                                  ("ハードゲイナーコース", "トレーニング 16回/3ヶ月（50分/回）", 16, "限定3名 | ハードゲイナーコース", "レンタルジム", "限定3名・期間限定")):
    seg = co[co.find(a):co.find(b)]
    m = re.search(r"通常価格 \| ([\d,]+) \| 円 \| [\d,]+円/月 \| キャンペーン価格 \| ([\d,]+) \| 円", seg)
    assert "条件 | 広告などに経過写真の掲載をご協力いただける方限定 | （顔隠しOK）" in seg
    PL.append({"label": f"{nm}（{desc}）通常価格 {m.group(1)}円", "count": cnt, "minutes": 50, "price": num(m.group(1)), "name_re": nm[:4]})
    PL.append({"label": f"{nm}（{desc}）キャンペーン価格 {m.group(2)}円（{CAMP}・{cond}・経過写真の広告掲載に協力いただける方限定）", "count": cnt, "minutes": 50, "price": num(m.group(2)), "until": None})
seg = co[co.find("スタンダードコース | 分割OK"):co.find("通い放題コース | 分割OK")]
for mo, c, p in re.findall(r"(\d)ヶ月 (\d+)回 \| ([\d,]+) \| 円", seg):
    PL.append({"label": f"スタンダードコース {mo}ヶ月 {c}回（50分/回）{p}円", "count": int(c), "minutes": 50, "price": num(p), "name_re": "スタンダード"})
assert len(PL) == 9, PL
assert co.count("入会金 | 11,000円 | （別途） | 体験当日入会で0円に！") == 4
pay = re.search(r"お支払い方法 \| (現金一括/分割払い/各種クレジットカード/PayPay/自社ローン（審査なし）)", co).group(1)
assert "トレーニングウェア一式＋シューズを貸出ししております" in co
assert "無料体験予約" in co and "LINEで無料予約" in co
m = re.search(r"店舗名 \| (プライベートジムHighness（ハイネス）) \| 所在地 \| 〒[\d\-]+\s+(.+?) \| 電話番号 \| [\d\-]+ \| 営業時間 \| (.+?) \| 定休日 \| (\S+) \|", ac)
assert "JR難波駅から徒歩3分に位置し" in ac
out = {"brand": "highness", "list_url": B + "access/", "common": {}, "stores": {"/gyms/highness/nanba": {
    "src": B + "access/", "name": m.group(1), "name_memo": "公式は1店舗のみで「難波店」の表記なし",
    "address": "大阪府" + m.group(2), "address_memo": "公式の表記は「〒556-0022 大阪市浪速区桜川1-2-6 ZENⅡ401」（府名なし）",
    "access": "JR難波駅から徒歩3分", "hours": m.group(3), "closed": m.group(4),
    "price_src": B + "course/", "plans": PL, "plans_memo": "レンタルジム（場所貸し）は除いた。料金に「税込」の明記は無い（税抜の表記も無い）",
    "fee": {"text": "入会金 11,000円（別途）。体験当日入会で0円", "prices": [11000, 0], "src": B + "course/"},
    "trial": {"text": "無料体験（「無料体験予約」「LINEで無料予約」）", "prices": [0], "src": B + "course/"}, "trial_src": B + "course/",
    "payment": {"text": pay, "kinds": ["現金", "分割・ローン", "クレジットカード", "PayPay"], "src": B + "course/"},
    "rental": {"text": "手ぶらでOK：トレーニングウェア一式＋シューズを貸出し", "items": {"ウェア": "あり", "シューズ": "あり"}, "src": B + "course/"},
    "campaign": {"text": CAMP + "：2ヶ月モニターコース 154,000円→99,000円、通い放題コース 330,000円→297,000円、ハードゲイナーコース 231,000円→148,500円（経過写真の広告掲載に協力いただける方限定）", "src": B + "course/", "until": None}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/highness.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/highness/nanba"]; print(o["address"], "|", o["hours"], o["closed"], [(q["count"], q["price"]) for q in PL])
