#!/usr/bin/env python3
"""ビーコンセプト（/gyms/bconcept/*）の公式照合。 ※ /gyms/bconcpt/（表記ゆれの別ブランド枠・人形町店）も同じ公式で照合
公式：店舗ページ b-concept.tokyo/clublist/<店>/（トップのリンク19件）、料金 /course/、よくある質問 /faq/
規約：利用規約ページなし（メディアポリシー・プライバシーポリシーに取得禁止の記載なし）、robots.txt は /wp/wp-admin/ 以外許可（2026-12-25 確認）
※ 公式の中でも太ももダイエットプログラムの回数・時間の表記が揺れている（/course/「75分 2ヶ月16回／18回」、店舗ページ「18回」「1回60分×16回」）。金額 179,685円（税込）はどちらも同じ
使い方：python3 scripts/verify/bconcept.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://b-concept.tokyo"; COURSE = f"{B}/course/"; FAQ = f"{B}/faq/"
W = Writer("bconcept", DATE)
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; L = text(open(f, encoding="utf-8").read()).split("\n")
    if "ADDRESS" not in L: continue
    i = L.index("ADDRESS")
    name = L[i - 2].replace("ビーコンセプト", "") if L[i - 1] == "店舗情報" else ""
    j = i + 1
    if re.fullmatch(r"〒[\d\-−ー‐]+", L[j]): j += 1
    parts = []; acc = []
    while j < len(L) and L[j] != "TEL":
        if acc or re.search(r"→|徒歩|駅", L[j]): acc.append(L[j])
        else: parts.append(L[j])
        j += 1
    addr = " ".join(parts)
    hours = {}
    if "OPEN-CLOSE" in L:
        k = L.index("OPEN-CLOSE") + 1; days = []
        while L[k] in "月火水木金土日祝" and len(L[k]) == 1: days.append(L[k]); k += 1
        for d in days: hours[d] = L[k]; k += 1
    s = " | ".join(L)
    stop = "募集停止" in s and name and re.search(re.escape(name.replace("店", "")) + r"店【新規会員様募集停止中】", s) is not None
    off[key] = {"url": f"{B}/clublist/{key}/", "name": name, "address": addr, "access": "\n".join(acc), "hours": hours, "stop_new": bool(stop)}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/bconcept.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

S = {k: v for k, v in stores().items() if k.startswith(("/gyms/bconcept/", "/gyms/bconcpt/"))}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1 and path.split("/")[-1] in off: cand = [path.split("/")[-1]]
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/clublist/", "公式の店舗一覧に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    pre = a1 != a2 and a1.startswith(a2) and re.search(r"\d", a2) is not None
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 or pre else "不一致", src,
          "公式の住所は番地まで（建物名の記載なし）" if pre else ("" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる"))
    acc_o = re.sub(r"(\S+駅)\s*(?:[^\s、,徒→]{0,10}口)?\s*(?:→|より|から)\s*徒歩", r"\1から徒歩", o["access"].replace("　", " ").replace("「", "").replace("」", ""))
    acc_o = re.sub(r"(^|\s|/)([^\s/駅]+?)(?:駅)?(?:[東西南北中央]+口)?\s*→\s*徒歩", r"\1\2駅から徒歩", acc_o)
    op = access_parts(acc_o); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / "), j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    hv = set(o["hours"].values()); oh = (hv.pop() + "（" + "".join(o["hours"]) + "）") if len(hv) == 1 else " ".join(f"{a}:{b}" for a, b in o["hours"].items())
    vt = sorted(set(re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "")))); ot = sorted(set(t for x in o["hours"].values() for t in re.findall(r"\d{1,2}:\d{2}", x)))
    W.add(path, nm, K, "営業時間", v.get("openingHours", ""), oh, "公式に記載なし" if not ot else ("一致" if vt == ot and len(o["hours"]) == 7 else "不一致"), src, "公式は月〜日の7日とも記載（定休日の記載なし）")
    if o["stop_new"]: W.add(path, nm, K, "営業状況", "掲載中", "【新規会員様募集停止中】", "不一致", src, "公式の店舗一覧に新規募集停止と表示")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        n = p["name"]
        if "太もも" in n: W.add(path, nm, K, "料金プラン", ours, "太ももダイエットプログラム 179,685円（税込）・入会金0円（75分 2ヶ月16回／18回）", "一致" if p["price"] == 179685 else "不一致", COURSE, "回数・時間は公式内でも表記が揺れている")
        elif "スタイル保証" in n or "リバウンド" in n: W.add(path, nm, K, "料金プラン", ours, "リバウンド防止付プログラム 221,760円（税込）・75分 2ヶ月16回＋アフターフォロー6か月（全22回）・入会金40,700円→22,000円", "一致" if p["price"] == 221760 else "不一致", COURSE,
                                                         "公式の名称は「リバウンド防止付プログラム」。入会金は割引後22,000円の表示" if "スタイル保証" in n else "")
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", COURSE, "公式のコースは3つ（太ももダイエット／リバウンド防止付／トライアルプラン月額44,000円・4回・入会金38,500円→当日入会0円）")
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "トライアルプラン 月額44,000円（税込）・75分×4回・入会金38,500円（カウンセリング当日入会で0円）", "不一致", COURSE, "公式にあり当サイトに無いプラン")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "一括：銀行振込・クレジットカード（VISA・MASTER・JCB・AMEX）／分割払い", "不一致" if "Diners Club" in pms else "一致", COURSE, "Diners Club は公式に記載なし" if "Diners Club" in pms else "")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料カウンセリング・カウンセリング当日に体験レッスン可（体験の料金・分数は記載なし）", "公式に記載なし", FAQ)
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    for it, val in rr.items():
        W.add(path, nm, K, "レンタル", f"{it}:{val}", "タオル・ウェア・シューズ・ソックスすべて無料", "一致" if val == "無料" else "不一致", COURSE)
    TAG = {"子連れOK": ("お子様連れOK・託児所費用1回1,000円まで補助", FAQ), "女性専用": ("女性専用パーソナルジム", src), "食事指導": ("食事指導（無料サービス）", COURSE), "完全個室": ("完全個室", FAQ),
           "シャワー": ("シャワールーム完備", COURSE), "手ぶらOK": ("手ぶらでOK", COURSE), "入会金不要": ("太ももダイエットプログラムは入会金0円（他のプランは入会金あり）", COURSE), "産後ダイエット": ("産後ママ応援キャンペーン", COURSE)}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in TAG: W.add(path, nm, K, "特徴タグ", n2, TAG[n2][0], "一致", TAG[n2][1])
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src, "公式の表現ではない")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/bconcept.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間", "料金プラン")))
