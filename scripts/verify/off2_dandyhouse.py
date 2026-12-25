#!/usr/bin/env python3
"""ダンディハウス PERSONAL GYM 区分②（銀座・新宿・梅田）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：dandy-house-dc.jp
・店ごとの値：/salon/（店ごとに 住所／最寄り駅／TEL／営業時間／アクセス）。定休日の記載なし
・料金：/price/ ダイエットコース（スピーディー・エクセレント・インテリジェンスプラス）と部分集中コース（ワークアウトを含む3コース）。1回の時間の記載なし
  シャープフェイス（フェイシャルのみ・ワークアウトなし）とプラチナエイジングコース（1回26,400円〜・内容はヒアリングで提案）はパーソナルトレーニングの料金として扱わない
・入会金：/price/「入会金 お一人様 33,000円（税込み）」
・体験：/campaign/「ダイエットコース 初回体験特別価格 5,500円(税込み)」（体験申込フォームの選択肢は使わない）
・支払い方法・レンタル：公式に記載なし
使い方：python3 scripts/verify/off2_dandyhouse.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.dandy-house-dc.jp"; SAL = f"{B}/salon/"; PR = f"{B}/price/"; CP = f"{B}/campaign/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u): return " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
sal, pr, cp = page(SAL), page(PR), page(CP)
PL = []
for nm, price, cnt, per, wk, mo in re.findall(r"ダイエットコース(?:\+特別ワークアウト)? \| (スピーディー|エクセレント|インテリジェンスプラス) \| 入会金 \| お一人様 \| 33,000 \| 円 \| （税込み） \| ＋ \| ([\d,]+) \| 円 \| （税込み） \| / \| 計 \| (\d+) \| 回 \| 1 \| 回あたり / \| ([\d,]+) \| 円\(税込み\) \| 週 \| (\d) \| 回 / \| (\d) \| ヶ月", pr):
    head = "ダイエットコース+特別ワークアウト" if nm == "インテリジェンスプラス" else "ダイエットコース"
    PL.append({"label": f"{head} {nm} {price}円（税込み）／計{cnt}回・週{wk}回・{mo}ヶ月（1回あたり{per}円）", "count": int(cnt), "minutes": None, "price": int(price.replace(",", ""))})
assert len(PL) == 3, PL
for nm, price, menu in re.findall(r"(大胸筋 \| 引き締めコース|シックスパック \| コース|逆三角形 \| ボディコース) \| ([\d,]+) \| 円 \| （税込み） \| (ワークアウト \| ＋ \| .+? \| ＋ \| ファットバーン)", pr):
    PL.append({"label": f"部分集中コース {nm.replace(' | ', '')} {price}円（税込み）（{menu.replace(' | ', '')}）", "count": None, "minutes": None, "price": int(price.replace(",", ""))})
assert len(PL) == 6, PL
assert "入会金 | お一人様 | 33,000 | 円 | （税込み）" in pr
assert "ダイエットコース | 初回体験特別価格 | 5,500 | 円 | (税込み)" in cp
out = {"brand": "dandyhouse", "checked": "2026-12-25", "list_url": SAL, "common": {
    "price_src": PR, "plans": PL,
    "fee": {"text": "入会金 お一人様 33,000円（税込み）", "prices": [33000]},
    "trial": {"text": "ダイエットコース 初回体験特別価格 5,500円（税込み）", "prices": [5500], "src": CP}, "trial_src": CP,
    "payment": None, "rental": None}, "stores": {}}
NAME = {"ginza": "銀座店", "shinjuku": "新宿店", "umeda": "梅田店"}
blocks = re.split(r" \| (?=(?:銀座店|新宿店|梅田店) \| 住所 \|)", sal)
for k, nm in NAME.items():
    b = [x for x in blocks if x.startswith(nm + " | 住所 |")]; assert len(b) == 1, nm; b = b[0]
    m = re.match(re.escape(nm) + r" \| 住所 \| (.+?) \| 最寄り駅 \| (.+?) \| TEL \| (.+?) \| 営業時間 \| (.+?) \| この店舗で体験申込 \| アクセス \| (.+?)(?: \| メンズダイエットなら.*)?$", b)
    addr, st, tel, hrs, acc = m.groups()
    out["stores"][f"/gyms/dandyhouse/{k}"] = {"src": SAL, "name": nm, "address": addr, "access": "最寄り駅：" + st.replace(" | ", "／") + "／アクセス：" + acc.replace(" | ", ""),
        "hours": hrs.replace(" | ", "／"), "closed": None, "tel": tel}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/dandyhouse.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p, o)
for q in PL: print(q)
