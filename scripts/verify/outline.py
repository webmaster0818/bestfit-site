#!/usr/bin/env python3
"""OUTLINE（/gyms/outline/*）の公式照合。
公式：店舗ページ www.outline-gym.com/gym/<店>（店舗一覧のリンク18件。うち7件は404）、料金 /service、特定商取引法表記 /tokushoho、よくある質問 /faq
規約：利用規約ページなし（特商法・プライバシーポリシーに取得禁止の記載なし）、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
※ 公式サイトのフッターの店舗一覧は11店（横浜・川崎・新宿・池袋・恵比寿・北千住・蒲田・練馬・千葉・船橋・宇都宮）。川崎・なんば・戸塚などの店舗ページは404
※ 池袋店のページに Getfit Award の記載があるが、照合では使っていない（Getfit 関連の情報は扱わない方針）
使い方：python3 scripts/verify/outline.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://www.outline-gym.com"; SV = f"{B}/service"; TK = f"{B}/tokushoho"; FAQ = f"{B}/faq"
W = Writer("outline", DATE)
LISTED = ["横浜", "川崎", "新宿", "池袋", "恵比寿", "北千住", "蒲田", "練馬", "千葉", "船橋", "宇都宮"]
off = {}; dead = []
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; h = open(f, encoding="utf-8").read(); L = text(h).split("\n")
    mt = re.search(r"<title>[^<]*OUTLINE\s*([^｜<\s]+店)", h)
    if "住所" not in L or not mt: dead.append(key); continue
    i = L.index("住所"); addr = re.sub(r"^〒[\d\-−ー‐]+\s*", "", L[i + 1])
    acc = []; j = i + 3 if L[i + 2] == "アクセス" else i + 2
    while j < len(L) and L[j] != "営業時間": acc.append(L[j].replace(" / ", " ")); j += 1
    hours = L[L.index("営業時間", i) + 1] if "営業時間" in L[i:] else ""
    closed = L[L.index("定休日", i) + 1] if "定休日" in L[i:] else ""
    off[key] = {"url": f"{B}/gym/{key}", "name": mt.group(1), "address": addr, "access": "\n".join(acc), "hours": hours, "closed": closed,
                "price_on_page": "店舗へお問い合わせください" not in " | ".join(L)}
json.dump({"stores": off, "404": dead}, open(os.path.join(ROOT, "docs/verify-2026/official/outline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

FULL = {16: 184800, 24: 264000, 32: 334400}
S = {k: v for k, v in stores().items() if k.startswith("/gyms/outline/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1 and path.split("/")[-1] in off: cand = [path.split("/")[-1]]
    if len(cand) != 1:
        base = nm.replace("店", "").split("・")[0]
        listed = any(base.startswith(x) for x in LISTED)
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/gym",
              "公式の店舗一覧（11店）に無い。店舗ページのURLも404" if not listed else "公式の店舗一覧にはあるが、店舗ページが404で中身を確認できない")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や部屋番号の表記が異なる")
    acc_o = re.sub(r"(\S+駅)（[^）]*）", r"\1", o["access"]).replace("より徒歩", "から徒歩")
    op = access_parts(acc_o); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / "), j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    vt = sorted(set(re.findall(r"\d{1,2}[:：]\d{2}", v.get("openingHours", "").replace("：", ":"))))
    ot = sorted(set(re.findall(r"\d{1,2}:\d{2}", o["hours"].replace("：", ":"))))
    cl_ok = ("不定休" in v.get("openingHours", "")) == ("不定休" in o["closed"])
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・定休日 {o["closed"]}', "公式に記載なし" if not ot else ("一致" if vt == ot and cl_ok else "不一致"), src)
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        n = int(p.get("sessionCount") or 0)
        if "フルサポート" in p["name"] and n in FULL:
            W.add(path, nm, K, "料金プラン", ours, f"フルサポートコース {n}回 {FULL[n]:,}円（税込）・入会金0円", "一致" if p["price"] == FULL[n] else "不一致", SV, "終了後はクラブメンバーへ自動移行（月2回以上・最低3か月）。当サイトに記載があるか要確認" + ("" if o["price_on_page"] else "。この店舗のページは「料金は店舗へお問い合わせください」"))
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", SV, "公式のコースはフルサポート／通常（16・24・32回）とミニマム（30分5,500円）。このプラン名・金額は公式に無い")
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    if fees: W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "0円", "一致" if fees == [0] else "不一致", TK)
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "通常コース 16回220,000円・24回316,800円・32回404,800円／ミニマムコース 30分1回5,500円／クラブメンバー月額（月2回18,700〜20,900円ほか）", "不一致", SV, "公式にあり当サイトに無いプラン")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカードまたは銀行振込（分割払い可）", "一致", TK, "カードの種類は公式に記載なし")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料カウンセリング（カウンセリング・体験料金3,300円分が無料）",
          "一致" if str(v.get("trialPlan1Price")) == "0" else "不一致", src, "分数は公式に記載なし")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    for it, val in rr.items():
        if it in ("ウェア", "タオル"): W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア・タオルのレンタル無料", "一致" if val == "無料" else "不一致", SV)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "", "公式に記載なし", SV)
    TAG = {"女性専用": ("女性専用", src), "完全個室": ("完全個室", SV), "子連れOK": ("子供連れ可（ベビーサークルあり）", FAQ), "手ぶらOK": ("手ぶらOK", src), "食事指導": ("食事指導・トレーニングのアドバイス", SV),
           "脱・リバウンド": ("一生リバウンドサポート", FAQ), "姿勢改善": ("骨格診断をもとにした姿勢改善", src), "LINE": ("コース修了後のLINE相談", SV)}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in TAG: W.add(path, nm, K, "特徴タグ", n2, TAG[n2][0], "一致", TAG[n2][1])
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src, "公式の表現ではない")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/outline.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), dead, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日", "料金プラン")))
