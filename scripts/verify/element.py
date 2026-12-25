#!/usr/bin/env python3
"""ELEMENT（/gyms/element/*）の公式照合。
公式：店舗ページ element-gym.com/element-top/all/<店>/（トップの店舗一覧＋page-sitemap）
規約：会員利用規約・特商法表記のみ（サイト閲覧・取得の禁止規定なし）、robots.txt は全て許可（2026-12-25 確認）。文章は写さず事実だけ記録する
使い方：python3 scripts/verify/element.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://element-gym.com"
W = Writer("element", DATE)
urls = {u.strip().rstrip("/").split("/")[-1]: u.strip() for u in open(os.path.join(SRC, "urls.txt")) if u.strip().count("/") == 6}

off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]
    if key not in urls: continue
    h = open(f, encoding="utf-8").read(); L = text(h).split("\n"); s = "\n".join(L)
    m = re.search(r"<title>.*?ELEMENT\s*(.+?)</title>", h, re.S); name = m.group(1).strip() if m else ""
    if "パーソナルジム ELEMENT" in L: name = L[L.index("パーソナルジム ELEMENT") + 1]
    elif "｜" in name or not name.endswith("店"):
        m2 = re.search(r"<title>\s*([^｜<]+?店)｜", h); name = m2.group(1).strip() if m2 else name
    addr = next((L[i + 1] for i, l in enumerate(L) if re.match(r"〒\d{3}-\d{4}$", l)), "")
    acc = next((L[i + 1] for i, l in enumerate(L) if l.endswith("へのアクセス方法")), "")
    hours = ""
    for i, l in enumerate(L):
        if l == "営業時間" and i + 1 < len(L) and L[i + 1] == "月":
            days = []; j = i + 1
            while L[j] in "月火水木金土日祝" and len(L[j]) == 1: days.append(L[j]); j += 1
            per = {}
            while j < len(L) and re.search(r"\d+:\d+", L[j]):
                tm = L[j]; marks = L[j + 1:j + 1 + len(days)]
                for d, mk in zip(days, marks):
                    if mk == "●": per.setdefault(d, []).append(tm)
                j += 1 + len(days)
            vals = {"・".join(v) for v in per.values()}
            hours = (vals.pop() + "（" + "".join(per) + "）") if len(vals) == 1 else " ".join(d + ":" + "・".join(v) for d, v in per.items())
            break
    plans = {}
    for i, l in enumerate(L):
        if l.endswith("プラン") and i + 3 < len(L) and L[i + 1] == "¥" and "/月" in L[i + 3]:
            plans[l] = int(L[i + 2].replace(",", ""))
    off[key] = {"url": urls[key], "name": name, "address": addr, "access": acc, "hours": hours, "plans": plans,
                "fee": "入会金\n33,000円" in s, "pay_card": "クレジットカード/ 口座振替" in s or "クレジットカード/口座振替" in s,
                "no_cash": "現金・QR決済・電子マネーは対応しておりません" in s, "trial3300": "体験トレーニング（3,300円）" in s,
                "rental_free": "上下ウェア・靴・タオル全てが無料でレンタル" in s, "kids": "お子様連れでのご来館も可能" in s,
                "shower": "シャワー" in s, "female": "女性トレーナー" in s, "meal_opt": "オプション：食事指導" in s}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/element.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

PLAN_MAP = {"全日フルタイムプラン": "全日通い放題プラン", "平日デイプラン": "平日通い放題プラン", "月8回プラン": "月8回プラン", "月4回プラン": "月4回プラン"}
def pm_names(v): return [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]

S = {k: v for k, v in stores().items() if k.startswith("/gyms/element/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/", "公式の店舗ページに住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる")
    op = access_parts(o["access"]); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    oh = norm(o["hours"]); vh = norm(v.get("openingHours", ""))
    oh = norm(o["hours"].split("（")[0]) if "（" in o["hours"] else ""
    W.add(path, nm, K, "営業時間", v.get("openingHours", ""), o["hours"], "一致" if oh and oh in vh and "月火水木金土日" in o["hours"] else ("公式に記載なし" if not o["hours"] else "不一致"), src,
          "「年中無休」「年末年始は休み」は店舗ページに記載なし" if oh and oh in vh else "")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        on = PLAN_MAP.get(p["name"])
        if on and on in o["plans"]:
            ok = o["plans"][on] == p["price"]
            W.add(path, nm, K, "料金プラン", ours, f'{on} {o["plans"][on]:,}円/月（税込）', "一致" if ok else "不一致", src, "" if on == p["name"] else "プラン名の表記が異なる")
        else:
            W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", src, "店舗ページの料金プランに同じプランが無い（公式：" + "・".join(f"{a} {b:,}円" for a, b in o["plans"].items()) + "）")
    fees = {p.get("membershipFee") for p in v.get("pricePlans") or []}
    W.add(path, nm, K, "入会金", ",".join(str(x) for x in sorted(fees, key=str)), "33,000円（店舗ページの比較表）" if o["fee"] else "", "一致" if o["fee"] and fees <= {33000, None} else ("公式に記載なし" if not o["fee"] else "不一致"), src)
    pms = pm_names(v)
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード・口座振替（現金・QR決済・電子マネーは不可）" if o["pay_card"] else "", "不一致" if o["pay_card"] and "銀行振込" in pms else ("一致" if o["pay_card"] else "公式に記載なし"), src,
          "銀行振込は公式に記載なし（現金不可と明記）" if "銀行振込" in pms else "")
    tp = v.get("trialPlan1Price")
    W.add(path, nm, K, "体験", f'料金{tp}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分',
          "カウンセリング＋体験トレーニング 3,300円（当日入会で無料）／カウンセリングのみ無料・体験は60〜90分" if o["trial3300"] else "",
          "一致" if o["trial3300"] and str(tp) == "3300" else ("公式に記載なし" if not o["trial3300"] else "不一致"), src, "30分・30分の内訳は公式に記載なし")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    okr = o["rental_free"] and all(x == "無料" for x in rr.values())
    W.add(path, nm, K, "レンタル", "・".join(f"{a}:{b}" for a, b in rr.items()), "上下ウェア・靴・タオルは全て無料" if o["rental_free"] else "", "一致" if okr else ("公式に記載なし" if not o["rental_free"] else "不一致"), src)
    TAG = {"月額制": True, "通い放題": True, "手ぶらOK": o["rental_free"], "子連れOK": o["kids"], "シャワー": o["shower"], "女性トレーナー在籍": o["female"],
           "食事指導": o["meal_opt"], "LINE": o["meal_opt"], "食事報告必須": False}
    EV = {"月額制": "月額プラン", "通い放題": "全日・平日通い放題プラン", "手ぶらOK": "ウェア・靴・タオル無料", "子連れOK": "お子様連れでの来館可（よくある質問）",
          "シャワー": "店舗ページにシャワーの記載", "女性トレーナー在籍": "店舗ページに女性トレーナーの記載", "食事指導": "オプション（月16,500円）でLINEのAI食事指導",
          "LINE": "食事指導オプションはLINE"}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if TAG.get(n2): W.add(path, nm, K, "特徴タグ", n2, EV[n2], "一致", src, "有料オプション" if n2 in ("食事指導", "LINE") else "")
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", src if n2 in TAG else "")
    cc = v.get("catchcopy", "")
    mm = re.search(r"([\d,]+)円", cc); full = o["plans"].get("全日通い放題プラン"); day = o["plans"].get("平日通い放題プラン")
    okc = mm and int(mm.group(1).replace(",", "")) in (full, day)
    W.add(path, nm, K, "キャッチコピー（書き換えない）", cc, f"平日通い放題 {day:,}円/月・全日通い放題 {full:,}円/月" if full and day else "", "一致" if okc else "不一致", src,
          "38,280円は平日（10:00〜18:00）の通い放題の金額" if okc else "")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考・ピラティス／ストレッチ店舗を含む）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/element.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間", "料金プラン")))
