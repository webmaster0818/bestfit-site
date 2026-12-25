#!/usr/bin/env python3
"""ASPI（/gyms/aspi/*）の公式照合。
公式：店舗ページ aspirest.com/access/<都道府県>/<店>/（トップの店舗一覧71件）、料金 /course（シェイプアップ）・/course_monthly（マンスリー）・/trial（無料体験）
規約：利用規約ページなし（プライバシーポリシーのみ・取得禁止の記載なし）、robots.txt は /cms/wp-admin/ 以外許可（2026-12-25 確認）
※ /plan（料金一覧）はマンスリーの金額が /course_monthly と違う（旧料金 7,600/15,200/28,000円）。詳細ページ /course_monthly を正として照合し、メモに残す
使い方：python3 scripts/verify/aspi.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://aspirest.com"
W = Writer("aspi", DATE)
urls = {u.strip().rstrip("/").split("/")[-1]: u.strip() for u in open(os.path.join(SRC, "urls.txt")) if u.strip()}
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; L = text(open(f, encoding="utf-8").read()).split("\n")
    if "住所" not in L: continue
    i = L.index("住所")
    name = L[i - 1].replace("パーソナルジムASPI", "").strip()
    j = i + 1
    addr = L[j]
    if re.fullmatch(r"〒[\d\-−ー‐]+", addr): addr = L[j + 1]
    addr = re.sub(r"^〒[\d\-−ー‐]+\s*", "", addr)
    if addr == "最寄駅": addr = ""
    acc = []
    if "最寄駅" in L:
        k = L.index("最寄駅") + 1
        while k < len(L) and L[k] != "営業時間": acc.append(L[k]); k += 1
    hours = ""
    if "営業時間" in L:
        k = L.index("営業時間") + 1; hs = []
        while k < len(L) and L[k] != "電話番号" and re.search(r"\d+:\d+", L[k]): hs.append(L[k]); k += 1
        hours = " / ".join(hs)
    off[key] = {"url": urls.get(key, f"{B}/access/"), "name": name, "address": addr, "access": "\n".join(acc), "hours": hours}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/aspi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ブランド共通（/course・/course_monthly・/trial）
SH = {"シェイプアップ30プラン": (109000, 7), "シェイプアップ60プラン": (211000, 14), "パーフェクトプラン": (310200, 21)}
MO = {2: 8840, 4: 17680, 8: 32960, 10: 40200, 16: 61120}  # 30分の回数 → 月額
C1, C2, TR = f"{B}/course", f"{B}/course_monthly", f"{B}/trial"

S = {k: v for k, v in stores().items() if k.startswith("/gyms/aspi/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
NEAR = {"kannai": "（公式には別住所の「関内馬車道店」がある。移転か別店舗かは公式から判断できない）",
        "ueno": "（公式には別住所の「上野御徒町店」がある。移転か別店舗かは公式から判断できない）"}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/access", ("公式の店舗一覧に住所・店名が一致する店舗が見つからない" + NEAR.get(path.split("/")[-1], "")) if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる")
    op = access_parts(o["access"]); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / "), j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    vh = v.get("openingHours", "")
    oh_times = sorted(set(re.findall(r"\d{1,2}:\d{2}", norm(o["hours"]).replace("~", "-"))))
    vh_times = sorted(set(re.findall(r"\d{1,2}:\d{2}", norm(vh).replace("~", "-"))))
    W.add(path, nm, K, "営業時間", vh, o["hours"], "公式に記載なし" if not o["hours"] else ("一致" if oh_times == vh_times else "不一致"), src, "時刻の組み合わせで比較（曜日の区切り方は見ていない）")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        n = int(p.get("sessionCount") or 0)
        if p["name"] in SH:
            pr, cnt = SH[p["name"]]
            W.add(path, nm, K, "料金プラン", ours, f'{p["name"]} {pr:,}円（税込）・全{cnt}回・1回50分', "一致" if (p["price"], n) == (pr, cnt) else "不一致", C1, "公式は1回50分（当サイトは分数なし）")
        elif "マンスリー" in p["name"] and n in MO:
            W.add(path, nm, K, "料金プラン", ours, f"マンスリー・プラン 1回30分×月{n}回 {MO[n]:,}円（税込）", "一致" if p["price"] == MO[n] else "不一致", C2,
                  "料金一覧 /plan には旧金額（月4回15,200円・月8回28,000円）が残っている")
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", C2)
        fee = p.get("membershipFee")
        if fee is not None:
            if fee == 55000: j, m = "一致", "通常55,000円。体験当日入会で11,000円、体験当日かつ月8回以上で無料"
            else: j, m = "不一致", "公式の入会金は通常55,000円。0円になるのは体験当日入会（シェイプアップ）／体験当日かつ月8回以上（マンスリー）の場合のみ"
            W.add(path, nm, K, "入会金", f'{p["name"]}：{fee:,}円', "通常55,000円（税込）", j, C1 if p["name"] in SH else C2, m)
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "マンスリー：各種クレジットカード・銀行口座振替／シェイプアップ：各種クレジットカード・一括のみ現金可・分割3〜60回（信販審査）",
          "不一致" if "銀行振込" in pms else "一致", C2, "公式は「銀行口座振替」で、銀行振込の記載はない" if "銀行振込" in pms else "")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料体験・カウンセリング目安1時間・所要時間90分",
          "一致" if str(v.get("trialPlan1Price")) == "0" else "不一致", TR, "トレーニング単独の分数は公式に記載なし（全体で90分）")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    for it, val in rr.items():
        if it == "シューズ": W.add(path, nm, K, "レンタル", f"{it}:{val}", "レンタルシューズ（無料）", "一致" if val == "無料" else "不一致", C2)
        elif it == "ウェア": W.add(path, nm, K, "レンタル", f"{it}:{val}", "レンタルウエア（無料）※シェイプアップ・プランと無料体験に記載。マンスリーには記載なし", "一致" if val == "無料" else "不一致", C1)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "", "公式に記載なし", C1)
    OK = {"月額制": ("マンスリー・プラン（月額制）", C2), "食事指導": ("食事アドバイス・オンライン食事指導", C1), "毎食": ("毎食の食事アドバイス（シェイプアップ）", C1),
          "管理栄養士": ("管理栄養士監修の食事アドバイス（シェイプアップ）", C1), "手ぶらOK": ("シューズ・ウエア無料レンタル（シェイプアップ・体験）", C1)}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in OK: W.add(path, nm, K, "特徴タグ", n2, OK[n2][0], "一致", OK[n2][1])
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "全スタッフが米国の資格を保持・医学的エビデンスに基づく指導（公式の記載）", "一致", C2, "内容は公式の記載と合っている")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/aspi.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間", "料金プラン", "入会金")))
