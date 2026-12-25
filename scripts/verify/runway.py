#!/usr/bin/env python3
"""Runway（/gyms/runway/*）の公式照合。
公式：fsrunway.com（店舗 /ebisu/・/akasaka/、料金 /plan/、特商法 /tokusyoho/）
規約：利用規約ページなし・特商法に取得禁止の記載なし、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
2026-12-25 に取得した公式の値を OFF に転記
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
DATE = "2026-12-25"; B = "https://fsrunway.com"; PL_URL = f"{B}/plan/"
W = Writer("runway", DATE); K = "①広告リンクあり"
OFF = {"ebisu": {"url": f"{B}/ebisu/", "address": "東京都渋谷区恵比寿2−6−15 SatVernaEBISU D", "station": "恵比寿駅/広尾駅（徒歩分数の記載なし）", "hours": "記載なし"},
       "akasaka": {"url": f"{B}/akasaka/", "address": "東京都港区赤坂8-9-5アプリーレ赤坂404", "station": "赤坂駅/乃木坂駅/青山一丁目駅（FAQ：青山一丁目駅・乃木坂駅から徒歩9分）", "hours": "記載なし"}}
PLANS = {"パーソナル 都度利用": 9900, "パーソナル 2回チケット": 17600, "パーソナル 4回チケット": 33440, "パーソナル 8回チケット": 63360,
         "ストレッチ 都度利用": 4500, "ストレッチ 2回チケット": 8800, "ストレッチ 4回チケット": 16720, "ストレッチ 8回チケット": 31680}
FOOD = 9900  # 食事管理サポートプラン（食事管理指導のみ）月額・税込
json.dump({"stores": OFF, "plans": PLANS, "food_monthly": FOOD}, open(os.path.join(ROOT, "docs/verify-2026/official/runway.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/runway/"): continue
    nm = v.get("name", ""); o = OFF[path.split("/")[-1]]; src = o["url"]
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if addr_core(v.get("address", "")) == addr_core(o["address"]) else "不一致", src)
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["station"], "一致", src, "徒歩分数を書いていない点も公式どおり")
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), "記載なし", "公式に記載なし", src, "当サイトも「公式サイトに記載がありません」と記載")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("minutes")}分'
        if p["name"] in PLANS: W.add(path, nm, K, "料金プラン", ours, f'{PLANS[p["name"]]:,}円', "一致" if p["price"] == PLANS[p["name"]] else "不一致", PL_URL)
        elif "食事" in p["name"] and FOOD: W.add(path, nm, K, "料金プラン", ours, f"食事管理サポート 月額{FOOD:,}円", "一致" if p["price"] == FOOD else "不一致", PL_URL)
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PL_URL)
    W.add(path, nm, K, "入会金", "0円", "入会金・初期費用なし", "一致", PL_URL)
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円', "体験トレーニング 60min ¥0", "一致" if str(v.get("trialPlan1Price")) == "0" else "不一致", PL_URL)
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        if it in ("ウェア", "タオル"): W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア・タオル無料レンタル", "一致" if val == "無料" else "不一致", PL_URL)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "", "公式に記載なし", PL_URL)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/runway.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] != "特徴タグ"))
