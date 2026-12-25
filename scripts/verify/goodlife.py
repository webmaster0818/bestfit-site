#!/usr/bin/env python3
"""GOODLIFE GYM（/gyms/goodlife/*）の公式照合。 ※ /gyms/goodlifegym/（別ブランド枠・成増店）も同じ公式で照合
公式：店舗ページ goodlifegym.jp/<店>/（トップのリンクから65件）、料金 /price/
規約：/tos は会員規約。第19条は会員による情報の二次使用（著作権法違反の使用）の禁止で、閲覧・取得の禁止規定はない。robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
※ 店舗ページの「５つのコース」の料金表は画像（代替テキストなし）で、文字として確認できない。料金は /price/ の共通料金と照合する
使い方：python3 scripts/verify/goodlife.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://goodlifegym.jp"; PRICE = f"{B}/price/"
W = Writer("goodlife", DATE)
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; h = open(f, encoding="utf-8").read(); L = text(h).split("\n")
    hl = [l for l in L if l.startswith("営業時間：")]
    if not hl: continue
    i = L.index(hl[0])
    nm = next((l for l in L if l.startswith("グッドライフジム ") and l.endswith("店")), "")
    mv = re.search(r'type="hidden"[^>]*value="([^"]+店)"', h) or re.search(r'value="([^"]+店)"', h)
    if mv: nm = "グッドライフジム " + mv.group(1)
    if not nm:
        mt = re.search(r"<title>\s*(\S+?)でパーソナルジムを探すなら", h)
        if mt: nm = "グッドライフジム " + mt.group(1) + "店"
    def grab(prefix):
        for l in L[i:i + 12]:
            if l.startswith(prefix): return l[len(prefix):].strip()
        return ""
    addr = next((re.sub(r"^〒[\d\-−ー‐]+\s*", "", l) for l in L[i:i + 6] if l.startswith("〒")), "")
    acc = ""; fac = ""
    for j in range(i, min(i + 14, len(L))):
        if L[j] == "アクセス" and j + 1 < len(L): acc = L[j + 1].lstrip("：\u200b ")
        if L[j] == "設備・サービス" and j + 1 < len(L): fac = L[j + 1].lstrip("：\u200b ")
    s = " | ".join(L)
    off[key] = {"url": f"{B}/{key}/", "name": nm.replace("グッドライフジム ", ""), "address": addr, "access": acc, "hours": hl[0].replace("営業時間：", ""), "closed": grab("定休日："),
                "facility": fac, "trial_free": "初回体験料3,300円が | 無料" in s or "体験料無料" in s, "trial3300": "初回体験（3,300円税込）" in s,
                "pay": "銀行振込またはクレジットカード" in s}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/goodlife.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

PR = {"セミパ週1回": 14800, "マンツーマン週1回": 24800, "マンツーマン週1": 24800, "セミパ通い放題": 19800, "マンツーマン通い放題": 34800}
DOW = "月火水木金土日祝"
def closed_days(t):
    t = t.replace("、", "・")
    return set(c for c in t if c in DOW)

S = {k: v for k, v in stores().items() if k.startswith(("/gyms/goodlife/", "/gyms/goodlifegym/"))}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        c3 = [k for k, o in off.items() if o["name"].endswith(nm) and addr_core(o["address"])[:12] == addr_core(v.get("address", ""))[:12]]
        if len(c3) == 1: cand = c3
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/store/", "公式の店舗一覧に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や階の表記が異なる")
    acc_o = re.sub(r"(\S+駅)\s*徒歩", r"\1から徒歩", o["access"].replace("　", " ").replace(" / ", "\n"))
    op = access_parts(acc_o); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    vh = v.get("openingHours", "")
    vt = sorted(set(re.sub(r"^0", "", t) for t in re.findall(r"\d{1,2}:\d{2}", vh))); ot = sorted(set(re.sub(r"^0", "", t) for t in re.findall(r"\d{1,2}:\d{2}", o["hours"])))
    vc_m = re.search(r"定休日[:：]?([^\n]*)", vh); vc = closed_days(vc_m.group(1)) if vc_m else set()
    oc = closed_days(o["closed"]); vfree = "不定休" in vh; ofree = "不定休" in o["closed"]
    jj = "一致" if vt == ot and vc == oc and vfree == ofree else "不一致"
    W.add(path, nm, K, "営業時間・定休日", vh, f'{o["hours"]} / 定休日：{o["closed"]}', "公式に記載なし" if not ot else jj, src, "時刻の組み合わせと定休日の曜日で比較")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        ov = PR.get(p["name"])
        if ov is None: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PRICE, "共通料金表に無いプラン。店舗ページの料金表は画像のため文字で確認できない")
        else: W.add(path, nm, K, "料金プラン", ours, f'{ov:,}円（税込）', "一致" if ov == p["price"] else "不一致", PRICE, "共通料金表と比較。店舗ごとの料金（画像）は確認できない" if ov != p["price"] else "")
    fees = sorted(set(p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None))
    if fees: W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "入会金33,000円＋事務手数料5,500円（税込）。体験当日入会で入会金22,000円引きの店舗あり", "一致" if fees == [33000] else "不一致", PRICE)
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "銀行振込またはクレジットカード（VISA/master/AMEX/JCB/Diners/Discover）", "一致" if o["pay"] else "公式に記載なし", src)
    tp = str(v.get("trialPlan1Price"))
    otp = "初回体験 3,300円（税込）" + ("・この店舗は無料の特典あり" if o["trial_free"] else "")
    W.add(path, nm, K, "体験", f'料金{tp}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', otp + "／カウンセリング5分・体験トレーニング40分・フィードバック10分",
          "一致" if tp == "3300" or (tp == "0" and o["trial_free"]) else "不一致", PRICE, "公式は3,300円（税込）。分数も公式と異なる場合はこの行で確認")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    for it, val in rr.items():
        if it == "シューズ": W.add(path, nm, K, "レンタル", f"{it}:{val}", "無料レンタルシューズ" if "レンタルシューズ" in o["facility"] else "ウェア・シューズの無料レンタルあり（料金ページ）", "一致" if val == "無料" else "不一致", src)
        elif it == "ウェア": W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア・シューズの無料レンタルあり（料金ページの体験の流れ）", "一致" if val == "無料" else "不一致", PRICE)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "", "公式に記載なし", src)
    TAG = {"月額制": ("月額料金（週1回コース・通い放題コース）", PRICE), "通い放題": ("通い放題コース", PRICE), "シューズ預かり": ("無料マイシューズ保管", src)}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in TAG and (n2 != "シューズ預かり" or "シューズ保管" in o["facility"]): W.add(path, nm, K, "特徴タグ", n2, TAG[n2][0], "一致", TAG[n2][1])
        elif n2 in ("駐車場", "シャワー", "ウォーターサーバー", "パウダールーム") and n2 in o["facility"]: W.add(path, nm, K, "特徴タグ", n2, o["facility"], "一致", src)
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src, "公式の表現ではない")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used and o["name"]: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/goodlife.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日", "料金プラン", "入会金", "体験")))
