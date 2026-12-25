#!/usr/bin/env python3
"""パーソナルジムFUTURE（/gyms/future/*）の公式の値を書き写す（区分③やり直し）。1店舗（谷町六丁目）。
公式：future-gym.com /access/（住所・営業時間・最寄り駅）、/course/（コース・回数券・体験・入会金・支払い・レンタル）、トップ（キャンペーン）
・ダイエットコース 2ヶ月16回217,800円／3ヶ月24回316,800円／4ヶ月32回404,800円（1回90分）、ベンチプレス強化コース、トライアルコース、回数券（1回60分）。税抜表示＋カッコ内税込→税込を採る
・入会金50,000円（税込）。2027スタートダッシュキャンペーン（2027/1/4〜1/31・1月中の入会で入会金0円・体験無料）
・体験5,500円（税込・当日入会で無料）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://future-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("future-gym_com_access_.html"); co = rd("future-gym_com_course_.html"); top = rd("future-gym_com_.html")
def num(x): return int(x.replace(",", ""))
PL = []
for nm, mo, c, tot in re.findall(r"(Short Plan|Basic Plan|Future Plan) \| (\dヶ月)コース \| 全(\d+)回（1回90分） \|.+?コース料金の合計 \| [\d,]+円 \| （税込 ([\d,]+)円）", co):
    PL.append({"label": f"{nm} {mo}コース 全{c}回（1回90分・毎食の食事指導つき）{tot}円（税込）", "count": int(c), "minutes": 90, "price": num(tot)})
assert len(PL) == 3, PL
m = re.search(r"60分 × 20回 \| [\d,]+円 \| （税込 ([\d,]+)円） \| 90分 × 20回 \| トレーニング60分＋ケア30分 \| [\d,]+円 \| （税込 ([\d,]+)円）", co)
PL += [{"label": f"ベンチプレス強化コース 60分×20回 {m.group(1)}円（税込・有効期限6ヶ月）", "count": 20, "minutes": 60, "price": num(m.group(1)), "name_re": "ベンチ"},
       {"label": f"ベンチプレス強化コース 90分×20回（トレーニング60分＋ケア30分）{m.group(2)}円（税込・有効期限6ヶ月）", "count": 20, "minutes": 90, "price": num(m.group(2)), "name_re": "ベンチ"}]
m = re.search(r"トライアルコース \| [\d,]+円 \| （税込 ([\d,]+)円） \| ・ \| トレーニング50分×4回 \| ・ \| 食事指導2週間 \| ・ \| 入会金無料", co)
PL.append({"label": f"トライアルコース（トレーニング50分×4回・食事指導2週間・入会金無料）{m.group(1)}円（税込）", "count": 4, "minutes": 50, "price": num(m.group(1)), "name_re": "トライアル"})
seg = co[co.find("経験者向けのトレーニング回数券（1回60分）"):co.find("カウンセリング・体験・入会金")]
for c, p in re.findall(r"(\d+)回 \| [\d,]+円 \| （税込 ([\d,]+)円）", seg):
    PL.append({"label": f"回数券（経験者向け・1回60分）{c}回 {p}円（税込）", "count": int(c), "minutes": 60, "price": num(p)})
assert len(PL) == 10, PL
assert "入会金は45,455円（税込50,000円）です" in co
assert "トレーニング体験 | 70〜90分（トレーニング60分＋ケア20分） | 5,000円 | （税込 5,500円） | 当日のご入会で無料" in co
pay = re.search(r"お支払い方法は、(現金・銀行振込・クレジットカード・タッチ決済・交通系ICカード・QRコード決済)に対応しております。", co).group(1)
assert "ウェア・タオル・ | シューズ・ドリンク | すべて無料" in co
assert "期間 | 2027.1.4 | （月）〜 | 1.31 | （日）" in top and "1月中のご入会で | 入会金 | 50,000円 | 0 | 円 | 期間中は | トレーニング体験 | 5,500円 | 無料" in top
a = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| (完全予約制・年中無休) \|", ac)
st = ac[ac.find("STATIONS | 最寄り駅"):ac.find("谷町六丁目駅からの道順")]
acc = "／".join(f"{s}（{l}）{e} 徒歩{w}" if e else f"{s}（{l}）徒歩{w}" for s, e, l, w in re.findall(r"(\S+駅) \| (?:(\d+番出口) \| )?(\S+線(?:・\S+線)?) \| (\d+分)", st))
out = {"brand": "future", "list_url": B + "access/", "common": {}, "stores": {"/gyms/future/taniroku": {
    "src": B + "access/", "name": "パーソナルジムFUTURE", "name_memo": "公式は1店舗のみで「谷町六丁目本店」の表記なし",
    "address": a.group(1), "access": acc, "hours": a.group(2), "closed": "年中無休", "hours_memo": "公式は「完全予約制・年中無休」",
    "price_src": B + "course/", "plans": PL,
    "fee": {"text": "入会金50,000円（税込）。2027スタートダッシュキャンペーン（2027/1/4〜1/31）中は1月中の入会で0円", "prices": [50000, 0], "src": B + "course/"},
    "trial": {"text": "トレーニング体験 70〜90分 5,500円（税込）。当日のご入会で無料（1/4〜1/31は体験無料）", "prices": [5500, 0], "src": B + "course/"}, "trial_src": B + "course/",
    "payment": {"text": "お支払い方法は" + pay + "に対応", "kinds": ["現金", "銀行振込", "クレジットカード", "タッチ決済", "交通系ICカード", "QRコード決済"], "src": B + "course/"},
    "rental": {"text": "ウェア・タオル・シューズ・ドリンク すべて無料", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "course/"},
    "campaign": {"text": "2027スタートダッシュキャンペーン（期間2027/1/4〜1/31）：1月中のご入会で入会金50,000円→0円、期間中はトレーニング体験5,500円→無料（体験予約は12/26から受付）", "src": B, "until": "2027年1月31日"}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/future.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/future/taniroku"]; print(o["address"], "|", o["access"], "|", o["hours"], "|", [(q["count"], q["price"]) for q in PL])
