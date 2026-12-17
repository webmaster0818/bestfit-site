#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12/17 12:00：Dr.トレーニング・ASPI・OUTLINE の店舗料金と記事の料金表を公式の店舗ページ（2026-12-17 取得）に合わせる。
公式の店舗ページが開けない店（Dr.目白／OUTLINE 戸塚・なんば・錦糸町・藤沢）は掲載可否の確認待ちのため触らない。"""
import json, re, glob
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def dump_like(p, obj):
    s = rd(p); nl = s.endswith("\n")
    for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
        if json.dumps(json.loads(s), ensure_ascii=False, **kw) == s.rstrip("\n"):
            wr(p, json.dumps(obj, ensure_ascii=False, **kw) + ("\n" if nl else "")); return
    raise SystemExit("format? " + p)
D = "2026年12月17日に公式サイトで確認"
def P(i, n, price, c, mins, fee, note=""):
    return {"id": i, "name": n, "membershipFee": fee, "price": price, "sessionCount": str(c), "numberOfTimes": None, "minutes": mins,
            "days": 30 if "月" in n else None, "note": (note + "。" if note else "") + D, "isRecommended": False}
def std(s): return [P(f"dr-{s}-l4", "ライフメイクプラン 月4回（60分）", 39600, 4, 60, 0, "45分は29,700円"), P(f"dr-{s}-l8", "ライフメイクプラン 月8回（60分）", 76800, 8, 60, 0, "45分は57,600円"),
    P(f"dr-{s}-w16", "ワークアウトプラン（16回チケット・60分）", 152000, 16, 60, 0, "45分は114,000円"), P(f"dr-{s}-w24", "ワークアウトプラン（24回チケット・60分）", 220800, 24, 60, 0, "45分は165,600円"),
    P(f"dr-{s}-w32", "ワークアウトプラン（32回チケット・60分）", 288000, 32, 60, 0, "45分は216,000円")]
def kichi(s): return [dict(q, note=f"90分は{n}円。{D}") for q, n in zip(std(s), ("59,400", "115,200", "228,000", "331,200", "432,000"))]
def kansai(s, tk): return [P(f"dr-{s}-l4", "ライフメイクプラン 月4回（60分）", 40380, 4, 60, 0, "45分は35,980円"), P(f"dr-{s}-l6", "ライフメイクプラン 月6回（60分）", 49580, 6, 60, 0, "45分は42,980円"),
    P(f"dr-{s}-l8", "ライフメイクプラン 月8回（60分）", 58780, 8, 60, 0, "45分は49,980円")] + [P(f"dr-{s}-w{c}", f"ワークアウトプラン（{c}回チケット・60分）", p, c, 60, 0) for c, p in zip((16, 24, 32), tk)]
def tenjin(s): return [P(f"dr-{s}-l4", "ライフメイクプラン 月4回（45分）", 29700, 4, 45, 0, "公式の表示は「29,700円〜」"), P(f"dr-{s}-l8", "ライフメイクプラン 月8回（45分）", 56800, 8, 45, 0, "公式の表示は「56,800円〜」")] + \
    [P(f"dr-{s}-w{c}", f"ワークアウトプラン（{c}回チケット・45分）", p, c, 45, 0, f"公式の表示は「{p:,}円〜」") for c, p in ((16, 113600), (24, 163200), (32, 211200))]
def prem(s, fee, one, tk): return [P(f"dr-{s}-1", "60分トレーニング（都度払い）", one[1], 1, 60, fee, f"45分は{one[0]:,}円、90分は{one[2]:,}円")] + [P(f"dr-{s}-w{c}", f"ワークアウトプラン（{c}回チケット・60分）", p, c, 60, fee) for c, p in zip((16, 24, 32), tk)]
PT = (198400, 288000, 371200); KT = (148800, 213600, 275200)
DR = {**{s: std for s in "ikebukuro tamaplaza nakameguro jiyugaoka futakotamagawa yoyogi ebisu gakugeidaigaku sangenchaya gotanda meguro shibuya musashikosugi shimokitazawa okusawa".split()},
  "kichijoji": kichi, "fukuokatenjin": tenjin, "takatsuki": lambda s: kansai(s, (152000, 220800, 288000)), **{s: (lambda s: kansai(s, KT)) for s in ("nanba", "shinsaibashi", "tennoji", "umeda", "jingusannomiya")},
  "azabujyuban": lambda s: prem(s, 0, (9600, 12800, 19200), PT), "ginza": lambda s: prem(s, 0, (9600, 12800, 19200), PT), "roppongi": lambda s: prem(s, 35600, (9600, 12800, 19200), PT),
  "denenchofu": lambda s: prem(s, 0, (8300, 11000, 16500), (172800, 252000, 326400)),
  "aoyama": lambda s: [P(f"dr-{s}-{m}", f"{m}分トレーニング（都度払い）", a, 1, m, 35600, f"担当トレーナーにより{a:,}〜{b:,}円") for m, a, b in ((60, 15700, 22000), (90, 23500, 33000), (120, 31400, 44000))]}
def aspi(s):
    z = "入会金55,000円は当日入会の場合無料"
    return [P(f"as-{s}-30", "シェイプアップ30プラン", 109000, 7, None, 0, "食事アドバイス30日。" + z), P(f"as-{s}-60", "シェイプアップ60プラン", 211000, 14, None, 0, "食事アドバイス60日。" + z),
        P(f"as-{s}-90", "パーフェクトプラン", 310200, 21, None, 0, "食事アドバイス90日。" + z), P(f"as-{s}-m4", "マンスリープラン 月4回", 17680, 4, 30, 55000, "1回30分。当日入会は入会金80％OFF"),
        P(f"as-{s}-m8", "マンスリープラン 月8回", 32960, 8, 30, 0, "1回30分（60分の利用は2回分）。" + z)]
def outline(s): return [P(f"ol-{s}-f{c}", f"フルサポートコース（{c}回）", f, c, None, 0, f"通常コースは{n:,}円。フルサポートは終了後にクラブメンバーの継続が必要") for c, f, n in ((16, 184800, 220000), (24, 264000, 316800), (32, 334400, 404800))]
OL = "utsunomiya chiba kitasenju kamata nerima ikebukuro shinjuku yokohama funabashi ebisu".split()
st = json.loads(rd("data/stores.json")); mp = {}; cnt = {}
for path, x in st.items():
    m = re.match(r"/gyms/(drtraining|aspi|outline)/([^/]+)$", path)
    if not m: continue
    b, s = m.groups()
    if b == "drtraining":
        if s not in DR: print("対象外", path); continue
        x["pricePlans"] = DR[s](s)
        if s == "jiyugaoka": x["address"] = "東京都世田谷区奥沢5丁目41-15 自由が丘店舗・事務所ビル201号室"
    elif b == "aspi": x["pricePlans"] = aspi(s)
    elif s in OL: x["pricePlans"] = outline(s)
    else: print("対象外", path); continue
    x["updatedAt"] = "2026-12-17T00:00:00.000Z"; cnt[b] = cnt.get(b, 0) + 1; mp[path] = min(q["price"] for q in x["pricePlans"])
print(cnt); dump_like("data/stores.json", st)
for p in ("data/search-index.json", "public/data/search-index.json"):
    s = rd(p)
    for path, v in mp.items():
        s, n = re.subn(r'(\{"p":"' + re.escape(path) + r'",[^{}]*?"mp":)\d+', rf"\g<1>{v}", s); assert n == 1, (p, path, n)
    wr(p, s)
def setrow(h, label, val):
    h, n = re.subn(r'(<th[^>]*>(?:<[^>]+>)*' + label + r'(?:</[^>]+>)*</th>\s*<td[^>]*>)(.*?)(</td>)', lambda m: m[1] + val + m[3], h, count=1, flags=re.S); assert n, label; return h
N = " ※2026年12月17日 公式サイトで確認"
L8 = "ライフメイクプラン（定額制）月8回：60分 76,800円／45分 57,600円（税込）"; W16 = "ワークアウトプラン（16回チケット・60分）："
A = {"pref__tokyo": ("0円（STANDARD店舗）", L8 + "。STANDARD店舗の料金"), "station__ginza": ("0円", W16 + "198,400円（税込）／都度払い60分 12,800円（税込）"), "station__gotanda": ("0円", L8), "station__ikebukuro": ("0円", L8), "station__shibuya": ("0円", L8),
  "station__kichijoji": ("0円", "ライフメイクプラン（定額制）月8回：60分 76,800円／90分 115,200円（税込）"), "station__ebisu": ("0円", W16 + "152,000円（税込）"), "city__kobe": ("0円", W16 + "148,800円（税込）"), "station__umeda": ("0円", W16 + "148,800円（税込）"),
  "station__azabu-juban": ("0円", W16 + "198,400円（税込）"), "station__roppongi": ("35,600円", W16 + "198,400円（税込）"), "station__hakata": ("0円", "ワークアウトプラン（16回チケット・45分）：113,600円〜（税込）"), "station__jiyugaoka": ("0円", W16 + "152,000円（税込）"),
  **{k: ("0円", L8) for k in ("station__futakotamagawa", "station__meguro", "station__musashikosugi", "station__nakameguro", "station__sangenjaya", "station__shimokitazawa")}}
done = []
for k, (fee, crs) in A.items():
    p = f"data/article-html/articles__{k}.html"; s = rd(p); parts = re.split(r"(?=<h[23][ >])", s); hit = 0
    for i, h in enumerate(parts):
        m = re.match(r'<h3 id="([^"]*)"', h)
        if m and re.search(r"Dr\.トレーニング", m[1]) and "コース料金" in h:
            h = setrow(h, "入会金", fee + N); h = setrow(h, "コース料金", crs)
            if "16回チケット" in crs: h = setrow(h, "コース内容", ("45分" if "45分）" in crs else "60分") + "／16回")
            parts[i] = h; hit += 1
    assert hit == 1, (k, hit); wr(p, "".join(parts)); done.append("/articles/" + k.replace("__", "/"))
for k in ("station__ikebukuro", "station__kichijoji", "station__shinjuku"):
    p = f"data/article-html/articles__{k}.html"; s = rd(p); parts = re.split(r"(?=<h[23][ >])", s); hit = 0
    for i, h in enumerate(parts):
        m = re.match(r'<h3 id="([^"]*)"', h)
        if m and "OUTLINE" in m[1] and "コース料金" in h:
            parts[i] = setrow(setrow(h, "入会金", "0円" + N), "コース料金", "フルサポートコース（16回）：184,800円／通常コース（16回）：220,000円（税込）"); hit += 1
    assert hit == 1, k; wr(p, "".join(parts)); done.append("/articles/" + k.replace("__", "/"))
lm = json.loads(rd("data/article-lastmod.json"))
for k in set(done): lm[k] = max(lm[k], "2026-12-17")
dump_like("data/article-lastmod.json", lm); print("記事", len(set(done)))
# 心斎橋・新町店は月8回60分 58,780円が公式どおり（12/17確認）。入会金だけ直す。恵比寿プライベート店は住所も直す
SS = r"Dr\.トレーニング 心斎橋・新町店"
def ss(b):
    b = setrow(b, "入会金", "0円" + N)
    return setrow(b, "コース内容", "ライフメイクプラン（定額制・60分）月8回：58,780円（税込）")
p = "data/article-html/articles__pref__osaka.html"; s = rd(p); parts = re.split(r"(?=<h[23][ >])", s); hit = 0
for i, h in enumerate(parts):
    m = re.match(r'<h3 id="([^"]*)"', h)
    if m and re.search(SS, m[1]): parts[i] = ss(h); hit += 1
assert hit == 1, hit; wr(p, "".join(parts))
ag = json.loads(rd("data/article-gyms.json")); b = ag["listed"]["gym-2f510f3f"]; assert re.search(SS, b["block"][:400]); b["block"] = ss(b["block"]); dump_like("data/article-gyms.json", ag)
st = json.loads(rd("data/stores.json")); st["/gyms/drtraining/ebisu"]["address"] = "東京都渋谷区恵比寿西1-30-1 シーズ代官山1F"; dump_like("data/stores.json", st)
lm = json.loads(rd("data/article-lastmod.json")); lm["/articles/pref/osaka"] = max(lm.get("/articles/pref/osaka", ""), "2026-12-17"); dump_like("data/article-lastmod.json", lm)
