#!/usr/bin/env python3
"""12/17 12:00：UNDEUX SUPERBODY の店舗料金と記事の料金表を、公式の店舗ページ（diet-undeux.jp/studio/*・2026-12-17 取得）に合わせる。
使い方: python3 scripts/fix-undeux-20261217.py /tmp/g1217-m1/ud/prices.json"""
import json, re, glob, sys
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def dump_like(p, obj):
    s = rd(p); nl = s.endswith("\n")
    for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
        if json.dumps(json.loads(s), ensure_ascii=False, **kw) == s.rstrip("\n"):
            wr(p, json.dumps(obj, ensure_ascii=False, **kw) + ("\n" if nl else "")); return
    raise SystemExit("format? " + p)
OFF = json.load(open(sys.argv[1]))
ALIAS = {"shinbashi": "shimbashi", "musako": "musashikosugi", "nikotama": "futakotamagawa", "yokohamaanex": "yokohama-annex", "sangenchaya": "sangenjaya",
         "sannomiya": "kobe", "kin4cho": "kinshicho", "omotesando": "aoyama", "ginzaseven": "ginza-seven", "kichijyoji": "kichijoji"}
yen = lambda s: int(s.replace(",", "").replace("円", ""))
def pr(sl):
    o = OFF[ALIAS.get(sl, sl)]
    return {"a2": yen(o["2"][1]), "d4": yen(o["4"][0]), "a4": yen(o["4"][1]), "d8": yen(o["8"][0]), "a8": yen(o["8"][1]), "c6": yen(o["6"])}
D = "2026年12月17日に公式サイトで確認"
def plans(sl):
    p = pr(sl); al = f"8時〜22時・平日と土日祝共通。{D}"; dy = f"平日9時〜18時。{D}"
    mk = lambda i, n, c, note: {"id": f"un-{sl}-{i}", "name": n, "membershipFee": None, "price": p[i], "sessionCount": str(c), "numberOfTimes": None, "minutes": 50, "days": 30, "note": note, "isRecommended": False}
    return [mk("a2", "スタンダードプラン 月2回（ALL会員）", 2, al), mk("d4", "スタンダードプラン 月4回（DAY会員）", 4, dy), mk("a4", "スタンダードプラン 月4回（ALL会員）", 4, al),
            mk("d8", "スタンダードプラン 月8回（DAY会員）", 8, dy), mk("a8", "スタンダードプラン 月8回（ALL会員）", 8, al),
            mk("c6", "コミットプラン 月6回（宅配食30食・栄養士サポート込み）", 6, f"8時〜22時・全店舗共通価格。宅配食の送料は別途。{D}")]
st = json.loads(rd("data/stores.json")); mp = {}
for path, x in st.items():
    if not path.startswith("/gyms/undeux/"): continue
    sl = path.split("/")[-1]; x["pricePlans"] = plans(sl)
    x["trialDiscountInfo"] = "体験トレーニングは初めての方に限り無料です（2026年12月17日に公式サイトで確認）。"
    x["updatedAt"] = "2026-12-17T00:00:00.000Z"; mp[path] = pr(sl)["a2"]
    if sl == "yokohama": x["address"] = "神奈川県横浜市西区北幸1-5-4 四谷学院第2ビル2F"
assert len(mp) == 47, len(mp)
dump_like("data/stores.json", st)
for p in ("data/search-index.json", "public/data/search-index.json"):
    s = rd(p)
    for path, v in mp.items():
        s, n = re.subn(r'(\{"p":"' + re.escape(path) + r'",[^{}]*?"mp":)\d+', rf"\g<1>{v}", s); assert n == 1, (p, path, n)
    wr(p, s)
ART = {"city__kawasaki": "kawasaki", "city__kobe": "kobe", "city__nagoya": "nagoya", "city__sendai": "sendai", "city__tachikawa": "tachikawa", "city__yokohama": "yokohama",
  "pref__chiba": "chiba", "pref__fukuoka": "hakata", "pref__hiroshima": "hiroshima", "pref__kyoto": "kyoto", "pref__osaka": "umeda", "pref__tokyo": ("66,800〜69,600円", ""),
  "station__azabu-juban": "azabujuban", "station__chigasaki": "chigasaki", "station__ebisu": "ebisu", "station__fujisawa": "fujisawa", "station__funabashi": "funabashi",
  "station__futakotamagawa": "futakotamagawa", "station__ginza": "ginza", "station__hakata": "hakata", "station__ikebukuro": "ikebukuro", "station__jiyugaoka": "jiyugaoka",
  "station__kashiwa": "kashiwa", "station__kichijoji": "kichijoji", "station__kinshicho": "kinshicho", "station__meguro": "meguro", "station__nishinomiya": "nishinomiya",
  "station__nishishinjuku": "shinjuku", "station__omiya": "omiya", "station__omotesando": "aoyama", "station__sakae": "sakae", "station__sangenjaya": "sangenjaya",
  "station__shibuya": "shibuya", "station__shinjuku": "shinjuku", "station__umeda": "umeda", "station__urawa": "urawa"}
