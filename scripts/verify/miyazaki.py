#!/usr/bin/env python3
"""MIYAZAKI GYM（/gyms/miyazakigym/*）の公式照合。
公式：店舗ページ miyazaki-gym.jp/shop/<店>/（トップの店舗一覧46件）、料金 /plan/、よくある質問 /faq/、特定商取引法表記 /tokusyoho/
規約：利用規約ページなし（プライバシーポリシー・特商法のみ。取得禁止の記載なし）、robots.txt は全許可（2026-12-25 確認）
※ /news/getfit/ は Getfit 関連のため開いていない
使い方：python3 scripts/verify/miyazaki.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://miyazaki-gym.jp"
W = Writer("miyazakigym", DATE)
PLAN, FAQ, TOKU = f"{B}/plan/", f"{B}/faq/", f"{B}/tokusyoho/"
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; h = open(f, encoding="utf-8").read(); L = text(h).split("\n")
    if "住所" not in L: continue
    i = L.index("住所"); name = L[i - 1]
    mt = re.search(r"<title>[^<]*MIYAZAKI GYM\s*([^\s（<]+店)", h)
    if mt and len(name) > 20: name = mt.group(1)
    j = i + 1
    if re.fullmatch(r"〒[\d\-−ー‐]+", L[j]): j += 1
    addr = re.sub(r"^〒[\d\-−ー‐]+\s*", "", L[j])
    acc = []
    if "アクセス" in L:
        k = L.index("アクセス") + 1
        while k < len(L) and L[k] != "TEL" and len(acc) < 8: acc.append(L[k]); k += 1
    def after(lbl): return L[L.index(lbl) + 1] if lbl in L else ""
    off[key] = {"url": f"{B}/shop/{key}/", "name": name, "address": addr, "access": "\n".join(acc), "hours": after("営業時間"), "closed": after("定休日"),
                "monthly": "月額プラン | 60分" in " | ".join(L) or "月額プラン" in L}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/miyazakigym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def miya_access(t):
    """「■五反田駅 【JR山手線】徒歩3分 【地下鉄】A2出口徒歩1分」「■渋谷駅 / 【JR】…徒歩7分」形式 → (駅, 分) の一覧"""
    out = []; cur = None
    for line in t.split("\n"):
        m = re.match(r"■\s*(?:JR|京急|東急|地下鉄)?\s*([^\s　【]+?)駅", line)
        if m: cur = m.group(1)
        if cur:
            for mm in re.finditer(r"徒歩\s*(\d+)\s*分", line): out.append((cur[-8:], int(mm.group(1))))
            if "徒歩30秒" in line: out.append((cur[-8:], 1))
    if not out:
        t2 = re.sub(r"徒歩\s*30\s*秒", "徒歩1分", t.replace("：", "から").replace("　", " "))
        t2 = re.sub(r"(\S+駅)\s+徒歩", r"\1から徒歩", t2)
        out = access_parts(t2)
    return out

S = {k: v for k, v in stores().items() if k.startswith("/gyms/miyazakigym/")}
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = [k for k, o in off.items() if norm(o["name"]) == norm(nm)]
    if len(cand) != 1: cand = by_core.get(addr_core(v.get("address", "")), [])
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/shop/", "公式の店舗一覧に住所・店名が一致する店舗が見つからない" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    k = cand[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 or addr_core(v.get("address", "")) != addr_core(o["address"]) else "番地は一致・建物名や部屋番号の表記が異なる")
    op = miya_access(o["access"]); ou = access_parts(v.get("access", ""))
    if not op: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / ")[:200], "公式に記載なし" if not o["access"] else "照合できない", src)
    elif not ou: W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / ")[:200], "照合できない", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        j = "公式に記載なし" if not same else ("一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致")
        extra = [s1 for s1, m1 in ou if (s1, m1) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace("\n", " / ")[:200], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "出口ごとに分数が違う場合はどれかと一致すれば一致")
    vt = sorted(set(re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "")))); ot = sorted(set(re.findall(r"\d{1,2}:\d{2}", o["hours"])))
    closed_ok = ("なし" in v.get("openingHours", "") or "無休" in v.get("openingHours", "")) == (o["closed"] in ("無し", "なし"))
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・定休日 {o["closed"]}', "公式に記載なし" if not ot else ("一致" if vt == ot and closed_ok else "不一致"), src)
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・入会金{p.get("membershipFee")}'
        if p["name"] == "モニター8回":
            W.add(path, nm, K, "料金プラン", ours, "回数券8回 70,400円（税込・有効期限6か月）※月額プラン準備中の店舗のみ", "不一致", TOKU, "金額は同じだがモニタープランではない。月額プランのある店舗では案内されていない")
        else:
            W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PLAN, "公式の料金は月額プラン（60分 月2回18,700円／月4回35,200円／月8回66,000円／月12回92,400円）と回数券10回99,000円。当サイトの回数券・都度払いの金額は公式に無い")
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", "月額プラン 60分：月2回18,700円・月4回35,200円・月8回66,000円・月12回92,400円／30分：デイ月4回15,400円・月4回19,800円・月8回37,400円（店舗により30分なし）" if o["monthly"] else "", "公式に記載なし" if not o["monthly"] else "不一致", src, "公式の主力プランが当サイトに載っていない")
    fees = sorted(set(p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None))
    if fees: W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "33,000円（税込）・体験当日の入会で0円", "不一致" if fees != [33000] else "一致", TOKU, "0円は体験当日入会の場合のみ" if fees == [0] else "")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "クレジットカード・銀行振込・分割払い（提携信販会社）", "一致", TOKU, "カードの種類は公式に記載なし")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分', "体験レッスン0円・カウンセリング込み60〜90分・お一人様1回（2回目以降5,500円）",
          "一致" if str(v.get("trialPlan1Price")) == "0" else "不一致", FAQ, "内訳の分数は公式に記載なし")
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    W.add(path, nm, K, "レンタル", "・".join(f"{a}:{b}" for a, b in rr.items()), "持ち物はウェア上下。シューズは無くても可（レンタルの記載なし）", "公式に記載なし", FAQ)
    TAG = {"完全個室": ("完全個室でのマンツーマン指導", "一致", FAQ), "トレーナー担当制": ("原則専任担当制", "一致", PLAN), "早朝深夜": ("営業時間 7:00〜23:00", "一致", src),
           "手ぶらOK": ("ウェア上下の持参が必要", "不一致", FAQ), "シャワー": ("シャワー設備はない", "不一致", FAQ)}
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in TAG: W.add(path, nm, K, "特徴タグ", n2, TAG[n2][0], TAG[n2][1], TAG[n2][2])
        else: W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", B + "/", "公式の表現ではない（内容の食い違いはなし）")
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/miyazakigym.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日", "入会金")))
