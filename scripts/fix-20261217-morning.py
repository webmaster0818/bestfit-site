#!/usr/bin/env python3
"""12/17 朝：DEED・EZIL・PEACH GYM・ReViNa・BOSTY・REAL WORKOUT の料金を公式（2026-12-17 に curl で再確認）に是正。
公式の店舗一覧に無い店（ReViNa 5店・BOSTY大宮・PEACH GYM麻布十番・KARADA BESTA蒲田）は掲載可否の判断待ちのため触らない。"""
import json, re, glob
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def dump_like(p, obj):
    s = rd(p); nl = s.endswith("\n")
    for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
        if json.dumps(json.loads(s), ensure_ascii=False, **kw) == s.rstrip("\n"):
            wr(p, json.dumps(obj, ensure_ascii=False, **kw) + ("\n" if nl else "")); return
    raise SystemExit("format? " + p)
D = "2026-12-17T00:00:00.000Z"
def plan(pid, name, fee, price, cnt, mins, days, note=""):
    return {"id": pid, "name": name, "membershipFee": fee, "price": price, "sessionCount": str(cnt), "numberOfTimes": None, "minutes": mins, "days": days, "note": note, "isRecommended": False}
SKIP = {"/gyms/revina/" + x for x in ("shinnagata", "neyagawa", "inage", "yao", "iwatsuki")} | {"/gyms/bosty/omiya", "/gyms/peachgym/azabujuban"}
st = json.loads(rd("data/stores.json")); mp = {}; cnt = {}
for path, x in st.items():
    m = re.match(r"/gyms/(deed|ezil|peachgym|revina|bosty)/(.+)$", path)
    if not m or path in SKIP: continue
    b, sl = m.groups(); P = {q["name"]: q for q in x["pricePlans"]}
    if b == "deed":
        kz = sl == "kanazawa"; note = P["定額4回コース(週1コース/月4回)"]["note"]
        x["pricePlans"] = [plan(f"deed-m2-{sl}", "定額2回コース(月2回)", 0, 16500 if kz else 17600, 2, 60, 30, note)]
        for n, p in (("定額4回コース(週1コース/月4回)", 34000), ("定額6回コース(週1〜2日/月6回)", 49200), ("定額8回コース(週2/月8回)", 61600)):
            q = P[n]; q["price"] = q["price"] if kz else p; x["pricePlans"].append(q)
        if sl == "funabashi": assert "08:00~23:00" in x["openingHours"]; x["openingHours"] = x["openingHours"].replace("08:00~23:00", "8:00~22:30")
    elif b == "ezil":
        for q in x["pricePlans"]: assert q["minutes"] == 65; q["minutes"] = 75
    elif b == "peachgym":
        fee = "入会金は通常33,000円（税込）ですが、体験後すぐの入会で無料と案内されています。"
        x["pricePlans"] = [q for n, q in P.items() if n.startswith("月額")] + [plan(f"peach-t{c}", f"回数券({c}回)", 0, p, c, 55, None, fee) for c, p in ((8, 105600), (16, 176000), (24, 237600), (32, 288000), (40, 328000))]
        x["openingHours"] = "8:00〜22:00\n定休日：月曜日"
    elif b == "revina":
        for n in ("マンスリー月4回", "マンスリー月8回"): P[n]["membershipFee"] = 22000
        q = P["フルチェンジコース"]; assert q["price"] == 88000 and "140,800円" in q["note"]
        q["price"] = 70400; q["membershipFee"] = 11000
        x["trialPlan1Price"] = "0"
    elif b == "bosty":
        n = "入会金は通常33,000円（税込）のところ、11,000円（税込）と表示されています（2026年12月17日確認）。"
        x["pricePlans"] = [plan(f"bosty-b4-{sl}", "ボディメイクプラン(月4回)", 11000, 49800, 4, 60, 30, n), plan(f"bosty-b8-{sl}", "ボディメイクプラン(月8回)", 11000, 88000, 8, 60, 30, n),
            plan(f"bosty-s4-{sl}", "ボディメイク×姿勢改善プラン(月4回＋ストレッチ30分2回)", 11000, 66000, 4, 60, 30, n),
            plan(f"bosty-p4-{sl}", "ピラティスプラン(月4回)", 11000, 66000, 4, None, 30, n), plan(f"bosty-p8-{sl}", "ピラティスプラン(月8回)", 11000, 112000, 8, None, 30, n)]
        x["trialPlan1Price"] = "0"; x["trialPlan1TrainingTime"] = "60"; x["trialPlan1CounselingTime"] = "30"; x["trialPlan2CounselingTime"] = "30"
        x["trialDiscountInfo"] = "体験トレーニング11,000円（税込）がキャンペーン中で無料"
    x["updatedAt"] = D; cnt[b] = cnt.get(b, 0) + 1; mp[path] = min(q["price"] for q in x["pricePlans"] if q["price"])
