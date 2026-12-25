#!/usr/bin/env python3
"""かたぎり塾（/gyms/katagiri/*）の公式の値を書き写す（区分①やり直し）。
公式：katagirijuku.jp。店舗ページ /gyms/<店> に 店名・住所・アクセス・営業時間・定休日・料金（月4/月8/無期限チケット・ペア）・入会金（当日入会の割引は店ごと）・支払い方法。
店舗ページのテンプレートが3種類ある：
  A「基本情報」型（営業時間「平日：…／土・日：…」＋「定休日：…」、お支払い方法の欄にカード名）
  B「〇〇店の基本情報・アクセス」型（曜日ごとの表で「定休日」、支払いは よくある質問）
  C 稲毛・豊田市（「店舗情報」に曜日ごとの行、【お支払い方法】）
共通：/price（体験60分無料・支払い「クレジットカード払いとコンビニ払い」・使用可能カード JCB,VISA,Master,アメリカンエクスプレス,Diners。
      同じページのよくある質問は「原則クレジットカード…お持ちでない場合は現金払い」）。
・公式の中の食い違い（どちらかに決めない → memo に両方・hold）：
  カード名：店舗ページ（A・C型）は Visa・Mastercard・JCB・American Express・ディスカバー・銀聯、/price は JCB・VISA・Master・アメリカンエクスプレス・Diners
  ペアプランの金額：よくある質問と料金表で違う店があれば
・中野店は店舗ページに「2026年3月末をもって閉業」→ status closed（closed_confirmed）
使い方：python3 scripts/verify/off1_katagiri.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://katagirijuku.jp/"; LIST = B + "gyms"; PRICE = B + "price"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/katagiri_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def num(x): return int(x.replace(",", ""))
DAYS = "月火水木金土日"
PCARDS = "JCB,VISA,Master,アメリカンエクスプレス,Diners"
LP = lines(PRICE); assert PCARDS in LP, "/price のカード名が変わった"
assert "かたぎり塾はクレジットカード払いとコンビニ払いに対応しております。体験時にご入会に必要なクレジットカードをお持ちください。" in LP
assert "原則クレジットカードでのお支払いをお願いしております。クレジットカードをお持ちでない場合は、現金払いでのご案内となりますので、ご了承ください。" in LP
assert "カウンセリングとトレーニング、振り返りをする60分。" in LP

def after(L, key, n=1, start=0):
    i = L.index(key, start); return L[i + n]

def store(u):
    L = lines(u); s = " ".join(L); o = {"src": u, "price_src": u, "trial_src": u}
    memo = {}
    # 店名：パンくず（店舗一覧 → 都道府県 → 市区 → 店名）
    k = L.index("店舗一覧")
    o["name"] = next(l for l in L[k + 1:k + 6] if l.endswith("店"))
    hold = []
    if "の基本情報・アクセス" in L:  # B型
        t = "B"; bi = L.index("の基本情報・アクセス"); blk = L[bi:bi + 60]
        i = blk.index("住所") + 1
        while blk[i] == "Address" or re.fullmatch(r"〒[\d\-−ー‐]+", blk[i]): i += 1
        o["address"] = blk[i]; i += 1; acc = []
        while blk[i] not in ("TEL", "営業時間"): acc.append(blk[i]); i += 1
        o["access"] = "／".join(acc)
        j = blk.index("Opening Hours") + 3; per = {}
        while j + 1 < len(blk) and re.fullmatch(r"[月火水木金土日祝]曜日", blk[j]):
            per[blk[j][0]] = blk[j + 1]; j += 2
        off = [d for d in per if per[d] == "定休日"]
        grp = {}
        for d, v in per.items():
            if v != "定休日": grp.setdefault(v, []).append(d)
        o["hours"] = "／".join(f"{'・'.join(ds)}：{v}" for v, ds in grp.items())
        o["closed"] = "・".join(off) if off else None
        if not off: memo["hours_memo"] = "曜日ごとの表に「定休日」の曜日なし（定休日の記載なし）"
    elif "基本情報" in L:  # A型
        t = "A"; bi = L.index("基本情報"); e = L.index("SNS", bi) if "SNS" in L[bi:bi + 60] else bi + 40; blk = L[bi:e]
        h = blk[blk.index("営業時間") + 1: blk.index("住所")]
        cl = None
        if "定休日" in h:
            c = h.index("定休日"); cl = "".join(h[c + 1:]).lstrip("：").strip(); h = h[:c]
        o["hours"] = "／".join("".join(h[x:x + 3]) for x in range(0, len(h), 3))
        o["closed"] = cl
        i = blk.index("住所") + 1
        if re.fullmatch(r"〒[\d\-−ー‐]+", blk[i]): i += 1
        o["address"] = blk[i]
        a = blk.index("アクセス") + 1; acc = []
        while a < len(blk) and blk[a] not in ("駅からの経路を見る", "電話番号", "お支払い方法"): acc.append(blk[a]); a += 1
        o["access"] = "／".join(acc)
        pay = blk[blk.index("お支払い方法") + 1:] if "お支払い方法" in blk else []
        o["_pay"] = pay
    else:  # C型（稲毛・豊田市）
        t = "C"; bi = L.index("店舗情報", 40); blk = L[bi:bi + 40]
        h = blk[blk.index("営業時間") + 1: blk.index("住所")]
        off = [x.split("：")[0] for x in h if x.endswith("定休日")]
        o["hours"] = "／".join(x for x in h if not x.endswith("定休日"))
        o["closed"] = "・".join(off) if off else None
        i = blk.index("住所") + 1
        if re.fullmatch(r"〒[\d\-−ー‐]+", blk[i]): i += 1
        o["address"] = blk[i]
        a = blk.index("アクセス") + 1; acc = []
        while blk[a] not in ("駅からの経路を見る", "電話番号", "お支払い方法"): acc.append(blk[a]); a += 1
        o["access"] = "／".join(acc)
        o["_pay"] = blk[blk.index("お支払い方法") + 1: blk.index("SNS")] if "SNS" in blk else []
    o["_t"] = t
    o["address"] = re.sub(r"\s+", " ", o["address"]).strip()
    # --- 料金（1人のプランは「1人あたり」の無い最初の表） ---
    plans = []; seen = set(); camp = None
    TX = r"[（(]税込 ?([\d,]+) ?円[)）]"
    for m0 in re.finditer(r"月 ?(\d+) ?(?:回 )?プラン ", s):
        n = int(m0.group(1)); w = s[m0.end():m0.end() + 160]
        w = re.split(r"月 ?\d+ ?(?:回 )?プラン |無期限チケット|無制限チケット|食事管理機能", w)[0]
        if n in seen or "1人あたり" in w or "合計" not in w: continue
        mt = re.search(r"合計 [\d,]+ 円 ?" + TX, w); mu = re.search(r"1回60分 ?あたり [\d,]+ 円 ?" + TX, w)
        if not (mt and mu): continue
        seen.add(n)
        q = {"label": f"月{n}プラン 合計{mt.group(1)}円（税込）・1回60分あたり{mu.group(1)}円（税込）", "count": n, "minutes": 60, "price": num(mt.group(1))}
        if "新規入会者限定プラン" in w:
            q["label"] += "［新規入会者限定プラン］"; q["exclude"] = True
            q["memo"] = "店舗ページで「新規入会者限定プラン」と表示（条件つきのため料金表には入れずキャンペーン欄へ）"
            camp = {"text": f"新規入会者限定プラン：月{n}プラン 合計{mt.group(1)}円（税込）・1回60分あたり{mu.group(1)}円（税込）", "src": u, "until": None}
        plans.append(q)
    m = re.search(r"(無期限チケット|無制限チケット) (?:(?!1人あたり).){0,40}?(?:1回60分あたり [\d,]+ 円 ?|（1回60分） [\d,]+ 円 ?)" + TX, s)
    if m: plans.append({"label": f"{m.group(1)} 1回60分あたり{m.group(2)}円（税込）※有効期限はありません", "count": 1, "minutes": 60, "price": num(m.group(2))})
    if not m and (mf := re.search(r"無期限チケットが1回([\d,]+)円です（すべて税込）", s)):
        plans.append({"label": f"無期限チケット 1回{mf.group(1)}円（税込）", "count": 1, "minutes": 60, "price": num(mf.group(1)),
                      "memo": "店舗ページの料金表に1人用の無期限チケットは無く、よくある質問に「無期限チケットが1回" + mf.group(1) + "円です（すべて税込）」（1回60分のマンツーマン指導）"})
    if camp: o["campaign"] = camp
    # ペア：料金表（あれば）とよくある質問
    tab = {}
    for n, p in re.findall(r"月 ?(\d) ?プラン 1人あたり 1回60分 [\d,]+ 円 [（(]税込 [\d,]+ 円[)）] 1人あたり 月額 [\d,]+ 円 [（(]税込 [\d,]+ 円[)）] 2人合計 [\d,]+ 円 [（(]税込 ([\d,]+) 円", s):
        tab.setdefault(f"月{n}ペアプラン", num(p))
    m = re.search(r"無期限チケット 1人あたり 1回60分 [\d,]+ 円 [（(]税込 [\d,]+ 円[)）] 1回60分あたり [\d,]+ 円 [（(]税込 ([\d,]+) 円", s)
    if m: tab.setdefault("ペア回数券", num(m.group(1)))
    m = re.search(r"無期限チケット （1回60分） 1人あたり 1回60分 [\d,]+ 円 （税込[\d,]+円） 合計 [\d,]+ 円 （税込([\d,]+)円）", s)
    if m: tab.setdefault("ペア回数券", num(m.group(1)))
    faq = {}
    for n, p in re.findall(r"月(\d)ペアプラン：([\d,]+)円（税込）", s): faq.setdefault(f"月{n}ペアプラン", num(p))
    m = re.search(r"ペア回数券：1枚([\d,]+)円（税込）", s)
    if m: faq.setdefault("ペア回数券", num(m.group(1)))
    pair = dict(faq); pair.update({k_: v for k_, v in tab.items() if k_ not in pair})
    diff = [k_ for k_ in tab if k_ in faq and tab[k_] != faq[k_]]
    for k_, v in pair.items():
        q = {"label": (f"{k_}（2人合計）{v:,}円（税込）" if k_ != "ペア回数券" else f"ペア回数券 1枚{v:,}円（税込・2人で1回60分）"),
             "count": (int(k_[1]) if k_ != "ペア回数券" else 1), "minutes": 60 if k_ in tab else None, "price": v}
        if k_ not in tab: q["memo"] = "よくある質問の記載（店舗ページにペアの料金表なし。1回の時間は記載なし）"
        if k_ in diff:
            q["memo"] = f"⚠公式の中で食い違う：料金表は{tab[k_]:,}円、よくある質問は{faq[k_]:,}円"
            o.setdefault("_ask", []).append(k_); o["plans_ask_memo"] = (o.get("plans_ask_memo", "") + f"　{k_}：料金表{tab[k_]:,}円・よくある質問{faq[k_]:,}円").strip()  # 料金だけの食い違い → 店舗にご確認ください（tomomi-2 1585972849712046132）
        plans.append(q)
    o["plans"] = plans
    # --- 入会金 ---
    fee = None
    m = re.search(r"通常 [\d,]+ 円 ?[（(]税込 ?([\d,]+) ?円[)）] ([\d,]+) 円(?: ?[（(]税込 ?([\d,]+) ?円[)）])?", s)
    if m:
        f0 = num(m.group(1)); f1 = num(m.group(3) or m.group(2))
        fee = {"text": f"入会金 通常{f0:,}円（税込）。体験トレーニング後、当日入会で{f1:,}円（税込）" + ("" if m.group(3) or f1 == 0 else "（店舗ページは税込の表記なし）") + "。※割引額は店舗ごとに異なります", "prices": [f0, f1]}
    elif (m := re.search(r"当日の入会で入会金 無料 (?:※2 )?入会金 ([\d,]+) 円 （税込） ([\d,]+) 円", s)):
        fee = {"text": f"入会金 {m.group(1)}円（税込）。当日の入会で入会金 無料（{m.group(2)}円）。※割引額は店舗ごとに異なります", "prices": [num(m.group(1)), num(m.group(2))]}
    else:
        m = re.search(r"さらに体験当日ご入会で([\d,]+)円（税込）が無料", s)
        if m: fee = {"text": f"体験当日ご入会で入会金{m.group(1)}円（税込）が無料", "prices": [num(m.group(1)), 0]}
    o["fee"] = fee
    # --- 体験 ---
    tr = "体験トレーニング 0円（無料体験。入会前に無料でかたぎり塾のセッションを体験できます。カウンセリングとトレーニング、振り返りをする60分〔/price〕）"
    fl = re.search(r"(\d+分程度の体験トレーニングを実施|約\d+分のパーソナルトレーニングを実施)", s)
    o["trial"] = {"text": tr + (f"。店舗ページの体験の流れ：{fl.group(1)}" if fl else ""), "prices": [0], "src": u}
    if "体験パーソナルトレーニング（60分）" in s: o["trial"]["text"] += "。店舗ページ：体験パーソナルトレーニング（60分）を無料で受けることができます"
    # --- 支払い ---
    pq = re.search(r"かたぎり塾 ?\S*?では、(クレジットカード[^。]*?に対応しております)。", s)
    pay = o.pop("_pay", None) or []
    ptxt = []; kinds = []
    if pay:
        ptxt.append("店舗ページのお支払い方法：" + "・".join(pay))
    pc = re.search(r"【お支払い方法】 (\S+)", s)
    if pc: ptxt.append("【お支払い方法】" + pc.group(1))
    if pq: ptxt.append("店舗ページのよくある質問：" + pq.group(1))
    ptxt.append("/price：クレジットカード払いとコンビニ払いに対応（使用可能カード " + PCARDS + "）。同ページのよくある質問：原則クレジットカード、お持ちでない場合は現金払い")
    js = " ".join(ptxt)
    if "クレジット" in js: kinds.append("クレジットカード")
    if "コンビニ" in js: kinds.append("コンビニ払い")
    if "お振込" in js: kinds.append("銀行振込")
    kinds.append("現金")
    o["payment"] = {"text": "／".join(ptxt), "kinds": kinds, "src": u + " ／ " + PRICE}
    cards = [x for x in pay if x.startswith("クレジットカード（")] + ([pc.group(1)] if pc and "クレジットカード（" in pc.group(1) else [])
    if cards and "ディスカバー" in cards[0] and "Diners" not in cards[0]:
        o["payment"]["memo"] = "⚠カード名が公式の中で食い違う：店舗ページ「" + cards[0] + "」、/price「" + PCARDS + "」"
        o["_cardconf"] = True  # カード名だけの食い違い → カード名を載せない（tomomi-2 1585972849712046132）
    # --- レンタル ---
    if "ウェア、シューズレンタル、タオルが無料！" in s:
        o["rental"] = {"text": "ウェア、シューズレンタル、タオルが無料（全店舗共通：ウェア・シューズ レンタル 無料）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": u}
    elif "全店舗共通 ウェア・シューズ レンタル 無料" in s or "ウェアやシューズは無料レンタルしております" in s:
        it = {"ウェア": "無料", "シューズ": "無料"}
        tx = "ウェアやシューズは無料レンタル（体験の流れ）"
        if "トレーニングは手ぶらでOK ウェア・タオル シューズ アメニティ" in s: it["タオル"] = "あり"; tx += "。「トレーニングは手ぶらでOK：ウェア・タオル／シューズ／アメニティ」（タオルの料金の記載なし）"
        o["rental"] = {"text": tx, "items": it, "src": u}
    else: o["rental"] = None
    if o.get("_ask"): o["plans_ask_re"] = "|".join(o.pop("_ask"))
    if o.get("payment"): o["payment"]["no_cards"] = "クレジットカード・コンビニ払い" + ("・銀行振込" if "銀行振込" in o["payment"]["kinds"] else "")  # 稲毛・豊田市は店舗ページに「お振込」（tomomi-2 1585976820086603887）  # tomomi-2：かたぎり塾は全店この表記にそろえる
    if hold: o["hold"] = "／".join(hold)
    o.update(memo)
    return o

out = {"brand": "katagiri", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    L = lines(u)
    cl = [l for l in L[25:45] if "閉業" in l or "閉店" in l]
    if cl:
        out["stores"][p] = {"status": "closed", "closed_confirmed": True, "src": u, "evidence": cl[0], "memo": f"公式の店舗ページに「{cl[0]}」と記載"}
        continue
    o = store(u)
    out["stores"][p] = o

json.dump({**out, "stores": {p: {k: v for k, v in o.items() if k != "_t"} for p, o in out["stores"].items()}},
          open(os.path.join(ROOT, "docs/verify-2026/official1/katagiri.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    if o.get("status"): print(p.split("/")[-1], "|", o["status"], o["memo"]); continue
    print(p.split("/")[-1], o["_t"], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", [q["price"] for q in o["plans"]], "|", o["fee"]["prices"] if o["fee"] else None, "|", o["payment"]["kinds"], "|", (o["rental"] or {}).get("items"), "|", o.get("hold", ""))
