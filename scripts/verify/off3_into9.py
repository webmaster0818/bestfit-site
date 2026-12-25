#!/usr/bin/env python3
"""パーソナルジム INTO9（/gyms/into9/*）の公式の値を書き写す（区分③やり直し）。1店舗（表参道）。
公式：into9.jp /shop/omotesando（店舗名・住所・アクセス・営業時間・定休日・店舗の料金）、/planprice（プラン・オプション）、/trial（体験・貸出）、/faq（支払い・無料体験）
・シェイプアップ（食事管理付）全16回156,700円、バルクアップ全24回221,900円、コンプリート（18回＋座学2回）202,000円、週1回定期 月4回39,200円、単発60分12,000円・30分6,500円
・202,000円のコースは店舗ページでは「バルクアップコース(食事管理付)全20回」、/planprice では「コンプリートコース」→ label は /planprice、plans_memo に両方
・入会金は FAQ に「入会金と…」とあるだけで金額の記載なし。体験は FAQ「無料体験後は…」（/trial に金額の記載なし）。料金に税込・税別の明記なし
・レンタルウェア ALLセット1,000円/回・単品300円（体験はウェア・シューズ貸出・手ぶらOK）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://into9.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "into9_jp_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
sh = rd("shop_omotesando.html"); pp = rd("planprice.html"); tr = rd("trial.html"); fq = rd("faq.html")
def num(x): return int(x.replace(",", ""))
PL = []
for nm in ("シェイプアップコース", "バルクアップコース", "コンプリートコース"):
    seg = pp[pp.find("オールサポート　" + nm):]
    m = re.search(r"回数/期間 \| 料金 \| パーソナルトレーニング \| (.+?) \| ￥([\d,]+) \| ※トレーニングは着替時間10分を含む60分です", seg)
    cnt = re.search(r"全(\d+)回", m.group(1)).group(1); tc = re.match(r"(\d+)回\+座学", m.group(1))
    PL.append({"label": f"食事管理付オールサポート {nm}（{m.group(1)}・1回60分）{m.group(2)}円", "count": int(tc.group(1)) if tc else int(cnt), "minutes": 60, "price": num(m.group(2)), "name_re": nm[:4] if nm != "コンプリートコース" else "コンプリート|20回"})
m = re.search(r"週1回定期コース \|.*?回数/期間 \| 料金 \| パーソナルトレーニング \| 月(\d)回 \| ￥([\d,]+)", pp)
PL.append({"label": f"月額会員コース 週1回定期コース 月{m.group(1)}回（1回60分）{m.group(2)}円/月", "count": int(m.group(1)), "minutes": 60, "price": num(m.group(2))})
m = re.search(r"骨格タイプ別トレーニング \| 60分 \| ￥([\d,]+) \| ショートトレーニング \| 30分 \| ￥([\d,]+)", pp)
PL += [{"label": f"単発会員コース 骨格タイプ別トレーニング 60分 {m.group(1)}円（初回骨格診断付）", "count": 1, "minutes": 60, "price": num(m.group(1))},
       {"label": f"単発会員コース ショートトレーニング 30分 {m.group(2)}円", "count": 1, "minutes": 30, "price": num(m.group(2))}]
assert len(PL) == 6, PL
assert "バルクアップコース(食事管理付)全20回/パーソナルトレーニング18回、座学2回 | ¥202,000" in sh
assert "レンタルウェア ALLセット | ￥1,000 | レンタルウェア 単品（上下ウェア/シューズ/靴下/タオル） | ￥300/個" in pp
assert "トレーニンウェア・シューズは貸出いたしますので" in tr
assert "現金、カード、電子マネー等ございます。" in fq and "無料体験後は、すぐに入会を決めなければいけませんか？" in fq and "入会金と、トレーニングウェア等があれば良いです。" in fq
a = re.search(r"店舗名 \| (INTO9（イントゥーナイン）表参道店) \| 住所 \| 〒[\d\-]+\s+(.+?) \| アクセス \| (.+?) \| 駐車場有り \| TEL \| [\d\-]+ \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", sh)
cl = re.match(r"(不定休)（(.+)）", a.group(5))
out = {"brand": "into9", "list_url": B + "shop", "common": {}, "stores": {"/gyms/into9/omotesando": {
    "src": B + "shop/omotesando", "name": a.group(1), "address": a.group(2), "access": re.sub(r"\s+", " ", a.group(3)).replace(" | ", "／"),
    "hours": a.group(4), "closed": cl.group(1), "hours_memo": "公式の定休日は「不定休（完全予約制のプライベートパーソナルジム）」",
    "price_src": B + "planprice", "plans": PL,
    "plans_memo": "202,000円のコースは店舗ページでは「バルクアップコース(食事管理付)全20回/パーソナルトレーニング18回、座学2回」、料金ページでは「コンプリートコース 18回+座学2回（全20回）」。料金に税込・税別の明記なし",
    "fee": None, "fee_memo": "FAQに「入会金と、トレーニングウェア等があれば良いです」とあるが入会金の金額の記載なし",
    "trial": {"text": "無料体験（骨格診断・体質診断付の体験トレーニング）。体験ページに金額の記載なし、FAQに「無料体験後は…」", "prices": [0], "src": B + "faq"}, "trial_src": B + "trial",
    "payment": {"text": "現金、カード、電子マネー等", "kinds": ["現金", "クレジットカード", "電子マネー"], "src": B + "faq"},
    "rental": {"text": "レンタルウェア ALLセット ￥1,000/回、単品（上下ウェア/シューズ/靴下/タオル）￥300/個。体験はトレーニングウェア・シューズを貸出（手ぶらOK）", "items": {"ウェア": "有料", "シューズ": "有料", "タオル": "有料"}, "src": B + "planprice"}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/into9.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/into9/omotesando"]; print(o["address"], "|", o["access"], "|", o["hours"], o["closed"]); [print(" ", q["label"]) for q in PL]
