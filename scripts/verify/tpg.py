#!/usr/bin/env python3
"""THE PERSONAL GYM（/gyms/tpg/*）の公式照合。
公式：店舗ページ the-personal-gym.com/studio/<店>/（トップのリンク63件）、料金 /price/
規約：利用規約ページなし（プライバシーポリシーのみ・取得禁止の記載なし）、robots.txt は /wp2/wp-admin/ 以外許可（2026-12-25 確認）
使い方：python3 scripts/verify/tpg.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://the-personal-gym.com"; PRICE = f"{B}/price/"
W = Writer("tpg", DATE)
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; L = text(open(f, encoding="utf-8").read()).split("\n")
    if "所在地" not in L: continue
    i = L.index("所在地")
    name = re.sub(r"^THE PERSONAL GYM\s*", "", L[i - 3]).replace("の", "") if L[i - 3].startswith("THE PERSONAL GYM") else ""
    addr = re.sub(r"^〒[\d\-−ー‐]+\s*", "", L[i + 1])
    acc = L[i + 3] if L[i + 2] == "アクセス" else ""
    hours = L[i + 5] if L[i + 4] == "営業時間" else ""
    fac = []
    if "LINEでお問い合わせ" in L:
        j = L.index("LINEでお問い合わせ") + 3
        while j < len(L) and not L[j].endswith("近くのザ パーソナルジム") and not L[j].startswith("THE PERSONAL GYM"): fac.append(L[j]); j += 1
    off[key] = {"url": f"{B}/studio/{key}/", "name": name, "address": addr, "access": acc, "hours": hours, "facility": fac}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/tpg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# /price/ の共通料金（税込）
PR = {("コンサル", 16): 281600, ("コンサル", 24): 408000, ("コンサル", 48): 720000,
      ("回数券", 10): 88000, ("回数券", 20): 165000, ("回数券", 30): 231000, ("回数券", 40): 286000,
      ("月額", 2): 17600, ("月額", 4): 33000, ("月額", 6): 47850, ("月額", 8): 61600}
def kind(n):
    if "回数券" in n: return "回数券"
    if "月額" in n: return "月額"
    if "コンサル" in n or "ダイエットコース" in n: return "コンサル"
    return ""
LBL = {"コンサル": "ボディメイクコンサルコース", "回数券": "回数券", "月額": "月額コース"}

S = {k: v for k, v in stores().items() if k.startswith("/gyms/tpg/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/studio/", "公式の店舗一覧に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる")
    acc_o = o["access"].replace("　", " ").replace("『", "").replace("』", "").replace("「", "").replace("」", "")
    acc_o = re.sub(r"(\S+駅)\s*(?:[^\s、,徒]{0,10}口)?\s*(?:より|から)\s*徒歩", r"\1から徒歩", acc_o)
    acc_o = re.sub(r"(\S+駅)\s*徒歩", r"\1から徒歩", acc_o).replace("「", "").replace("」", "")
    op = access_parts(acc_o); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    vt = sorted(set(re.sub(r"^0", "", t) for t in re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "").split("最終受付")[0])))
    ot = sorted(set(re.sub(r"^0", "", t) for t in re.findall(r"\d{1,2}:\d{2}", o["hours"].split("（")[0])))
    W.add(path, nm, K, "営業時間", v.get("openingHours", ""), o["hours"], "公式に記載なし" if not ot else ("一致" if vt == ot else "不一致"), src, "定休日は公式の店舗ページに記載なし")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        kd = kind(p["name"]); n = int(p.get("sessionCount") or 0); ov = PR.get((kd, n))
        if ov is None: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PRICE)
        else:
            memo = "公式の名称は「ボディメイクコンサルコース」" if "ダイエットコース" in p["name"] else ""
            W.add(path, nm, K, "料金プラン", ours, f"{LBL[kd]} {n}回 {ov:,}円（税込）・トレーニング約60分", "一致" if ov == p["price"] else "不一致", PRICE, (memo + "。代表トレーナー・店長は料金が異なる店舗あり").lstrip("。"))
    have = {(kind(p["name"]), int(p.get("sessionCount") or 0)) for p in v.get("pricePlans") or []}
    miss = [f"{LBL[a]}{b}回" for (a, b) in PR if (a, b) not in have]
    if miss: W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "・".join(miss), "不一致", PRICE, "公式にあり当サイトに無いプラン")
    W.add(path, nm, K, "入会金", "・".join(sorted({str(p.get("membershipFee")) for p in v.get("pricePlans") or []})), "", "公式に記載なし", PRICE, "料金ページに入会金の記載はない（「入会金不要」とも書かれていない）")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード・現金・銀行振込・PayPay・d払い・auPAY・メルペイ・J-Coin Pay・分割（最大60回）", "一致" if pms else "公式に記載なし", PRICE,
          "当サイトは現金・キャッシュレス決済・分割が未掲載" if pms else "当サイトに支払い方法の記載なし")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "無料体験トレーニング・カウンセリング（11,000円分が無料）",
          "一致" if str(v.get("trialPlan1Price")) == "0" else "不一致", PRICE, "分数は公式に記載なし")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    for it, val in rr.items():
        if it in ("ウェア", "タオル"): W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウエア・タオル無料レンタル（料金ページ）", "一致" if val == "無料" else "不一致", PRICE)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "", "公式に記載なし", src)
    fac = " ".join(o["facility"])
    TAG = {"月額制": ("月額コース", PRICE), "手ぶらOK": ("ウエア・タオル無料レンタル", PRICE), "食事指導": ("毎日の食事指導（ボディメイクコンサルコース）", PRICE), "毎日": ("毎日の食事指導（ボディメイクコンサルコース）", PRICE),
           "カロリー計算": ("AIカロリー計算（ボディメイクコンサルコース）", PRICE), "早朝深夜": (o["hours"], src)}
    if "駐車場" in fac: TAG["駐車場"] = ("駐車場（店舗ページの設備）", src)
    if "シャワー" in fac: TAG["シャワー"] = ("シャワー（店舗ページの設備）", src)
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 == "早朝深夜" and not o["hours"].startswith("7:00"): W.add(path, nm, K, "特徴タグ", n2, o["hours"], "不一致", src)
        elif n2 in TAG: W.add(path, nm, K, "特徴タグ", n2, TAG[n2][0], "一致", TAG[n2][1])
        elif n2 in ("駐車場", "シャワー"): W.add(path, nm, K, "特徴タグ", n2, "店舗ページの設備：" + "・".join(o["facility"]), "不一致", src, "店舗ページの設備一覧に無い")
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src, "「日本大会優勝者や最難関資格保持者」は店舗ごとのトレーナー紹介で確認が必要（今回は未確認）")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/tpg.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間", "料金プラン")))
