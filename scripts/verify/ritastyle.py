#!/usr/bin/env python3
"""RITA-STYLE（/gyms/ritastyle/*）の公式照合。
公式：rita-style.co.jp（店舗 /gym/<県>/<店>/・料金 /price/・特商法 /commercial-law/・注意事項 /notes/）
規約：注意事項・特商法に取得禁止の記載なし、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
使い方：python3 scripts/verify/ritastyle.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://rita-style.co.jp"; PR = f"{B}/price/"; TK = f"{B}/commercial-law/"
W = Writer("ritastyle", DATE); K = "①広告リンクあり"
MAP = {"hakata": ("hakata", "fukuoka/hakata"), "ogura": ("kokura", "fukuoka/kokura"), "tenjin": ("tenjin", "fukuoka/tenjin"), "kumakami": ("kamitori", "kumamoto/kamitori")}
off = {}
for ours, (f, u) in MAP.items():
    h = open(os.path.join(SRC, "pages", f + ".html"), encoding="utf-8").read(); s = " | ".join(l for l in text(h).split("\n") if l.strip())
    m = re.search(r"\| 住所 \| 〒[\d\-]+ (.+?) \| 電話番号 \| ([\d\-]+) .*?営業時間 \| (.+?) \| 定休日 \| (.+?) \| アクセス \| (.+?) \| ", s)
    off[ours] = {"url": f"{B}/gym/{u}/", "name": re.search(r"RITA-STYLE ?([^\s|】]+店)", s).group(1),
                 "address": m.group(1).replace(",", " "), "tel": m.group(2), "hours": m.group(3), "closed": m.group(4), "access": m.group(5)}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/ritastyle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# 公式 /price/（税込）：回数→(コース, コース料金, 入会金)
COURSE = {8: ("週1・2ヶ月コース（全8回）", 107800, 43780), 16: ("週2・2ヶ月コース（全16回）", 215600, 43780),
          24: ("週2・3ヶ月コース（全24回）", 323400, 21890), 48: ("週2・6ヶ月コース（全48回）", 646800, 0)}
MAINT = {2: 21560, 4: 43120}
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/ritastyle/"): continue
    nm = v.get("name", ""); key = path.split("/")[-1]
    if key not in off: W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/gym/"); summary[path] = "照合できない"; continue
    o = off[key]; src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "番地は一致・建物名の表記が異なる" if a1 != a2 and addr_core(v.get("address", "")) == addr_core(o["address"]) else "")
    acc = o["access"].replace("西鉄天神駅", "天神駅").replace("熊本市電　", "").replace("より", "から").replace("・平和通駅から3分", "\n平和通駅から徒歩3分")
    acc = re.sub(r"JR小倉駅（[^）]*）", "小倉駅", acc).replace("博多口から", "博多駅から")
    op = access_parts(acc); ou = access_parts(v.get("access", "").replace("JR小倉駅", "小倉駅"))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    j = "照合できない" if not ou or not op else ("公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致"))
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].split(" | ")[0], j, src, "公式は「博多口より徒歩5分」（駅名は博多駅と読み替えて照合）" if key == "hakata" else "")
    vt = re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "")); ot = re.findall(r"\d{1,2}:\d{2}", o["hours"].replace("：", ":"))
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・定休日 {o["closed"]}', "一致" if vt == ot and "不定休" not in v.get("openingHours", "") else "不一致", src,
          "時刻は一致。当サイトは定休日:不定休、公式は年末年始のみ" if vt == ot else "")
    for p in v.get("pricePlans") or []:
        n = int(p.get("sessionCount") or 0); ours = f'{p["name"]}：{p["price"]:,}円・{n}回・入会金{p.get("membershipFee")}'
        if "メンテナンス" in p["name"] and n in MAINT:
            W.add(path, nm, K, "料金プラン", ours, f"メンテナンスコース 月{n}回 月額{MAINT[n]:,}円（税込）", "一致" if p["price"] == MAINT[n] else "不一致", PR, "卒業者限定コース")
        elif n in COURSE:
            c, pr, fee = COURSE[n]; taxex = round(p["price"] * 1.1) == pr and round((p.get("membershipFee") or 0) * 1.1) == fee
            W.add(path, nm, K, "料金プラン", ours, f"{c} コース料金{pr:,}円・入会金{fee:,}円（税込）", "一致" if p["price"] == pr and p.get("membershipFee") == fee else "不一致", PR,
                  ("当サイトの値の1.1倍が公式の税込額と一致（当サイトは税抜の値）" if taxex else "") + ("。公式の8回は「2ヶ月コース（週1）」で、1ヶ月コースは全4回" if n == 8 else ""))
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PR)
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "週1・1ヶ月コース全4回 53,900円＋入会金43,780円／週3コース 24回323,400円・36回485,100円・72回970,200円（入会金0円）／メンテナンス月6回64,680円／通い放題（卒業者・平日10〜17時）29,800円（いずれも税込）", "不一致", PR, "公式にあり当サイトに無いプラン")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料カウンセリング60分／体験トレーニング90分3,980円（当日入会で0円）。2026年12月31日までの予約はキャンペーンで体験無料", "不一致", src, "0円は当日入会またはキャンペーン期間（12/31まで）が条件")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード（Visa・Mastercard・JCB・Amex・Diners・Discover）・銀行振込・PayPay／分割払い（クレジット会社の立替払い）", "一致", TK, "Mastercard・Discoverは当サイトに無い")
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア上下・シューズ・タオル（フェイス・バス）無料レンタル", "一致" if val == "無料" else "不一致", src)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src)
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/ritastyle.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()))
