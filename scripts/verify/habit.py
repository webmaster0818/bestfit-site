#!/usr/bin/env python3
"""HABIT（/gyms/habit/*）の公式照合。
公式：habit-training.com（店舗 /studio/<店>/・料金 /price・特商法 /tokushoho・会員規約 /kiyaku）
規約：会員規約に取得禁止の記載なし、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
使い方：python3 scripts/verify/habit.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://habit-training.com"; PR = f"{B}/price"; TK = f"{B}/tokushoho"
W = Writer("habit", DATE); K = "①広告リンクあり"
MAP = {"ebisu": "ebisu", "nakameguro": "nakameguro", "shirokane": "shirokanetakanawa", "ikejiri": "ikejiriohashi", "uehara": "yoyogiuehara"}
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; s = " | ".join(l for l in text(open(f, encoding="utf-8").read()).split("\n") if l.strip())
    m = re.search(r"\| 住所 \| 〒[\d\-]+ (.+?) \| TEL \| ([\d\-]+) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 最寄駅 \| (.+?) \| WEB予約", s)
    if not m: continue
    plans = {}
    for n, p in re.findall(r"集中ダイエットコース \((\d+)回\) \|.*?\| ([\d,]+) \| \(税込\)", s): plans[f"集中{n}回"] = int(p.replace(",", ""))
    t = re.search(r"定額コース \| 個人 \| ペアトレ \| (.+?) \| 【回数券4回】 \| ([\d,]+)円", s)
    if t:
        cells = t.group(1).split(" | ")
        for i in range(0, len(cells) - 3, 4):
            n = re.search(r"月(\d)", cells[i]).group(1)
            plans[f"月{n}"] = int(re.sub(r"\D", "", cells[i + 1])); plans[f"ペア月{n}"] = int(re.sub(r"\D", "", cells[i + 3]))
        plans["回数券4回"] = int(t.group(2).replace(",", ""))
    off[key] = {"url": f"{B}/studio/{key}/", "address": m.group(1), "tel": m.group(2), "hours": m.group(3), "closed": m.group(4), "access": m.group(5), "plans": plans}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/habit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/habit/"): continue
    nm = v.get("name", ""); key = MAP.get(path.split("/")[-1])
    if key not in off:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/studio/"); summary[path] = "照合できない"; continue
    o = off[key]; src = o["url"]
    same_core = addr_core(v.get("address", "")) == addr_core(o["address"])
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "番地は一致・建物名の表記が異なる" if a1 != a2 and same_core else "")
    acc = re.sub(r"[｢「](\S+?駅)[｣」]徒歩(\d+)分", r" \1から徒歩\2分", o["access"].replace(" | ", "\n"))
    op = access_parts(acc); ou = access_parts(v.get("access", ""))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    j = "照合できない" if not ou or not op else ("公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致"))
    extra = [a for a, b in ou if not any(a == x for x, _ in op)]
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace(" | ", " / "), j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    oh = o["hours"].replace(" | ", " ").replace("　", " ")
    vt = re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "")); ot = re.findall(r"\d{1,2}:\d{2}", oh)
    memo = []
    if vt != ot: memo.append("日曜・祝日の終了時刻が異なる" if vt[:3] == ot[:3] else "時刻が異なる")
    if "木曜" in v.get("openingHours", ""): memo.append("当サイトは定休日:木曜日。公式の定休日は年末年始のみ")
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{oh}・定休日 {o["closed"]}', "一致" if not memo else "不一致", src, "。".join(memo))
    P = o["plans"]
    for p in v.get("pricePlans") or []:
        n = p["name"]; ours = f'{n}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分'
        k2 = ("ペア" if "ペア" in n else "") + (f'月{p.get("sessionCount")}' if "月" in n else f'集中{p.get("sessionCount")}回')
        if k2 in P:
            ok = P[k2] == p["price"]
            W.add(path, nm, K, "料金プラン", ours, f"{k2} {P[k2]:,}円（税込）", "一致" if ok else "不一致", src, "" if ok else ("当サイトの値は公式の半額" if P[k2] == p["price"] * 2 else ""))
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", src, "公式の集中ダイエットコースは10・16・32回")
    have = {("ペア" if "ペア" in p["name"] else "") + (f'月{p.get("sessionCount")}' if "月" in p["name"] else f'集中{p.get("sessionCount")}回') for p in v.get("pricePlans") or []}
    miss = [f"{k2} {x:,}円" for k2, x in P.items() if k2 not in have]
    if miss: W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "・".join(miss), "不一致", src, "公式にあり当サイトに無いプラン（税込）")
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "通常30,000円（税込）。体験当日入会で0円", "不一致", PR, "0円は体験当日入会が条件")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "体験料3,000円（税込）。体験当日入会で0円・所要約60分", "不一致", src, "0円は体験当日入会が条件")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード（Visa・Mastercard・Amex・JCB・Diners・Discover・UnionPay）・電子マネー・QRコード決済（PayPayほか）。2026年4月1日から現金不可。月会費は口座自動引き落とし", "一致", TK, "当サイトの記載はすべて公式にあるが、Mastercard・電子マネー等が当サイトに無い")
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア上下・靴下・シューズ・タオル すべて無料", "一致" if val == "無料" else "不一致", src)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src)
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/habit.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, {k: o["plans"] for k, o in off.items() if k in MAP.values()}, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows))
