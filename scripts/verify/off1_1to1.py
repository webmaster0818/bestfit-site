#!/usr/bin/env python3
"""ピラティス＆ジム1to1（/gyms/1to1/*）の公式の値を書き写す（区分①やり直し）。
公式：azure-collaboration.co.jp（運営 株式会社アジュールコラボレーション）。店舗ページ /studios/<店>（営業時間・住所・アクセス。
同じ内容が2回出る。1回目は恵比寿店のアクセスが「JJR恵比寿駅東口」と誤字のため2回目を採る）、料金 /price、よくある質問 /faq。
・定休日の記載なし → closed は None
・支払い方法の記載なし（/flow は「コース料金をお支払い頂き」のみ）→ payment は None
使い方：python3 scripts/verify/off1_1to1.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://azure-collaboration.co.jp"; PR = B + "/price"; FAQ = B + "/faq"; LIST = B + "/studios"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/1to1_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return [l for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]

PS = " | ".join(lines(PR)); FS = " | ".join(lines(FAQ)); LS = lines(LIST)
for x in ("ダイエットコース | 2ヶ月で179,685円（税込） | 入会金はずっと無料！", "・60分セッション×16回コース", "※キャンペーン適用で全18回の場合の金額となります。",
          "40分コース　6,600円(税込) | 時間内訳 | ・トレーニング | 30分", "60分コース　9,900円(税込) | 時間内訳 | ・トレーニング | 50分", "80分コース　13,200円(税込)", "体験レッスン 通常価格 5,500円（税込） → | 0円"):
    assert x in PS, x
PLANS = [
    {"label": "ダイエットコース 2ヶ月で179,685円（税込）・60分セッション×16回コース（当日の入会で2セッションサービス・※キャンペーン適用で全18回の場合の金額）・LINEでの食事指導付き", "count": 16, "minutes": 60, "price": 179685,
     "memo": "料金ページに「※キャンペーン適用で全18回の場合の金額となります。」"},
    {"label": "単発/都度払いコース 40分コース 6,600円（税込）（トレーニング30分・お着替え10分）", "count": 1, "minutes": 30, "price": 6600},
    {"label": "単発/都度払いコース 60分コース 9,900円（税込）（トレーニング50分・お着替え10分）", "count": 1, "minutes": 50, "price": 9900},
    {"label": "単発/都度払いコース 80分コース 13,200円（税込）（トレーニング50分・ストレッチ&整体20分・お着替え10分）", "count": 1, "minutes": None, "price": 13200},
]
assert "ソックス・シューズ・タオルは一式無料レンタル致します" in FS
LISTED = [x for x in LS if x.endswith("店")]

def store(p, u):
    L = lines(u)
    o = {"src": u, "price_src": PR, "trial_src": PR}
    idx = [i for i, l in enumerate(L) if l == "営業時間"]
    i = idx[-1]  # 2回目のブロック
    o["name"] = L[i - 1] if L[i - 1].endswith("店") else L[idx[0] - 1]
    o["hours"] = L[i + 1]
    a = L.index("住所", i); c = L.index("アクセス", a)
    o["address"] = " ".join(x for x in L[a + 1:c] if not x.startswith("〒"))
    e = L.index("店舗一覧へ戻る >>", c)
    o["access"] = "／".join(L[c + 1:e])
    first = "／".join(L[L.index("アクセス", idx[0]) + 1:L.index("店舗一覧へ戻る >>")])
    if first != o["access"]: o["access_memo"] = f"店舗ページに同じ店舗情報が2回あり、1回目のアクセスは「{first}」（2回目の表記を採った）"
    o["closed"] = None
    if o["name"] not in LISTED: o["name_memo"] = "店舗一覧（/studios）に同じ店名が見つからない"
    o["plans"] = PLANS
    o["fee"] = {"text": "入会金はずっと無料！（料金ページ・ダイエットコース）", "prices": [0]}
    o["trial"] = {"text": "初めて来るお客様はカウンセリングと20分の体験レッスンを無料（体験レッスン 通常価格 5,500円（税込）→0円。ウェア・シューズレンタル無料）", "prices": [5500, 0], "src": PR}
    o["payment"] = None
    o["rental"] = {"text": "ソックス・シューズ・タオルは一式無料レンタル（よくある質問。ウエア上下は最初にご持参いただいたものをお預かり）。体験はウェア・シューズレンタル無料（料金ページ）",
                   "items": {"シューズ": "無料", "タオル": "無料"}, "src": FAQ}
    return o

out = {"brand": "1to1", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(p, u)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/1to1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o.get("access_memo", ""), o.get("name_memo", ""))
