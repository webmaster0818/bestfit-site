#!/usr/bin/env python3
"""NEXUS（/gyms/nexus/akasaka・yokohama）の公式の値を書き写す（区分③・2026-12-25 saburo-2）。
公式：functional-trainig-nexus.com /access/（全店の店名・住所・営業時間・定休日・最寄駅）、/menu/（料金・入会金・体験・レンタル。すべて税込・お一人様）
・料金はマンツーマン指導コース（ライト30分・ベーシック60分・プレミアム90分）だけ。セミパーソナル（1対2）と食事指導は除外
・支払い方法の記載なし
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://functional-trainig-nexus.com/"
rd = lambda n: text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read())
ac = rd("functional-trainig-nexus_com_access_.html"); mn = rd("functional-trainig-nexus_com_menu_.html")
for s in ("NEXUS（ネクサス）パーソナルジム 横浜元町店", "〒231‐0862 神奈川県横浜市中区山手町27-5", "ベイステージ元町 507", "NEXUS（ネクサス）パーソナルジム 赤坂店", "〒107‐0052 東京都港区赤坂8-12-16 NOZY赤坂601",
          "7：00～23：00", "不定休", "「石川町駅」南口より徒歩4分", "「元町・中華街駅」5番出口より徒歩10分", "東京メトロ千代田線「赤坂駅」徒歩5分 「乃木坂駅」徒歩4分"): assert s in ac, s
PL = []
for lab, mins, rows in (("ライトプラン", 30, [(4, 16000), (6, 22200), (8, 28000)]), ("ベーシックプラン", 60, [(4, 29600), (6, 43200), (8, 56000), (12, 81600)]), ("プレミアムプラン", 90, [(4, 43200), (6, 63600), (8, 83200)])):
    assert f"【{lab}】{mins}分/1セッション" in mn, lab
    for c, total in rows:
        assert f"(合計{total:,}円)" in mn, (lab, total)
        PL.append({"label": f"マンツーマン指導コース【{lab}】{mins}分 月{c}回 合計{total:,}円/月（税込）", "count": c, "minutes": mins, "price": total})
for s in ("カウンセリング+トライアルレッスン(60分)", "5,500円", "カウンセリングのみ(60分)", "入会金", "55,000円", "→15,000円", "※体験レッスン当日入会で40,000円OFF。", "事務手数料", "1,000円", "ウェア・タオル・飲料水・シャワーなど", "※料金はすべて税込で、お一人様の料金となります。"): assert s in mn, s
C = {"src": B + "access/", "price_src": B + "menu/", "trial_src": B + "menu/", "hours": "7：00～23：00", "closed": "不定休", "plans": PL,
     "fee": {"text": "入会金 55,000円（体験レッスン当日入会で40,000円OFF＝15,000円）。事務手数料1,000円（現在キャンペーンにつき無料）", "prices": [55000, 15000]},
     "trial": {"text": "カウンセリング+トライアルレッスン(60分) 5,500円。カウンセリングのみ(60分)は無料", "prices": [5500, 0], "src": B + "menu/"},
     "payment": None,
     "rental": {"text": "ウェア・タオル・飲料水・シャワーなど 無料", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "menu/"},
     "campaign": {"text": "事務手数料 1,000円→0円（現在キャンペーン中につき無料）", "src": B + "menu/", "until": None}}
out = {"brand": "nexus", "list_url": B, "common": C, "stores": {
    "/gyms/nexus/yokohama": {"name": "横浜元町店", "name_memo": "公式は「NEXUS（ネクサス）パーソナルジム 横浜元町店」",
        "address": "〒231‐0862 神奈川県横浜市中区山手町27-5 ベイステージ元町 507",
        "access": "JR根岸線・JR京浜東北線「石川町駅」南口より徒歩4分／みなとみらい線「元町・中華街駅」5番出口より徒歩10分"},
    "/gyms/nexus/akasaka": {"name": "赤坂店", "name_memo": "公式は「NEXUS（ネクサス）パーソナルジム 赤坂店」",
        "address": "〒107‐0052 東京都港区赤坂8-12-16 NOZY赤坂601",
        "access": "東京メトロ千代田線「赤坂駅」徒歩5分／「乃木坂駅」徒歩4分"}}}
assert "※コース受講者は最低2ヶ月の継続が必要です。" in mn
C["plans_note"] = "コース受講者は最低2ヶ月の継続が必要"
for _o in out["stores"].values(): _o.update({"hours": C["hours"], "closed": C["closed"], "src": C["src"]})  # 店ごとの欄に入れる（redo3 は営業時間・定休日・出典を店の値で見る）
out["stores"]["/gyms/nexus/yokohama"]["name_mismatch"] = True  # tomomi-2 1585969230166233242：横浜店 → 公式の「横浜元町店」  # 店ごとの欄に入れる（redo3 は営業時間・定休日を店の値で比べる）
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/nexus.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(PL), "plans")
