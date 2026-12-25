#!/usr/bin/env python3
"""UNDEUX SUPERBODY（/gyms/undeux/*）の公式照合。
公式：スタジオページ www.diet-undeux.jp/studio/<店>/（トップのスタジオ一覧53件）。料金・設備・支払い方法は各スタジオページに掲載
規約：特定商取引法表記・プライバシーポリシーのみ（サイト閲覧・取得の禁止規定なし）、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）。文章は写さず事実だけ記録する
使い方：python3 scripts/verify/undeux.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://www.diet-undeux.jp"
W = Writer("undeux", DATE)
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; h = open(f, encoding="utf-8").read(); L = text(h).split("\n"); s = "\n".join(L)
    def after(lbl):
        idx = [i for i, l in enumerate(L) if l == lbl and i + 1 < len(L)]
        return L[idx[-1] + 1] if idx else ""
    name = after("店舗名").replace("UNDEUX SUPERBODY", "").strip()
    plans = {}
    for i, l in enumerate(L):
        m = re.match(r"月(\d+)回プラン$", l)
        if m and i + 2 < len(L):
            vals = []
            for x in L[i + 1:i + 3]:
                if x == "-": vals.append(None)
                elif re.match(r"[\d,]+円$", x): vals.append(int(x[:-1].replace(",", "")))
                else: break
            n = int(m.group(1))
            if n == 6: plans["コミット6"] = vals[0] if vals else None
            elif len(vals) == 2: plans[f"DAY{n}"], plans[f"ALL{n}"] = vals
            elif len(vals) == 1: plans[f"ALL{n}"] = vals[0]
    fac = []
    if "FACILITIES" in L:
        i = L.index("FACILITIES") + 2
        while i < len(L) and L[i] not in ("＋ もっと見る", "GALLERY"):
            if len(L[i]) < 25: fac.append(L[i])
            i += 1
    tags = []
    if "電話番号" in L:
        i = L.index("電話番号") + 2
        while i < len(L) and not L[i].startswith("※") and L[i] != "PAGETOP": tags.append(L[i]); i += 1
    off[key] = {"url": f"{B}/studio/{key}/", "name": name, "address": after("住所"), "hours": after("営業時間"), "closed": after("定休日"), "access": after("アクセス"),
                "plans": plans, "facility": fac, "tags": tags, "pay": "「クレジットカード」または「口座振替」" in s, "rental0": "レンタルシューズ、ウェア、タオル" in s or "レンタルシューズ・ウェア・タオル" in s,
                "trial0": "無料体験" in s, "female_only": "女性専用" in s}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/undeux.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def pm_names(v): return [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
S = {k: v for k, v in stores().items() if k.startswith("/gyms/undeux/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/studio/", "公式のスタジオ一覧に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる")
    op = access_parts(o["access"].replace("・", "\n")); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    oh = norm(o["hours"]); vh = norm(v.get("openingHours", ""))
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・定休日 {o["closed"]}', "一致" if oh and oh in vh and ("不定休" in vh) == ("不定休" in o["closed"]) else ("公式に記載なし" if not oh else "不一致"), src)
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分'
        n = str(p.get("sessionCount")); key = ("コミット6" if "コミット" in p["name"] else (("DAY" if "DAY" in p["name"] else "ALL") + n))
        ov = o["plans"].get(key)
        lab = {"コミット6": "コミットプラン月6回"}.get(key, ("DAY会員" if key.startswith("DAY") else "ALL会員") + f"月{n}回")
        if ov is None: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", src, "スタジオページの料金表に同じプランが無い")
        else: W.add(path, nm, K, "料金プラン", ours, f"{lab} {ov:,}円（税込）", "一致" if ov == p["price"] else "不一致", src, "1回50分の記載はコミットプランのみ" if key != "コミット6" and p.get("minutes") == 50 else "")
    pms = pm_names(v)
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード・口座振替" if o["pay"] else "", ("不一致" if "銀行振込" in pms else "一致") if o["pay"] else "公式に記載なし", src, "銀行振込は公式に記載なし" if "銀行振込" in pms else "")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料体験（所要時間の記載なし）" if o["trial0"] else "",
          "公式に記載なし", src, "無料である点は公式どおり。分数は公式で確認できない")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    okr = o["rental0"] and all(x == "無料" for x in rr.values())
    W.add(path, nm, K, "レンタル", "・".join(f"{a}:{b}" for a, b in rr.items()), "シューズ・ウェア・タオルのレンタルあり（レンタル0円）" if o["rental0"] else "", "一致" if okr else ("公式に記載なし" if not o["rental0"] else "不一致"), src)
    fac = " ".join(o["facility"]); tg = " ".join(o["tags"])
    TAG = {"女性専用": o["female_only"], "女性トレーナー在籍": "女性トレーナー在籍" in tg, "手ぶらOK": "手ぶらOK" in tg, "月額制": True, "食事指導": True,
           "シャワー": "シャワー" in fac, "パウダールーム": "パウダールーム" in fac, "シューズ預かり": "シューズ預かり" in fac, "ウォーターサーバー": "ウォーターサーバー" in fac,
           "有酸素マシン": "有酸素マシン" in fac, "駐車場": "駐車場" in fac + tg}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if TAG.get(n2): W.add(path, nm, K, "特徴タグ", n2, {"月額制": "月額制プラン", "食事指導": "食事相談0円（スタンダード）・栄養士サポート（コミット）"}.get(n2, n2 + "（スタジオページ）"), "一致", src)
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", src if n2 in TAG else "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src, "女性専用・月額制は公式どおり。文言そのものは公式の表現ではない")
    ld = v.get("lead") or ""
    if "44店舗" in ld: W.add(path, nm, K, "紹介文（書き換えない）", "「全国に44店舗（2025年1月現在）」", f"公式のスタジオ一覧は{len(off)}件（うち2件は2027年1月29日オープン予定）", "不一致", f"{B}/studio/", "店舗数が古い。食い違い一覧に入れる")
    if "一流トレーナー" in ld: W.add(path, nm, K, "紹介文（書き換えない）", "「一流トレーナーが在籍」", "", "公式に記載なし", src, "公式で確認できない表現。食い違い一覧に入れる")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/undeux.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日", "料金プラン")))
