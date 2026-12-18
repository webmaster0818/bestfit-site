#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12/18 12:00：Dr.トレーニング・ASPI・OUTLINE の営業時間・体験料金・入会金を公式の店舗ページ（2026-12-18 取得）に合わせる。
- Dr.トレーニング：公式の料金ページ「STANDARD 店舗共通 入会金 ￥0／体験トレーニング ￥0（所要約80分＝トレーニング60分＋体組成計測定・カウンセリング15分）」。
  各店舗ページの営業時間は 9:00-22:00（銀座・六本木 7:00-22:00、下北沢 9:00-21:00）。青山店のみ体験 7,100円（店舗ページに「体験料通常7,100円が無料！」）。
- ASPI：各店舗ページ「月~金曜日 10:00~22:00 / 土曜日・日曜日 09:00~22:00」。
- OUTLINE：各店舗ページ「営業時間 9:00-23:00／定休日 不定休」、トップ「今ならカウンセリング・体験料金3,300円分が無料」。
公式に店舗ページが無い店（Dr.目白、ASPI 六本木、OUTLINE 戸塚・なんば・錦糸町・藤沢・天王寺）と別ブランドの ASPILITY は触らない。"""
import json, re, glob, sys

D = "2026年12月18日 公式サイトで確認"
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def dump_like(p, obj):
    s = rd(p); nl = s.endswith("\n")
    for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
        if json.dumps(json.loads(s), ensure_ascii=False, **kw) == s.rstrip("\n"):
            wr(p, json.dumps(obj, ensure_ascii=False, **kw) + ("\n" if nl else "")); return
    raise SystemExit("format? " + p)

DR_SKIP = {"mejiro"}
DR_HOURS = {"ginza": "7:00~22:00", "roppongi": "7:00~22:00", "shimokitazawa": "9:00~21:00"}
ASPI_SKIP = {"roppongi"}
OL_OK = set("utsunomiya chiba kitasenju kamata nerima ikebukuro shinjuku yokohama funabashi ebisu".split())

st = json.loads(rd("data/stores.json")); cnt = {}
for path, x in st.items():
    m = re.match(r"/gyms/(drtraining|aspi|outline)/([^/]+)$", path)
    if not m: continue
    b, s = m.groups()
    if b == "drtraining":
        if s in DR_SKIP: continue
        x["openingHours"] = DR_HOURS.get(s, "9:00~22:00")
        x["trialPlan1CounselingTime"] = "15"
        x["trialPlanSupplement"] = x["trialPlanSupplement"].replace("カウンセリング 30分", "カウンセリング 15分")
        if s == "aoyama":
            x["trialPlan1Price"] = 7100
            x["trialDiscountInfo"] = "公式の店舗ページに「体験料通常7,100円が無料！」の表示あり（" + D + "）"
        else:
            x["trialPlan1Price"] = 0
            x["trialDiscountInfo"] = ""
    elif b == "aspi":
        if s in ASPI_SKIP: continue
        x["openingHours"] = "月〜金:10:00〜22:00\n土日:09:00〜22:00"
    else:
        if s not in OL_OK: continue
        x["openingHours"] = "9:00~23:00\n不定休"
        x["trialDiscountInfo"] = "公式サイトに「今ならカウンセリング・体験料金3,300円分が無料」の表示あり（" + D + "）"
    x["updatedAt"] = "2026-12-18T00:00:00.000Z"; cnt[b] = cnt.get(b, 0) + 1
print("stores", cnt)

# 記事の掲載ジム欄（h3 ブロック）
def dr_store(head):
    for k, v in (("銀座", "ginza"), ("六本木", "roppongi"), ("下北沢", "shimokitazawa"), ("目白", "mejiro"), ("青山", "aoyama")):
        if k in head: return v
    return "std"
OL_NAMES = ("宇都宮", "千葉", "北千住", "蒲田", "練馬", "池袋", "新宿", "横浜", "船橋", "恵比寿")
ROW = re.compile(r'(<th[^>]*>(?:<[^>]+>)*)([^<]*)((?:</[^>]+>)*</th>\s*<td[^>]*>(?:<[^>/][^>]*>)*)([^<]*)(?=<)', re.S)
log = []
def fix_block(b, where):
    head = re.sub(r"<[^>]+>", "", b)[:90]
    if "ASPILITY" in head: return b
    if "Dr.トレーニング" in head:
        s = dr_store(head)
        if s == "mejiro": return b
        def f(m):
            th, td = m[2], m[4]; new = td
            if "営業時間" in th and "異なる" not in td:
                new = DR_HOURS.get(s, "9:00~22:00").replace("~", "〜")
            elif "体験料金" in th and "7,100" in td:
                new = ("7,100円（税込） ※公式の店舗ページに「体験料通常7,100円が無料！」の表示あり（2026年12月18日確認）" if s == "aoyama"
                       else "0円 ※" + D)
            elif "入会金" in th and "35,600" in td and "→" in td and s not in ("aoyama", "roppongi"):
                new = "0円 ※" + D
            if new.replace("〜", "~") == td.replace("～", "~").replace("〜", "~"): new = td
            if new != td: log.append((where, head[:30], th, td, new))
            return m[1] + m[2] + m[3] + new
        return ROW.sub(f, b)
    if "OUTLINE" in head and any(n in head for n in OL_NAMES):
        def g(m):
            th, td = m[2], m[4]; new = td
            if "営業時間" in th and "異なる" not in td and td.strip() != "9:00〜23:00（不定休）":
                new = "9:00〜23:00（不定休）"
            if new != td: log.append((where, head[:30], th, td, new))
            return m[1] + m[2] + m[3] + new
        return ROW.sub(g, b)
    return b
def fix(h, where): return "".join(fix_block(b, where) for b in re.split(r"(?=<h3[ >])", h))

changed = []
for p in sorted(glob.glob("data/article-html/*.html")):
    s = rd(p); n = fix(s, p[18:])
    if n != s: wr(p, n); changed.append(p)
p = "data/article-gyms.json"; d = json.loads(rd(p))
for k, v in d["listed"].items():
    if v.get("block"): v["block"] = fix(v["block"], "AG:" + k)
dump_like(p, d); dump_like("data/stores.json", st)
for r in log: print(" | ".join(r))
print(len(log), "rows,", len(changed), "article files")
for c in changed: print(c)
