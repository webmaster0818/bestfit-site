#!/usr/bin/env python3
"""女性専用パーソナルジム KayG＋（/gyms/kayg/*）の公式の値を書き写す（区分③やり直し）。1店舗（新宿御苑前）。
公式：kayg.jp（トップ：店舗・体験・レンタル・支払いFAQ）、/plan-price/（入会金・コース料金・店舗）
・入会金¥30,000。ライト 8回59,800円・スタンダード 8回79,800円・プレミアム 8回109,800円（各「今なら10％OFF」の表示つき。表示額が割引後かどうか・税込かどうかの記載なし）。オプションのパーソナルストレッチは除く
・初回体験レッスン・カウンセリング無料（ページタイトル・「無料初回予約」）
・最寄駅・定休日の記載なし（「24時間受付/年中無休」は電話受付の文言）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://kayg.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "kayg_jp_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd(".html"); pp = rd("plan-price_.html")
def num(x): return int(x.replace(",", ""))
PL = []
for nm, kind, c, p in re.findall(r"(ライトコース|スタンダード コース|プレミアム コース) \| .+? \| 回数 \| (\S+プラン) \| (\d+)回 \| 今なら10％OFF \| ([\d,]+)円", pp):
    PL.append({"label": f"{nm} {kind} {c}回 {p}円（「今なら10％OFF」の表示あり）", "count": int(c), "minutes": None, "price": num(p)})
assert len(PL) == 3, PL
assert "入会金 | ¥ | 30,000 |" in pp
assert "完全個室のパーソナルジムで初回体験レッスン・カウンセリング無料" in top
assert "ウェア・シューズ・靴下・タオルを無料レンタルしています。" in top
assert "クレジットカード各社と当社指定の信販会社によるローンで月々9,800円〜お支払いが可能です。 | 現金の分割もございますので" in top
m = re.search(r"店舗名 \| (KayG＋ 新宿御苑前店) \| 住所 \| 〒[\d\-]+ (.+?) \| TEL \| [\d\-]+ \| 営業時間 \| (\S+) \|", pp)
assert "店舗名 | KayG 新宿御苑前店 | 住所 | 〒160-0022 東京都新宿区新宿1丁目15番4 Rimba Shinjuku Gyoen 3階" in top
out = {"brand": "kayg", "list_url": B, "common": {}, "stores": {"/gyms/kayg/higashishinjuku": {
    "src": B + "plan-price/", "name": m.group(1), "name_memo": "料金ページは「KayG＋ 新宿御苑前店」、トップの店舗欄は「KayG 新宿御苑前店」",
    "address": m.group(2), "access": "", "access_memo": "公式に最寄駅の記載なし（「新宿御苑前」の店名のみ）",
    "hours": m.group(3), "closed": None, "hours_memo": "公式に定休日の記載なし（「24時間受付/年中無休」は電話受付の文言）",
    "price_src": B + "plan-price/", "plans": PL,
    "plans_memo": "各コースに「今なら10％OFF」と表示。表示の金額が割引後か通常価格かは書かれていない。税込・税別の記載なし。オプション（パーソナルストレッチ30分 8回39,800円）は除いた。「※長期割引あります」の金額表は無し",
    "fee": {"text": "入会金 ¥30,000", "prices": [30000], "src": B + "plan-price/"},
    "trial": {"text": "初回体験レッスン・カウンセリング無料", "prices": [0], "src": B}, "trial_src": B,
    "payment": {"text": "クレジットカード各社と当社指定の信販会社によるローン（月々9,800円〜）。現金の分割もあり", "kinds": ["クレジットカード", "分割・ローン", "現金"], "src": B},
    "rental": {"text": "ウェア・シューズ・靴下・タオルを無料レンタル（ミネラルウォーターも無料）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/kayg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/kayg/higashishinjuku"]; print(o["name"], o["address"], o["hours"], [(q["label"]) for q in PL])
