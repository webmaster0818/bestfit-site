#!/usr/bin/env python3
"""GYM CUBE（/gyms/gymcube/*）の公式照合。
公式：gym-cube.com（店舗 /gym・料金 /price（月額プランは画像 price/202606/price.webp を目視）・特商法 /tokutei・利用規約 /kiyaku）
規約：利用規約に取得禁止の記載なし、robots.txt なし（404）（2026-12-25 確認）
店舗ごとの個別ページは無く、/gym の一覧から取得（2026-12-25 の取得内容を下の OFF に転記）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
DATE = "2026-12-25"; B = "https://gym-cube.com"; G = f"{B}/gym"; PR = f"{B}/price"; TK = f"{B}/tokutei"
W = Writer("gymcube", DATE); K = "①広告リンクあり"
OFF = {
 "gotanda": {"name": "五反田店", "address": "東京都品川区東五反田5-28-11 クレール五反田", "access": "五反田駅東口より徒歩2分"},
 "roppongi": {"name": "六本木店", "address": "東京都港区六本木7丁目18-5ソフィア六本木", "access": "六本木駅2番出口より徒歩2分"},
 "omotesando": {"name": "表参道店", "address": "東京都港区北青山3丁目12-7", "access": "表参道駅B3出口より徒歩4分", "memo": "公式の一覧の見出しは「南青山5-4-44」、郵便番号つきの住所は「北青山3丁目12-7」で、公式内で記載が分かれている"},
}
HOURS = "10:00 – 22:00（最終受付21:00）"
PLANS = {2: 17600, 4: 30800, 8: 52800, 12: 66000}
json.dump({"stores": OFF, "hours": HOURS, "plans_60min_taxin": PLANS, "fee": "22,000円（当日入会で0円の特典は「2026年7月31日まで」と記載）", "trial": "体験レッスン+カウンセリング(60分) 5,500円",
           "payment": "クレジットカード（VISA/MasterCard/JCB/AmericanExpress）・銀行振込", "rental": "ウェア・タオル・お水は無料貸し出し。シャワーなし"},
          open(os.path.join(ROOT, "docs/verify-2026/official/gymcube.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/gymcube/"): continue
    nm = v.get("name", ""); o = OFF.get(path.split("/")[-1])
    if not o: W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", G); summary[path] = "照合できない"; continue
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if nm == o["name"] else "不一致", G)
    core = addr_core(v.get("address", "")) == addr_core(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if core else "不一致", G, ("番地まで一致。部屋番号は公式に記載なし" if core else "") + ("。" + o["memo"] if o.get("memo") else ""))
    op = access_parts(re.sub(r"(\S+駅)\S*?より徒歩", r"\1から徒歩", o["access"]))
    ou = access_parts(v.get("access", ""))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    j = "照合できない" if not ou or not op else ("公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致"))
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, G, "公式は出口からの分数を1つだけ記載。路線別の分数は公式に記載なし")
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), HOURS + "・定休日は記載なし", "不一致", G, "当サイトは7:00〜23:00、公式は10:00〜22:00")
    for p in v.get("pricePlans") or []:
        n = int(p.get("sessionCount") or 0); ours = f'{p["name"]}：{p["price"]:,}円・{n}回・{p.get("minutes")}分'
        if n in PLANS: W.add(path, nm, K, "料金プラン", ours, f"月額{n}回 60分 {PLANS[n]:,}円（税込）", "一致" if p["price"] == PLANS[n] and p.get("minutes") == 60 else "不一致", PR, "公式は料金表が画像（目視で確認）。同ページの本文には「1セッションは45分」との記載もある")
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PR)
    W.add(path, nm, K, "入会金", "記載なし", "22,000円。当日入会で0円の特典は「2026年7月31日まで」と記載（期限切れの表示のまま）", "不一致", PR, "当サイトに入会金の記載なし（公式にはあり）。旧版の「55,000円→」はHTMLコメント内で画面に出ないため外した（12/25）")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円', "体験レッスン+カウンセリング(60分) 5,500円", "一致" if str(v.get("trialPlan1Price")) == "5500" else "不一致", PR)
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    extra = [x for x in pms if x not in ("VISA", "JCB", "American Express", "Mastercard", "銀行振込")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード（VISA/MasterCard/JCB/AmericanExpress）・銀行振込", "一致" if not extra else "不一致", TK, ("公式に記載の無い支払い方法：" + "・".join(extra)) if extra else "")
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        if it in ("ウェア", "タオル"): W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア・タオル・お水は無料貸し出し", "一致" if val == "無料" else "不一致", G, "公式内で記載が分かれる：/gym は「ウェア、タオル、お水は無料貸し出し」、/price は「レンタルウエア ※別途オプション」「動きやすい服装＆タオルをお持ちください」")
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "シューズの貸し出しは記載なし（トレーニングシューズ持参か裸足）", "公式に記載なし", PR)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", G)
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/gymcube.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] != "特徴タグ"))
