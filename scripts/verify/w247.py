#!/usr/bin/env python3
"""24/7ワークアウト（/gyms/247workout/*）の公式照合。
公式：店舗ページ 247-sports.jp/workout/gym/<地方>/<県>/<店>.html（都道府県ページから97件）、料金 /workout/course/、支払い /workout/course/payment/、よくある質問 /workout/qa/
規約：/workout/terms/（閲覧・取得の禁止規定なし）、robots.txt は全て許可（2026-12-25 確認）。文章は写さず事実だけ記録する
使い方：python3 scripts/verify/w247.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://247-sports.jp"
W = Writer("247workout", DATE)
COURSE = f"{B}/workout/course/"; PAY = f"{B}/workout/course/payment/"; QA = f"{B}/workout/qa/"

urls = {os.path.basename(u.strip()): B + u.strip() for u in open(os.path.join(SRC, "stores.txt")) if u.strip()}
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    h = open(f, encoding="utf-8").read(); key = os.path.basename(f)
    m = re.search(r"<title>(.*?)｜", h, re.S); title = m.group(1).strip() if m else ""
    L = text(h).split("\n")
    acc = ""
    if title in L:
        i = L.index(title)
        for l in L[i:i + 6]:
            if "駅" in l and re.search(r"\d+分", l): acc = l; break
    def after(lbl): return L[L.index(lbl) + 1] if lbl in L else ""
    shower = "個別のシャワールームを完備" in h
    off[key] = {"url": urls.get(key, ""), "name": title, "address": after("住所"), "hours": after("対応時間"), "access": acc, "shower_faq": shower}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/247workout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

TAG_OK = {
    "完全個室": ("完全個室のマンツーマントレーニング（店舗ページ）", "店舗ページ"),
    "シャワー": ("個別のシャワールームを完備（店舗ページのよくある質問）", "店舗ページ"),
    "女性トレーナー在籍": ("女性トレーナーも在籍", QA),
    "月額制": ("固定プラン・フリープランは月額", COURSE),
    "入会金不要": ("固定・フリー・おすすめ3万円プランは入会金不要", COURSE),
    "食事指導": ("3食食べる食事コントロールのサポート（店舗ページ）", "店舗ページ"),
    "手ぶらOK": ("手ぶらで来店可（ウェア・靴下・シューズ・タオルは月8回以上のコースで無料、それ以外は有料）", QA),
}
def pm_names(v): return [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]

S = {k: v for k, v in stores().items() if k.startswith("/gyms/247workout/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/workout/gym/", "公式の店舗ページ（97件）に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる")
    op = access_parts(o["access"]); ou = access_parts(v.get("access", ""))
    if not op:
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src, "" if not o["access"] else "公式の表記から駅と分数を読み取れない")
    elif not ou:
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        # 公式は代表の1駅だけ載せている。当サイトの駅のうち公式と同じ駅の分数が一致すれば一致、同じ駅が無ければ「公式に記載なし」
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        if not same: j = "公式に記載なし"
        else: j = "一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) or any(x == s1 and mm == m2 for x, mm in same for s2, m2 in op if s2 == s1) for s1, m1 in same) else "不一致"
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, "公式は代表の1駅のみ掲載。他の駅は公式に記載なし" if len(ou) > 1 and j != "不一致" else "")
    h1, h2 = norm(v.get("openingHours", "")).replace("~", "-"), norm(o["hours"]).replace("~", "-")
    W.add(path, nm, K, "営業時間", v.get("openingHours", ""), o["hours"], "一致" if h1 == h2 or h1.startswith(h2) else "不一致", src, "公式は「対応時間」の表記" if h1 == h2 else "")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・{p.get("days")}日・入会金{p.get("membershipFee")}'
        if "固定" in p["name"] and str(p.get("sessionCount")) == "8":
            ok = p["price"] == 65120; W.add(path, nm, K, "料金プラン", ours, "固定プラン月8回 65,120円（税込）・1回50分・入会金不要（「ゴールド」の名称は公式に記載なし）", "一致" if ok else "不一致", COURSE)
        elif "フリー" in p["name"] and "一括" not in p["name"] and str(p.get("sessionCount")) == "8":
            ok = p["price"] == 71632; W.add(path, nm, K, "料金プラン", ours, "フリープラン月8回 71,632円（税込）・1回50分・入会金不要（「ゴールド」の名称は公式に記載なし）", "一致" if ok else "不一致", COURSE)
        elif "一括" in p["name"]:
            per = p["price"] / int(p.get("sessionCount") or 1)
            W.add(path, nm, K, "料金プラン", ours, "一括プラン 1回10,450円（税込）〜・1回50分", "不一致" if per < 10450 else "一致", COURSE,
                  f"当サイトの値は1回あたり{per:,.0f}円で、公式の最低額（10,450円）より安い" if per < 10450 else "")
        else:
            W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", COURSE)
    pms = pm_names(v); okp = all(x in ("VISA", "JCB", "American Express", "MasterCard", "Mastercard", "銀行振込", "口座振替") for x in pms)
    W.add(path, nm, K, "支払い方法", "・".join(pms), "月払い・一括払い。クレジットカード（VISA・JCB・MASTER・AMEX）・口座振替（分割）・銀行振込", "一致" if okp else "不一致", PAY, "当サイトに MASTER・口座振替の記載なし（あるものは全て公式どおり）")
    W.add(path, nm, K, "体験（カウンセリング）", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料カウンセリング（所要時間・体験トレーニングの時間は公式に記載なし）", "公式に記載なし", COURSE, "無料である点は公式どおり。60分・30分は公式で確認できない")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    W.add(path, nm, K, "レンタル", "・".join(f"{a}:{b}" for a, b in rr.items()), "ウェア・タオル・靴下・シューズは有料（月8回以上のコースで無料）", "不一致", QA, "当サイトは条件なしの表記（無料／レンタル不可）")
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in TAG_OK:
            ev, s2 = TAG_OK[n2]; s2 = src if s2 == "店舗ページ" else s2
            okf = o["shower_faq"] if n2 == "シャワー" else True
            W.add(path, nm, K, "特徴タグ", n2, ev if okf else "", "一致" if okf else "公式に記載なし", s2)
        else:
            W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "完全個室は公式どおり", "公式に記載なし", src, "「厳選された一流トレーナー」に当たる記載は公式で確認できない")
    W.add(path, nm, K, "紹介文（書き換えない）", (v.get("lead") or "")[:80] + "…", "", "公式に記載なし", src, "「全国のプロトレーナーの中から独自の基準で選び抜かれた精鋭」に当たる記載は公式で確認できない")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/247workout.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間")))
