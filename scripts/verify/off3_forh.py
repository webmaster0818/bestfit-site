#!/usr/bin/env python3
"""FORH BODY PERFORMANCE（/gyms/forh/*）の公式の値を書き写す（区分③やり直し）。1店舗（札幌・円山）。
公式：forh.jp（トップ下部に住所・営業時間・定休日）、/membership（料金・回数券・支払い・レンタル）、/faq（持ち物）
・Premium 1〜8（月1〜8回・55分）18,000〜74,000円、プレミアムダイエットコース16回217,800円、回数券（1回12,000円・5回券58,000円・10回券110,000円）。全て税込
・入会金33,000円（12月年末キャンペーンで半額16,500円・限定5名・6ヶ月継続が条件）。体験2,980円（その場で入会すれば全額キャッシュバック）
・最寄駅は本文に記載なし（ページタイトルに「円山公園駅徒歩6分」）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://forh.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("forh_jp_.html"); mem = rd("forh_jp_membership.html"); faq = rd("forh_jp_faq.html")
def num(x): return int(x.replace(",", ""))
PL = [{"label": f"Premium {c}（月{c}回・55分）{p}円（税込）", "count": int(c), "minutes": 55, "price": num(p)}
      for c, p in re.findall(r"Premium \| (\d) \| ¥([\d,]+) \| 月に\1回 \| 、55分のパーソナルトレーニング", mem)]
assert len(PL) == 5, PL
m = re.search(r"プレミアムダイエットコース \| パーソナルトレーニング16回\+ \| 栄養管理LINEサポート指導（2ヶ月） \| ([\d,]+)円", mem)
PL.append({"label": f"プレミアムダイエットコース（パーソナルトレーニング16回＋栄養管理LINEサポート指導2ヶ月）{m.group(1)}円（税込）", "count": 16, "minutes": None, "price": num(m.group(1))})
m = re.search(r"チケット回数券の料金は、55分/1回：([\d,]+)円 \| チケット回数券は5回券  ([\d,]+)円（有効期限2ヶ月）、10回券  ([\d,]+)円（有効期限4ヶ月）", mem)
PL += [{"label": f"チケット回数券 1回（55分）{m.group(1)}円（税込）", "count": 1, "minutes": 55, "price": num(m.group(1))},
       {"label": f"チケット回数券 5回券 {m.group(2)}円（有効期限2ヶ月・税込）", "count": 5, "minutes": 55, "price": num(m.group(2))},
       {"label": f"チケット回数券 10回券 {m.group(3)}円（有効期限4ヶ月・税込）", "count": 10, "minutes": 55, "price": num(m.group(3))}]
assert "表示価格は全て税込価格となります" in mem
assert "入会金33,000円が半額に！！ | 限定5名様！" in mem and "入会金 限定5名 | 33,000 | 円 | 16,500 | 円 | ※1" in mem and "※1：６ヶ月の継続が必要となります" in mem
assert "まずは | お試し。 | ¥ | 2,980 | その場でご入会いただいた方は | 体験時の費用を | 全額キャッシュバック" in mem
assert "体験、入会時のお支払いはクレジット決済のみとなります。 | 月会費は口座振替となります。現金は取り扱っておりません。" in mem
assert "ウェア、タオル | （無料）" in mem and "ウェアやシューズは必要ありません。全てお貸し出しいたします。" in mem
a = re.search(r"株式会社FORH \| BODY PERFORMANCE \| (札幌市中央区南2条西23丁目1-1) \| (テイストビル2階) \| Google MAP \| [\d\-]+ \| 営業時間 \| ： \| 平日\s+([\d:\-]+) \| 土祝\s+([\d:\-]+) \| 昼休み \| ： \| ([\d:\-]+) \| 定休日 \| ： \| (\S+) \|", top)
ttl = re.search(r"体験2,980円・(円山公園駅徒歩\d+分)", top)
out = {"brand": "forh", "list_url": B, "common": {}, "stores": {"/gyms/forh/sapporo": {
    "src": B, "name": "FORH BODY PERFORMANCE（札幌・円山）", "name_memo": "公式は1店舗のみで「店」名の表記なし（株式会社FORH BODY PERFORMANCE・札幌円山）",
    "address": "北海道" + a.group(1) + " " + a.group(2), "address_memo": "公式の表記は「札幌市中央区南2条西23丁目1-1 テイストビル2階」（都道府県名なし）",
    "access": ttl.group(1), "access_memo": "最寄駅は公式トップ・料金ページのページタイトル（体験2,980円・円山公園駅徒歩6分）にのみ記載。本文に最寄駅・路線の記載なし",
    "hours": f"平日 {a.group(3)}／土祝 {a.group(4)}／昼休み {a.group(5)}", "closed": a.group(6),
    "price_src": B + "membership", "plans": PL,
    "fee": {"text": "入会金33,000円（税込）。12月年末キャンペーンで半額16,500円（限定5名・6ヶ月の継続が必要）", "prices": [33000, 16500], "src": B + "membership"},
    "trial": {"text": "体験 2,980円（税込）。その場でご入会いただいた方は体験時の費用を全額キャッシュバック", "prices": [2980, 0], "src": B + "membership"}, "trial_src": B + "membership",
    "payment": {"text": "体験、入会時のお支払いはクレジット決済のみ。月会費は口座振替。現金は取り扱っておりません", "kinds": ["クレジットカード", "口座振替"], "src": B + "membership"},
    "rental": {"text": "会員特典：ウェア、タオル（無料）。体験はウェアやシューズは必要ありません（全てお貸し出し）", "items": {"ウェア": "無料", "タオル": "無料", "シューズ": "あり"}, "src": B + "membership"},
    "campaign": {"text": "12月年末キャンペーン：入会金33,000円が半額16,500円（限定5名様・6ヶ月の継続が必要）", "src": B + "membership", "until": "2026年12月末まで（12月年末キャンペーン）"}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/forh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/forh/sapporo"]; print(o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", [(q["count"], q["price"]) for q in PL])
