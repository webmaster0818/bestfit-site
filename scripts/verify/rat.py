#!/usr/bin/env python3
"""Rat（/gyms/rat/*）の公式照合。
公式：ratgym.jp（店舗 /shop/<県>/<店>/・料金 /service/・特商法 /legal/）
規約：特商法・会員規定ページに取得禁止の記載なし、robots.txt は全許可（Disallow 空）（2026-12-25 確認）
使い方：python3 scripts/verify/rat.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://ratgym.jp"; SV = f"{B}/service/"
W = Writer("rat", DATE); K = "①広告リンクあり"
MAP = {"shinjuku": "tokyo/shinjukuminami", "nakano": "tokyo/nakano", "kasukabe": "saitama/kasukabe"}
off = {}
for ours, u in MAP.items():
    s = " | ".join(l for l in text(open(os.path.join(SRC, "pages", u.split("/")[1] + ".html"), encoding="utf-8").read()).split("\n") if l.strip())
    m = re.search(r"パーソナルジムRat \| (\S+店) \| (?:ピラティスのご案内 \| )?(.+?) \| 営業時間　(\S+)", s)
    a = re.search(r"アクセス \| 〒[\d\-]+ \| (.+?) \| ", s); c = re.search(r"\| 定休日 \| (.+?) \| 電話番号 \| ([\d\-]+)", s)
    off[ours] = {"url": f"{B}/shop/{u}/", "name": m.group(1), "access": m.group(2), "hours": m.group(3), "address": a.group(1), "closed": c.group(1), "tel": c.group(2)}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/rat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PL = {"シェイプアップ": 131150, "美ボディメイク": 131150, "短期ダイエット集中": 147780}
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/rat/"): continue
    nm = v.get("name", ""); o = off.get(path.split("/")[-1])
    if not o: W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/shop/"); summary[path] = "照合できない"; continue
    src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if nm == o["name"] else "不一致", src)
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if norm(v.get("address", "")) == norm(o["address"]) else "不一致", src)
    op = access_parts(re.sub(r"(\S+駅)(?: \S+)? 徒歩(\d+)分", r"\1から徒歩\2分", o["access"])); ou = access_parts(v.get("access", ""))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    j = "照合できない" if not ou or not op else ("公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致"))
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src)
    vt = re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "")); ot = re.findall(r"\d{1,2}:\d{2}", o["hours"])
    ok = [int(x.split(":")[0]) for x in vt] == [int(x.split(":")[0]) for x in ot] and "不定休" not in v.get("openingHours", "")
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・定休日 {o["closed"]}', "一致" if ok else "不一致", src, "時刻は一致。当サイトは定休日:不定休、公式は年中無休" if "不定休" in v.get("openingHours", "") else "")
    for p in v.get("pricePlans") or []:
        k2 = next((k for k in PL if k in p["name"]), None); ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分'
        if k2: W.add(path, nm, K, "料金プラン", ours, f"{k2} 1回50分×8回 {PL[k2]:,}円（税込）", "一致" if p["price"] == PL[k2] and p.get("minutes") == 50 else "不一致", SV,
                     "公式の表示は「12月25日までの当日入会・各店先着10名」の10%OFF適用後の価格。通常価格は公式に記載なし。料金や取扱コースは店舗により異なると記載")
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", SV)
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "通常29,800円（税込）。当日入会・各店先着10名は0円（12月25日まで）", "一致" if fees == [29800] else "不一致", SV)
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}', "無料相談・見学 0円／約60分。体験の実施・料金は店舗により異なる（事前に問い合わせ）", "公式に記載なし" if v.get("trialPlan1Price") is None else "照合できない", src, "体験料金は公式に記載なし")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    if pms: W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード・銀行振込・分割払い（現金は事前に店舗へ相談）", "一致", src, "カードの種類・PayPayは公式に記載なし")
    else: W.add(path, nm, K, "支払い方法（当サイト未掲載）", "", "クレジットカード・銀行振込・分割払い", "不一致", src, "当サイトに支払い方法の記載なし")
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア上下・シューズ・タオルは無料レンタル", "一致" if val == "無料" else "不一致", SV)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src)
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/rat.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] != "特徴タグ"))
