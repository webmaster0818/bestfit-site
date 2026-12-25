#!/usr/bin/env python3
"""BEYOND（/gyms/beyond/*）の公式照合。
公式：beyond-gym.com（店舗 /gym/gym-<店>/・料金 /price/）。各店の独自サイトは使わず総合公式サイトを基準にした
規約：robots.txt は全許可（2026-12-25 確認。12/25午前は503で取得できず、14時台に再取得）
使い方：python3 scripts/verify/beyond.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://beyond-gym.com"; PR = f"{B}/price/"
W = Writer("beyond", DATE); K = "①広告リンクあり"
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    h = open(f, encoding="utf-8").read(); s = " | ".join(l for l in text(h).split("\n") if l.strip())
    m = re.search(r"店舗情報 \| 住所 \| (.+?) \| アクセス \| (.+?) \| TEL \| (?:店舗電話番号 : \| )?([\d\-]+) \| (?:カスタマーサポート[^|]*\| \d+ \| )?営業時間 \| (.+?) \| 定休日 \| (.+?) \| ", s)
    t = re.search(r"BEYOND\s*([^\s|｜/]+?店)", re.search(r"<title>([^<]*)", h).group(1) if "<title>" in h else "")
    if not m or not t: continue
    key = os.path.basename(f)[:-5]
    eq = re.search(r"設備情報 \| (.+?) \| BEYOND\S*の様子", s)
    off[key] = {"url": f"{B}/gym/{key}/", "name": t.group(1), "address": m.group(1), "access": m.group(2), "tel": m.group(3), "hours": m.group(4), "closed": m.group(5),
                "equip": eq.group(1).split(" | ") if eq else [], "fee0": "入会金 | 0 | 円" in s, "trial0": "体験 | 0 | 円" in s}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/beyond.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PL = json.load(open(os.path.join(SRC, "plans.json"), encoding="utf-8"))  # /price/ から転記（税込）
by_name = {}
for k, o in off.items(): by_name.setdefault(norm(o["name"]), []).append(k)
by_core = {}
for k, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(k)
NOTE = {"/gyms/beyond/umedaannex": "。公式には同じ住所（堂島2丁目3番9号8階）の「梅田店」がある（店名が異なるため照合しなかった）",
        "/gyms/beyond/sapporo": "。公式の「札幌西11丁目店」と「札幌ANNEX店」が同じ住所（南2条西10丁目7-1 BUDDYビル2F）で、どちらか特定できない",
        "/gyms/beyond/tokorozawa": "。公式の所沢の店舗は「所沢店（くすのき台1-2-1）」で住所が異なる"}
summary = {}; used = set()
def acc_norm(a):
    a = a.replace(" | ", "\n").replace("徒歩約", "徒歩").replace("より", "から")
    a = re.sub(r"(\S+?駅)\S*?口?から徒歩", r"\1から徒歩", a)
    return a
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/beyond/"): continue
    nm = v.get("name", "")
    c = by_name.get(norm(nm), [])
    if len(c) != 1: c = by_core.get(addr_core(v.get("address", "")), [])
    if len(c) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/gym/", ("公式の店舗一覧に同名・同住所の店舗が無い" if not c else "候補が複数") + NOTE.get(path, "")); summary[path] = "照合できない"; continue
    k = c[0]; o = off[k]; used.add(k); src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(nm) == norm(o["name"]) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"]); core = addr_core(v.get("address", "")) == addr_core(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "番地は一致・建物名や階の表記が異なる" if a1 != a2 and core else "")
    op = access_parts(acc_norm(o["access"])); ou = access_parts(acc_norm(v.get("access", "")))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    if not v.get("access"): j = "照合できない"; memo = "当サイトにアクセスの記載なし"
    elif not op or not ou: j = "照合できない"; memo = "駅と徒歩分数を読み取れない"
    else:
        j = "公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致")
        extra = [a for a, b in ou if not any(a == x for x, _ in op)]; memo = ("公式に記載の無い駅：" + "・".join(extra)) if extra else ""
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"].replace(" | ", " "), j, src, memo)
    vt = [int(x.split(":")[0]) for x in re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "").replace("：", ":"))]
    ot = [int(x.split(":")[0]) for x in re.findall(r"\d{1,2}:\d{2}", o["hours"].replace("：", ":"))]
    vt = [24 if (x == 0 and i) else x for i, x in enumerate(vt)]; ot = [24 if (x == 0 and i) else x for i, x in enumerate(ot)]
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), f'{o["hours"]}・定休日 {o["closed"]}', "一致" if vt == ot else "不一致", src, "時刻は一致。定休日の表記は当サイト「" + (re.search(r"定休日\S*", v.get("openingHours", "")).group(0) if "定休日" in v.get("openingHours", "") else "記載なし") + "」" if vt == ot else "")
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分'
        x = PL["plans"].get(p["name"])
        if x: W.add(path, nm, K, "料金プラン", ours, f'{p["name"]} {x:,}円（税込）', "一致" if p["price"] == x else "不一致", PR, "公式に「一部店舗では記載金額より安価なプランがあります」と記載" + ("。北海道の店舗は料金形態が一部異なると記載（北海道用の料金表は未照合）" if "北海道" in v.get("address", "") else ""))
        else: W.add(path, nm, K, "料金プラン", ours, "", "公式に記載なし", PR)
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", PL["missing"], "不一致", PR, "公式にあり当サイトに無いプラン")
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "0円" if o["fee0"] else "", ("一致" if fees == [0] else "不一致") if o["fee0"] else "公式に記載なし", src)
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円', "0円" if o["trial0"] else "", ("一致" if str(v.get("trialPlan1Price")) == "0" else "不一致") if o["trial0"] else "公式に記載なし", src)
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        has = {"ウェア": "レンタルウェア", "シューズ": "レンタルシューズ", "タオル": "タオル"}[it] in o["equip"] if it in ("ウェア", "シューズ", "タオル") else False
        if it in ("ウェア", "タオル"): W.add(path, nm, K, "レンタル", f"{it}:{val}", "レンタルウェア・タオル 0円", "一致" if val == "無料" else "不一致", src, "" if has else "店舗の設備情報には記載なし")
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "設備情報にレンタルシューズあり" if has else "設備情報にレンタルシューズの記載なし", ("一致" if val != "レンタル不可" else "不一致") if has else "公式に記載なし", src, "公式内で記載が分かれる：店舗ページの設備情報に「レンタルシューズ」、/price/ に「靴の貸し出しは行なっておりません」")
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src)
    summary[path] = "照合済み"
for k, o in off.items():
    if k not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/beyond.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日", "料金プラン", "入会金", "体験")))