print(cnt); dump_like("data/stores.json", st)
for p in ("data/search-index.json", "public/data/search-index.json"):
    s = rd(p)
    for path, v in mp.items():
        s, n = re.subn(r'(\{"p":"' + re.escape(path) + r'",[^{}]*?"mp":)\d+', rf"\g<1>{v}", s); assert n == 1, (p, path, n)
    wr(p, s)
# 記事ブロックと掲載店ページ
def fix(b, ttl):
    o = b
    if re.search(r"REAL ?WORKOUT", ttl): b = re.sub(r"スタンダード16回チケット：1(14|25),400円", "スタンダード16回チケット：132,000円", b)
    elif "DEED" in ttl:
        b = b.replace("DEED（ディード）は", "DEEDは")
        if "金沢" not in ttl: b = b.replace("60,720円", "61,600円")
        if "船橋" in ttl: b = re.sub(r"(8:00[〜～~-])23:00", r"\g<1>22:30", b)
    elif "ReViNa" in ttl:
        if "フルチェンジ" not in b: b = re.sub(r"33,000円(（税込）)?→11,000円(（税込）)?( ※キャンペーン|のキャンペーン中)", "22,000円（税込）", b)
        else: b = b.replace("33,000円→11,000円のキャンペーン中", "11,000円（税込）")
        b = re.sub(r"5,000円→無料( ※キャンペーン|のキャンペーン中|キャンペーン中)", "無料", b).replace("※キャンペーン価格", "")
    elif "BOSTY" in ttl and "大宮" not in ttl:
        b = re.sub(r"33,000円（税込）(?!→)", "33,000円→11,000円（税込） ※キャンペーン", b, count=1)
        b = b.replace("ダイエット 2ヶ月（8回）：110,000円（税込）", "ボディメイクプラン 月8回：88,000円（税込）").replace("8回／2ヶ月", "8回／1ヶ月")
    return b
NG = ("蒲田店 / パーソナルジム", )
ch = []
for p in sorted(glob.glob("data/article-html/*.html")):
    s = rd(p); parts = re.split(r"(?=<h3 )", s)
    for i, h in enumerate(parts):
        m = re.match(r'<h3 id="([^"]*)"', h)
        if i and m: parts[i] = fix(h, m.group(1))
    n = "".join(parts)
    if n != s: wr(p, n); ch.append(re.sub(r"__", "/", p.split("/")[-1][:-5]))
ag = json.loads(rd("data/article-gyms.json")); lc = []
for k, v in ag["listed"].items():
    m = re.match(r'<h3 id="([^"]*)"', v.get("block", ""))
    if m:
        n = fix(v["block"], m.group(1))
        if n != v["block"]: v["block"] = n; lc.append(k)
dump_like("data/article-gyms.json", ag)
print("記事", len(ch), ch); print("掲載店", len(lc), lc)
# ブランド記事の「当サイトの店舗ページは旧料金」の一文
STALE = "<p>ジム紹介サイトの掲載情報には、当サイトの店舗ページを含め、以前の金額が残っている場合があります。お申し込みの前に公式サイトで現在の金額をご確認ください。</p>"
NEW = "<p>ジム紹介サイトの掲載情報には、以前の金額が残っている場合があります。お申し込みの前に公式サイトで現在の金額をご確認ください。</p>"
H = "data/article-html/articles__brand__"
for b, a, c in (("realworkout", STALE, NEW), ("revina", STALE, NEW), ("bosty", STALE, NEW),
    ("deed", "当サイトの店舗ページを含め、月4回32,560円", "月4回32,560円"),
    ("ezil", "なお、当サイトの店舗ページでは1回の時間を65分と掲載していますが、公式サイトの現在の表記は75分です。", "")):
    s = rd(H + b + ".html"); assert s.count(a) == 1, b; wr(H + b + ".html", s.replace(a, c)); ch.append("articles/brand/" + b)
lm = json.loads(rd("data/article-lastmod.json"))
for k in ch:
    k = "/" + k; assert k in lm, k; lm[k] = max(lm[k], "2026-12-17")
dump_like("data/article-lastmod.json", lm)
# WORKOUTHOLIC 下北沢・田町：公式の料金は3店舗共通（12/17 確認）。横浜店（12/16 是正済み）と同じプランに揃える
st = json.loads(rd("data/stores.json")); yk = st["/gyms/workoutholic/yokohama"]["pricePlans"]
for sl in ("shimokitazawa", "tamachi"):
    x = st["/gyms/workoutholic/" + sl]; x["pricePlans"] = [dict(q, id=f"wh-{i}-{sl}") for i, q in enumerate(yk)]; x["updatedAt"] = D
dump_like("data/stores.json", st)
