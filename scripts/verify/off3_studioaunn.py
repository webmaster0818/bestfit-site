#!/usr/bin/env python3
"""studioAUNN（/gyms/studioaunn/odawara）の公式の値を書き写す（区分③やり直し・batch5）。
公式：aunnsport.com（/access/ 所在地・アクセス・店舗情報の営業時間、/price/ 料金・入会金、/reserve/ 無料体験・営業日程）
・営業時間が公式の中で2通り：/access/ の店舗情報欄「平日8:30～21:00 土曜7:30～21:00」と /reserve/ の営業日程表（月水木金8:30〜19:00・火13:30〜19:00・土8:00〜19:00）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://aunnsport.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
ac = rd("aunnsport_com_access_.html"); pr = rd("aunnsport_com_price_.html"); rs = rd("aunnsport_com_reserve_.html")
o = {"src": B + "access/"}
o["name"] = re.search(r"名称 \| (.+?) \|", ac).group(1)
o["address"] = re.search(r"所在地 \| 〒250-0042\s*(.+?) \|", ac).group(1)
o["address_memo"] = "公式の補足：「スタジオは正和ビルみなみの2階」"
need(ac, "スタジオは正和ビルみなみの2階")
acc = re.findall(r"\| ((?:大雄山線|小田急線)[^|]*?徒歩[^|]+?分)(?= \|)", ac)
o["access"] = "／".join(re.sub(r"\s+", "", x) for x in acc)
h = re.search(r"営業時間 \| (平日[^|]+) \| (土曜[^|]+) \| 定休日：([^|]+) \|", ac)
o["hours"] = h.group(1) + " " + h.group(2); o["closed"] = h.group(3).strip()
need(rs, "月曜日 | ８：３０〜１９：００ | 火曜日 | １３：３０〜１９：００", "土曜日 | ８：００〜１９：００ | 完全予約制、日曜祝日休み")
o["hours_memo"] = "公式の中で営業時間が2通り。/access/ の店舗情報は「平日8:30～21:00 土曜7:30～21:00」、/reserve/ の営業日程表は「月・水・木・金 8:30〜19:00／火 13:30〜19:00／土 8:00〜19:00（日曜祝日休み）」"
need(pr, "月会員 | ※1セッション | ￥7,700 | (税込)", "※３ヶ月継続利用 | ・１ヶ月あたり 30,800円", "単発会員 | ・1セッション　￥11,000(税込)", "週2回×2ヶ月（16回）の基本コース", "¥248,000（分割払い可）", "【入会金】￥10,000")
PL = [{"label": "パーソナルトレーニング 月会員 1セッション7,700円（税込・3ヶ月継続利用・1ヶ月あたり30,800円）", "count": 1, "minutes": None, "price": 7700},
      {"label": "パーソナルトレーニング 単発会員 1セッション11,000円（税込）", "count": 1, "minutes": None, "price": 11000},
      {"label": "ダイエットコース 週2回×2ヶ月（16回）248,000円（分割払い可・税込/税別の表記なし）", "count": 16, "minutes": None, "price": 248000, "memo": "税込・税別の表記なし。1回の時間の記載なし"}]
out = {"brand": "studioaunn", "list_url": B, "common": {"price_src": B + "price/", "plans": PL,
    "fee": {"text": "入会金10,000円（初回時のみ。税込・税別の表記なし）", "prices": [10000], "memo": "税込・税別の表記なし"},
    "trial": {"text": "無料体験（1時間：カウンセリング・改善策提案・改善トレーニング体験）", "prices": [0], "src": B + "reserve/"}, "trial_src": B + "reserve/",
    "payment": {"text": "ダイエットコースは分割払い可（ほかの支払い方法の記載なし）", "kinds": ["分割・ローン"], "src": B + "price/"}, "payment_src": B + "price/",
    "rental": None, "rental_src": B + "price/"},
    "stores": {"/gyms/studioaunn/odawara": o}}
need(rs, "無料体験ではじっくり1時間")
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/studioaunn.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
