#!/usr/bin/env python3
"""かたぎり塾（/gyms/katagiri/*）の公式照合。
公式：店舗ページ katagirijuku.jp/gyms/<店>（トップの店舗一覧411件）。料金・入会金・営業時間・設備は店舗ごとに掲載
共通：/price（体験60分無料・支払いはクレジットカード〔JCB/VISA/Master/AMEX/Diners〕とコンビニ払い）
規約：/tos に取得・転載の禁止規定なし、robots.txt は全許可（2026-12-25 確認）
使い方：python3 scripts/verify/katagiri.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://katagirijuku.jp"
W = Writer("katagiri", DATE)
DOW = "月火水木金土日祝"

def days_of(t):
    """「平日」「土・日」「月・木」などを曜日の集合に"""
    t = t.replace("定休日", "").replace("曜日", "").replace("平日", "月火水木金")
    out = set(c for c in t if c in DOW)
    m = re.search(r"([月火水木金土日])[〜~～\-]([月火水木金土日])", t)
    if m:
        a, b = "月火水木金土日".index(m.group(1)), "月火水木金土日".index(m.group(2))
        out |= set("月火水木金土日"[a:b + 1])
    return out

def plans_of(pz):
    plans = {}
    for m in re.finditer(r"月 \| (\d+) \| プラン \| (?:(?!1人あたり|合計).){0,150}?合計 \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz):
        plans.setdefault(f"月{m.group(1)}プラン", int(m.group(2).replace(",", "")))
    for m in re.finditer(r"月(\d+)回 \| プラン \| (?:(?!1人あたり|合計).){0,150}?合計 \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz):
        plans.setdefault(f"月{m.group(1)}プラン", int(m.group(2).replace(",", "")))
    for m in re.finditer(r"月(\d+)プラン \| (?:(?!合計|1人あたり).){0,120}?合計 \| [\d,]+ \| 円 \| （税込([\d,]+)円）", pz):
        plans.setdefault(f"月{m.group(1)}プラン", int(m.group(2).replace(",", "")))
    for m in re.finditer(r"月 \| (\d+) \| プラン \| 1人あたり(?:(?!プラン \|).){0,200}?2人合計 \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz):
        plans.setdefault(f"月{m.group(1)}ペアプラン", int(m.group(2).replace(",", "")))
    m = re.search(r"無期限チケット \| （1回60分） \| [\d,]+ \| 円 \| （税込([\d,]+)円）", pz) or re.search(r"無期限チケット \| 1回60分あたり \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz)
    if m: plans["無期限チケット1回"] = int(m.group(1).replace(",", ""))
    return plans

def fee_of(pz):
    for pat in (r"通常 \| [\d,]+ \| 円 \| （税込 \| ([\d,]+)", r"入会金 \| [\d,]+ \| 円 \| （税込([\d,]+)円）", r"入会金 \| ([\d,]+) \| 円 \| （税込）", r"入会金 \| ([\d,]+) \| 円 \| （税込 \| ([\d,]+)", r"入会金 \| ([\d,]+) \| 円 \| \(税込 \| ([\d,]+)"):
        m = re.search(pat, pz)
        if m: return int(m.group(m.lastindex).replace(",", ""))
    return None

def parse_b(key, h, L, s):
    """店舗ページの別テンプレート（「X店の基本情報・アクセス」＋曜日別の営業時間表）"""
    bi = L.index("の基本情報・アクセス"); name = L[bi - 1]
    blk = L[bi:bi + 60]
    i = blk.index("住所") + 1
    while blk[i] in ("Address",) or re.fullmatch(r"〒[\d\-−ー‐]+", blk[i]): i += 1
    addr = re.sub(r"^〒[\d\-−ー‐]+\s*", "", blk[i]); acc = []
    i += 1
    while i < len(blk) and blk[i] not in ("TEL", "営業時間"): acc.append(blk[i]); i += 1
    hours = []; closed = []
    if "Opening Hours" in blk:
        i = blk.index("Opening Hours") + 1
        while i + 1 < len(blk):
            m = re.fullmatch(r"([月火水木金土日祝])曜日", blk[i])
            if m:
                if blk[i + 1] == "定休日": closed.append(m.group(1))
                else: hours.append((m.group(1), blk[i + 1]))
                i += 2
            elif blk[i] in ("曜日", "営業時間"): i += 1
            else: break
    ps = s.find("の料金プラン"); pz = s[ps:ps + 3500] if ps >= 0 else ""
    plans = plans_of(pz)
    for m in re.finditer(r"月(\d+)ペアプラン：([\d,]+)円（税込）", s): plans.setdefault(f"月{m.group(1)}ペアプラン", int(m.group(2).replace(",", "")))
    fac = ""
    if "全店舗共通 | ウェア・シューズ | レンタル | 無料" in s: fac += " レンタル | ウェア レンタル | シューズ"
    if "乳幼児をお連れ頂いても大丈夫" in s: fac += " お子様連れ | OK"
    pay = []
    mp = re.search(r"支払い方[^|]*\|\s*([^|]{0,200})", s)
    if mp:
        if "クレジット" in mp.group(1): pay.append("クレジットカード")
        if "コンビニ" in mp.group(1): pay.append("コンビニ決済")
    return {"url": f"{B}/gyms/{key}", "name": name, "address": addr, "access": "\n".join(acc), "hours": hours, "closed": "・".join(closed), "pay": pay,
            "fee": fee_of(pz), "fee_free_sameday": "当日入会で" in pz and "| 0 | 円" in pz, "plans": plans, "facility": fac, "tpl": "B"}

def parse_c(key, h, L, s):
    """第3のテンプレート（「営業時間 | 月：定休日 | 火：10:00〜22:00 …」の縦並び）"""
    i = L.index("営業時間") + 1; hours = []; closed = []
    while i < len(L) and L[i] != "住所":
        m = re.match(r"([月火水木金土日祝・]+)：(.+)", L[i])
        if m:
            if "定休" in m.group(2): closed += [c for c in m.group(1) if c in DOW]
            else: hours.append((m.group(1), m.group(2).replace("〜", "~")))
        i += 1
    i += 1
    if re.fullmatch(r"〒[\d\-−ー‐]+", L[i]): i += 1
    addr = L[i]; acc = L[L.index("アクセス") + 1] if "アクセス" in L else ""
    pay = []
    if "お支払い方法" in L:
        j = L.index("お支払い方法") + 1
        while j < len(L) and L[j] != "SNS": pay.append(L[j]); j += 1
    ps = s.find("Plan | 料金プラン"); pz = s[ps:ps + 3500] if ps >= 0 else ""
    m = re.search(r"体験当日ご入会で([\d,]+)円（税込）が無料", s)
    fs = s.find("の設備・サービス"); fac = s[fs:fs + 400].replace("レンタルウェア", "レンタル | ウェア").replace("レンタルシューズ", "レンタル | シューズ").replace("お子様連れOK", "お子様連れ | OK").replace("専属トレーナー", "専属 | トレーナー").replace("ウォーターサーバー", "ウォーター | サーバー") if fs >= 0 else ""
    return {"url": f"{B}/gyms/{key}", "name": L[L.index("Service") + 2] if "Service" in L else "", "address": addr, "access": acc, "hours": hours, "closed": "・".join(closed), "pay": pay,
            "fee": int(m.group(1).replace(",", "")) if m else fee_of(pz), "fee_free_sameday": bool(m) or "当日の入会で入会金が無料" in s, "plans": plans_of(pz), "facility": fac, "tpl": "C"}

off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; h = open(f, encoding="utf-8").read(); L = text(h).split("\n"); s = " | ".join(L)
    if "基本情報" not in L and "の基本情報・アクセス" not in L:
        if "Service" in L and "営業時間" in L and "住所" in L: off[key] = parse_c(key, h, L, s)
        continue
    if "基本情報" not in L:
        off[key] = parse_b(key, h, L, s); continue
    bi = L.index("基本情報"); name = re.sub(r"^かたぎり塾\s*", "", L[bi - 1])
    blk = L[bi:bi + 40]
    def after(lbl):
        if lbl not in blk: return ""
        i = blk.index(lbl) + 1
        if blk[i] == "：": i += 1
        return blk[i]
    hours_parts = []
    if "営業時間" in blk:
        i = blk.index("営業時間") + 1
        while i + 2 < len(blk) and blk[i] != "定休日" and blk[i] != "住所":
            if blk[i + 1] == "：": hours_parts.append((blk[i], blk[i + 2])); i += 3
            else: i += 1
    closed = after("定休日") if "定休日" in blk else ""
    addr = after("住所")
    if re.fullmatch(r"〒[\d\-−ー‐]+", addr): addr = blk[blk.index("住所") + 2]
    acc = []
    if "アクセス" in blk:
        i = blk.index("アクセス") + 1
        while i < len(blk) and blk[i] not in ("駅からの経路を見る", "電話番号"): acc.append(blk[i]); i += 1
    pay = []
    if "お支払い方法" in blk:
        i = blk.index("お支払い方法") + 1
        while i < len(blk) and not blk[i].startswith("ご利用いただける") and blk[i] != "SNS": pay.append(blk[i]); i += 1
    fs = max(s.find("設備・サービス"), s.find("設備とサービス")); fac = s[fs:s.find("パーソナルトレーナー紹介", fs)] if fs >= 0 else ""
    ps = s.find("体験トレーニング | 0 | 円"); pz = s[ps:ps + 3000] if ps >= 0 else ""
    fee = None
    for pat in (r"通常 \| [\d,]+ \| 円 \| （税込 \| ([\d,]+)", r"入会金 \| [\d,]+ \| 円 \| （税込([\d,]+)円）", r"入会金 \| ([\d,]+) \| 円 \| （税込）", r"入会金 \| ([\d,]+) \| 円 \| \(税込 \| ([\d,]+)"):
        m = re.search(pat, pz)
        if m: fee = int(m.group(m.lastindex).replace(",", "")); break
    plans = {}
    for m in re.finditer(r"月 \| (\d+) \| プラン \| (?:(?!1人あたり|合計).){0,150}?合計 \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz):
        plans.setdefault(f"月{m.group(1)}プラン", int(m.group(2).replace(",", "")))
    for m in re.finditer(r"月 \| (\d+) \| プラン \| 1人あたり(?:(?!プラン \|).){0,200}?2人合計 \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz):
        plans.setdefault(f"月{m.group(1)}ペアプラン", int(m.group(2).replace(",", "")))
    m = re.search(r"無期限チケット \| （1回60分） \| [\d,]+ \| 円 \| （税込([\d,]+)円）", pz) or re.search(r"無期限チケット \| 1回60分あたり \| [\d,]+ \| 円 \| \(税込 \| ([\d,]+)", pz); tick = int(m.group(1).replace(",", "")) if m else None
    if tick: plans["無期限チケット1回"] = tick
    off[key] = {"url": f"{B}/gyms/{key}", "name": name, "address": addr, "access": "\n".join(acc), "hours": hours_parts, "closed": closed, "pay": pay,
                "fee": fee, "fee_free_sameday": ("当日の入会で入会金 | 無料" in pz) or ("体験当日の入会で" in pz and "| 0 | 円" in pz), "plans": plans, "facility": fac}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/katagiri.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def norm_name(n): return norm(n).replace("女性専門店", "女性専用店").replace("女性専用店", "女性専用店")
S = {k: v for k, v in stores().items() if k.startswith("/gyms/katagiri/")}
IDX = json.load(open(os.path.join(SRC, "store_index.json"), encoding="utf-8")) if os.path.exists(os.path.join(SRC, "store_index.json")) else {}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1: cand = [k for k, o in off.items() if norm_name(o["name"]) == norm_name(nm)]
    slug = path.split("/")[-1]
    if len(cand) != 1 and slug in IDX:
        iname, iaddr, itext = IDX[slug]; iaddr = re.sub(r"^〒[\d\-−ー‐]+[\s\\t]*", "", iaddr.replace("\\t", " ")).strip()
        isrc = f"{B}/gyms（店舗検索の店舗データ）"
        W.add(path, nm, K, "店舗名", nm, iname, "一致" if norm_name(iname) == norm_name(nm) else "不一致", isrc)
        W.add(path, nm, K, "住所", v.get("address", ""), iaddr, "一致" if norm(iaddr) == norm(v.get("address", "")) else "不一致", isrc)
        if "閉業" in itext or "閉店" in itext:
            mm = re.search(r"\d{4}年\d+月[^ ]*?(閉業|閉店)[^ ]*", itext)
            W.add(path, nm, K, "営業状況", "掲載中", mm.group(0) if mm else "閉業", "不一致", isrc, "公式の店舗データに閉業の記載あり")
        else:
            W.add(path, nm, K, "その他の項目", "", "", "照合できない", f"{B}/gyms/{slug}", "店舗ページのURLが地域一覧ページと重なっていて開けない。店名・住所のみ公式の店舗データで確認")
        summary[path] = "照合済み"; continue
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/gyms", "公式の店舗一覧に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm_name(o["name"]) == norm_name(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や部屋番号の表記が異なる")
    op = access_parts(o["access"]); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / "), j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    # 営業時間：時刻の集合＋定休日の曜日で比べる（公式の「平日」は定休日を除いた平日）
    vh = v.get("openingHours", ""); oh = " / ".join(f"{a}：{b}" for a, b in o["hours"])
    if not o["hours"]: W.add(path, nm, K, "営業時間・定休日", vh, "", "公式に記載なし", src)
    else:
        ot = sorted(set(re.sub(r"^0", "", t) for t in re.findall(r"\d{1,2}:\d{2}", " ".join(b for _, b in o["hours"]))))
        vt = sorted(set(re.sub(r"^0", "", t) for t in re.findall(r"\d{1,2}:\d{2}", vh)))
        vc = set()
        for line in vh.split("\n"):
            if "定休" in line: vc |= days_of(re.sub(r"\d{1,2}:\d{2}", "", line))
        oc = days_of(o["closed"])
        j = "一致" if ot == vt and (oc - {"祝"}) == (vc - {"祝"}) else "不一致"
        W.add(path, nm, K, "営業時間・定休日", vh, f'{oh} / 定休日：{o["closed"]}', j, src, "時刻の組み合わせと定休日の曜日で比較")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        ov = o["plans"].get(p["name"])
        if ov is None: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", src, "店舗ページの料金表に同じプランが無い")
        else: W.add(path, nm, K, "料金プラン", ours, f'{p["name"]} {ov:,}円（税込）・1回60分', "一致" if ov == p["price"] else "不一致", src)
    fees = sorted(set(p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None))
    if fees:
        of = o["fee"]
        if of is None: W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "", "公式に記載なし", src)
        else:
            okf = fees == [of] or (fees == [0] and o["fee_free_sameday"])
            W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), f"{of:,}円（税込）" + ("・体験当日の入会で無料" if o["fee_free_sameday"] else ""), "一致" if okf else "不一致", src,
                  "0円は体験当日入会の場合のみ" if fees == [0] and o["fee_free_sameday"] else "")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "・".join(o["pay"]) + "（カードはJCB/VISA/Master/AMEX/Diners）", "一致" if any("クレジット" in x for x in o["pay"]) else "公式に記載なし", src,
          "公式にはコンビニ決済もある（当サイト未掲載）" if any("コンビニ" in x for x in o["pay"]) else "")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "体験60分無料（カウンセリング・トレーニング・振り返りを含めて60分）",
          "不一致" if (int(v.get("trialPlan1CounselingTime") or 0) + int(v.get("trialPlan1TrainingTime") or 0)) != 60 else "一致", f"{B}/price", "当サイトはカウンセリング30分＋トレーニング60分＝90分。公式は全体で60分")
    fac = o["facility"]
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    for it, val in rr.items():
        has = {"ウェア": "レンタル | ウェア" in fac, "シューズ": "レンタル | シューズ" in fac}.get(it)
        if has: W.add(path, nm, K, "レンタル", f"{it}:{val}", f"レンタル{it}（料金に含まれるサービス）", "一致" if val == "無料" else "不一致", src)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "", "公式に記載なし", src)
    TAG = {"ウォーターサーバー": "ウォーター | サーバー" in fac, "完全個室": "完全個室" in fac, "子連れOK": "お子様連れ | OK" in fac, "トレーナー担当制": "専属 | トレーナー" in fac,
           "手ぶらOK": "レンタル | ウェア" in fac and "レンタル | シューズ" in fac, "シャワー": "シャワー" in fac, "駐車場": "駐車場" in fac, "月額制": True}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if TAG.get(n2): W.add(path, nm, K, "特徴タグ", n2, {"月額制": "月額払い（期間の縛りなし）", "トレーナー担当制": "専属トレーナー", "子連れOK": "お子様連れOK", "手ぶらOK": "ウェア・シューズのレンタル"}.get(n2, n2), "一致", src)
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", src if n2 in TAG else "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src, "公式の表現ではない（内容の食い違いはなし）")
    summary[path] = "照合済み"
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/katagiri.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日", "料金プラン", "入会金", "体験")))
