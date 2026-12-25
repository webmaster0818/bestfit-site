#!/usr/bin/env python3
"""ピラティス＆ジム1to1（/gyms/1to1/*）の公式照合。
公式：azure-collaboration.co.jp（運営 株式会社アジュールコラボレーション。店舗 /studios/<店>・料金 /price・FAQ /faq）
規約：利用規約ページなし・プライバシーポリシーに取得禁止の記載なし、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
2026-12-25 に取得した公式の値を OFF に転記。出力 docs/verify-2026/results/1to1.csv
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
DATE = "2026-12-25"; B = "https://azure-collaboration.co.jp"; PR = f"{B}/price"; FAQ = f"{B}/faq"
W = Writer("1to1", DATE); K = "①広告リンクあり"
OFF = {"ebisu": {"address": "東京都渋谷区恵比寿4-7", "access": "JR恵比寿駅東口より徒歩2分／東京メトロ日比谷線 恵比寿駅より徒歩5分", "acc": [("恵比寿", 2), ("恵比寿", 5)]},
       "ikebukuro": {"address": "東京都豊島区池袋2-51-16 双葉ビル702", "access": "JR山手線 埼京線 宇都宮線 湘南新宿ライン池袋駅 北口から徒歩4分", "acc": [("池袋", 4)]},
       "kokura": {"address": "福岡県北九州市小倉北区京町１丁目5番7号 小林ビル402 Bフロア", "access": "JR日豊本線西小倉駅から徒歩8分／JR鹿児島本線小倉駅から徒歩4分", "acc": [("西小倉", 8), ("小倉", 4)]}}
HOURS = "7時00分～23時00分"
PLANS = {"2カ月ダイエットコース": (179685, "ダイエットコース 2ヶ月で179,685円（税込）。60分×16回＋体験当日入会で2回追加（全18回の場合の金額と記載）"),
         "60分コース": (9900, "単発/都度払い 60分コース 9,900円（トレーニング50分）"), "40分コース": (6600, "単発/都度払い 40分コース 6,600円（トレーニング30分）")}
json.dump({"stores": OFF, "hours": HOURS, "plans": {k: v[0] for k, v in PLANS.items()}}, open(os.path.join(ROOT, "docs/verify-2026/official/1to1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/1to1/"): continue
    nm = v.get("name", ""); k = path.split("/")[-1]; o = OFF[k]; src = f"{B}/studios/{k}"
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "公式は「恵比寿4-7」まで（4-6-2ではない）" if k == "ebisu" else "")
    ou = access_parts(v.get("access", ""))
    ok = all(any(a == x and b == y for x, y in o["acc"]) for a, b in ou) and ou
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "一致" if ok else "不一致", src)
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), HOURS + "（曜日別・定休日の記載なし）", "不一致", src, "当サイトは土日祝8:00〜22:00。公式は曜日を分けずに7:00〜23:00")
    for p in v.get("pricePlans") or []:
        x = PLANS.get(p["name"]); ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分'
        if x: W.add(path, nm, K, "料金プラン", ours, x[1], "一致" if p["price"] == x[0] else "不一致", PR)
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PR)
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "80分コース 13,200円（トレーニング50分＋ストレッチ&整体20分）", "不一致", PR)
    W.add(path, nm, K, "入会金", "0円", "入会金はずっと無料", "一致", PR)
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円', "カウンセリング＋20分体験レッスン 無料（通常5,500円）", "一致" if str(v.get("trialPlan1Price")) == "0" else "不一致", PR)
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        W.add(path, nm, K, "レンタル", f"{it}:{val}", "ソックス・シューズ・タオルは一式無料レンタル（体験はウェア・シューズ無料）", "一致" if val == "無料" else "不一致", FAQ)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/1to1.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] != "特徴タグ"))