N = " ※2026年12月17日 公式サイトで確認"
def setrow(h, label, val, need=True):
    pat = r'(<th[^>]*>(?:<[^>]+>)*' + label + r'(?:</[^>]+>)*</th>\s*<td[^>]*>)(.*?)(</td>)'
    h, n = re.subn(pat, lambda m: m[1] + val + m[3], h, count=1, flags=re.S)
    assert n or not need, label; return h
def fix(h, price):
    h = setrow(h, "入会金", "公式サイトに記載なし（2026年12月17日確認）")
    # 「コース料金」の行が2つある記事（西宮）は2つ目が回数の行
    h = re.sub(r'(<th[^>]*>)コース料金(</th>\s*<td[^>]*>50分／)', r"\1コース内容\2", h)
    h = setrow(h, "コース料金", f"スタンダードプラン（ALL会員）月8回：{price}（税込）／コミットプラン月6回（宅配食30食・栄養士サポート込み）：79,200円（税込）{N}")
    h = setrow(h, "体験料金", "無料 ※初めての方に限ります")
    h = setrow(h, "コース内容", "50分／月2〜8回", need=False)
    return h
ch = []
for p in sorted(glob.glob("data/article-html/*.html")):
    s = rd(p); parts = re.split(r"(?=<h[23][ >])", s); hit = 0
    for i, h in enumerate(parts):
        m = re.match(r'<h3 id="([^"]*)"', h)
        if not (m and re.search("UNDEUX", m[1]) and "コース料金" in h): continue
        key = p.split("articles__")[1][:-5]; a = ART[key]
        parts[i] = fix(h, a[0] if isinstance(a, tuple) else f"{pr(a)['a8']:,}円"); hit += 1
    if hit: assert hit == 1, (p, hit); wr(p, "".join(parts)); ch.append("/articles/" + key.replace("__", "/"))
assert len(ch) == len(ART), set("/articles/" + k.replace("__", "/") for k in ART) ^ set(ch)
ag = json.loads(rd("data/article-gyms.json"))
for k in ("undeux-superbody", "undeux-superbody-life"):
    v = ag["listed"][k]; v["block"] = fix(v["block"], "59,400〜69,600円（店舗で異なる）".replace("（店舗で異なる）", "")).replace("円（税込）／コミット", "円（税込・店舗で異なる）／コミット", 1)
dump_like("data/article-gyms.json", ag)
lm = json.loads(rd("data/article-lastmod.json"))
for k in ch: assert k in lm, k; lm[k] = max(lm[k], "2026-12-17")
dump_like("data/article-lastmod.json", lm)
print("店舗", len(mp), "記事", len(ch))

# 返金制度：公式サイト（12/17）の表示に記載が無い（HTMLのコメント内にだけ残る）ため、UNDEUX のブロックから外す
def norefund(h):
    h = re.sub(r"\n?・返金(?:保証)?(?:制度)?のあるパーソナルジムを探している[人方]", "", h)
    h = h.replace("トレーニングに必要なものはすべてレンタルでき、返金保証制度もある", "トレーニングに必要なものはすべてレンタルできる")
    h = h.replace("トレーニング時に必要なものはすべてレンタルでき、返金保証制度もあるので、初めての方でも安心して始められます。", "トレーニング時に必要なものはすべてレンタルできます。")
    return re.sub(r"(?<=[。>])[^。<>]*返金[^。<>]*。", "", h)
left = []
for p in sorted(glob.glob("data/article-html/*.html")):
    s = rd(p); parts = re.split(r"(?=<h[23][ >])", s)
    for i, h in enumerate(parts):
        if re.match(r'<h3 id="[^"]*UNDEUX', h):
            parts[i] = norefund(h)
            for m in re.finditer("返金", parts[i]): left.append((p[18:], re.sub(r"<[^>]+>", "¦", parts[i][max(0, m.start() - 160):m.end() + 120])))
    n = "".join(parts)
    if n != s: wr(p, n)
ag = json.loads(rd("data/article-gyms.json"))
for k in ("undeux-superbody", "undeux-superbody-life"):
    b = norefund(ag["listed"][k]["block"]); ag["listed"][k]["block"] = b
    for m in re.finditer("返金", b): left.append((k, re.sub(r"<[^>]+>", "¦", b[max(0, m.start() - 160):m.end() + 120])))
dump_like("data/article-gyms.json", ag)
for x in left: print("残り", x)
