#!/usr/bin/env python3
"""WORKOUTHOLIC（/gyms/workoutholic/*）の公式照合。
公式：workoutholic.tokyo（店舗 /locations/<店>/・料金 /price/・FAQ /faq/）
規約：利用規約ページなし・プライバシーポリシーに取得禁止の記載なし、robots.txt は全許可（2026-12-25 確認）
使い方：python3 scripts/verify/workoutholic.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://workoutholic.tokyo"; PR = f"{B}/price/"; FAQ = f"{B}/faq/"
W = Writer("workoutholic", DATE); K = "①広告リンクあり"
MAP = {"tamachi": "mita", "shimokitazawa": "shimokitazawa", "yokohama": "yokohama"}
off = {}
for ours, u in MAP.items():
    s = " | ".join(l for l in text(open(os.path.join(SRC, "pages", u + ".html"), encoding="utf-8").read()).split("\n") if l.strip())
    m = re.search(r"\| 営業時間 \| (\S+) \| (\S+) \| 電話番号 \| ([\d\-]+) \| 住所 \| 〒[\d\-]+ (.+?) \| 最寄り駅 \| (.+?) \| \S+エリアからのアクセス", s)
    st = [(a, b) for _, a, _, b in re.findall(r"(\S+) \| (\S+駅) \| (\S+) \| 徒歩 \| (\d+) \| 分", m.group(5))]
    off[ours] = {"url": f"{B}/locations/{u}/", "name": re.search(r"WORKOUTHOLIC (\S+店)", s).group(1), "hours": m.group(1), "closed": m.group(2), "tel": m.group(3), "address": m.group(4),
                 "stations": sorted(set(st))}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/workoutholic.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PL = {("定額", 4): 30000, ("定額", 8): 52000, ("回数券", 8): 72000, ("回数券", 16): 136000}
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/workoutholic/"): continue
    nm = v.get("name", ""); o = off.get(path.split("/")[-1])
    if not o: W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/locations/"); summary[path] = "照合できない"; continue
    src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if nm == o["name"] else "不一致", src)
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if norm(v.get("address", "")) == norm(o["address"]) else "不一致", src)
    op = access_parts("\n".join(f"{a}から徒歩{b}分" for a, b in o["stations"])); ou = access_parts(v.get("access", ""))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    j = "照合できない" if not ou else ("公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致"))
    W.add(path, nm, K, "アクセス", v.get("access", ""), "・".join(f"{a}から徒歩{b}分" for a, b in o["stations"]), j, src)
    vt = [int(x.split(":")[0]) for x in re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", ""))]; ot = [int(x.split(":")[0]) for x in re.findall(r"\d{1,2}:\d{2}", o["hours"])]
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・{o["closed"]}', "一致" if vt == ot and "無休" in v.get("openingHours", "") else "不一致", src)
    for p in v.get("pricePlans") or []:
        kind = "回数券" if "回数券" in p["name"] else "定額"; n = int(p.get("sessionCount") or 0); ours = f'{p["name"]}：{p["price"]:,}円・{n}回・{p.get("minutes")}分'
        x = PL.get((kind, n))
        if x: W.add(path, nm, K, "料金プラン", ours, f"60分 {kind}{n}回 {x:,}円（税込）", "一致" if p["price"] == x else "不一致", PR)
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PR, "公式の60分回数券は8回・16回のみ")
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "30分パーソナル 月4回13,200円・月8回26,400円・通い放題（1〜2ヶ月目33,000円/月・3ヶ月目から29,700円/月）／ペアパーソナル（1人あたり半額）／ストレッチ 月2回13,200円・月4回26,400円（いずれも税込）", "不一致", PR, "公式にあり当サイトに無いプラン")
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "22,000円（当日入会で0円）", "一致" if fees == [22000] else "不一致", PR)
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円', "60分体験5,500円・30分体験2,200円（当日入会で0円）", "不一致", PR, "0円は当日入会が条件")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    extra = [x for x in pms if x not in ("VISA", "JCB", "American Express", "Mastercard")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード（VISA・Mastercard・AMEX・JCB）のみ。その他は要相談", "一致" if not extra else "不一致", FAQ, ("公式に記載の無い支払い方法：" + "・".join(extra)) if extra else "")
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア・シューズ・タオルは無料（30分通い放題のみウェア・タオル1回300円）", "一致" if val == "無料" else "不一致", src)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src)
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/workoutholic.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] != "特徴タグ"))
