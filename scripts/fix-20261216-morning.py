#!/usr/bin/env python3
"""12/16 朝：①駅前筋肉留学GO 銀座店の掲載終了（12/15 宣言の既定案）②WHOEVER 5店の料金・住所を公式に是正 ③ルルト新潟店（felmat 12/15 修正依頼）"""
import json, re
H = "data/article-html/articles__"
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def sub1(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), n, a[:90]); return s.replace(a, b)
def dump_like(p, obj):
    s = rd(p); nl = s.endswith("\n")
    for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
        if json.dumps(json.loads(s), ensure_ascii=False, **kw) == s.rstrip("\n"):
            wr(p, json.dumps(obj, ensure_ascii=False, **kw) + ("\n" if nl else "")); return
    raise SystemExit("format? " + p)
def cut_div(s, i):
    """i にある <div から対応する </div> までを除く"""
    d = 0
    for m in re.compile(r"<(/?)div\b[^>]*>").finditer(s, i):
        d += -1 if m.group(1) else 1
        if d == 0: return s[:i] + s[m.end():], s[i:m.end()]
NAME = "駅前筋肉留学GO 銀座店"
SLUG = "gym-ac7ac5fe"

# ① 銀座記事
p = H + "station__ginza.html"; s = rd(p)
m = re.search(r'<li><a href="#【各線銀座駅徒歩5分】駅前筋肉留学GO 銀座店[^<]*</a></li>', s); s = s[:m.start()] + s[m.end():]
h = s.index('<h3 id="【各線銀座駅徒歩5分】駅前筋肉留学GO')
i = s.rfind('data-orizm-block-type="Box"', 0, h); i = s.rfind("<div", 0, i)
s, removed = cut_div(s, i)
assert removed.count("<h3 ") == 1 and NAME in removed
t0 = s.rfind("<table", 0, s.index("#ekimaekinnnikuryugakugo-ginza")); t1 = s.index("</table>", t0)
t = s[t0:t1]
rows = re.findall(r"<tr.*?</tr>", t, re.S); new = t
for r in rows:
    c = re.findall(r"<t[hd]\b.*?</t[hd]>", r, re.S); assert len(c) == 5, len(c)
    k = r.rfind(c[4]); new = new.replace(r, r[:k] + r[k + len(c[4]):], 1)
s = s[:t0] + new + s[t1:]
s = s.replace("銀座おすすめ18選", "銀座おすすめ17選").replace("優良のパーソナルジム18選", "優良のパーソナルジム17選").replace("18箇所厳選", "17箇所厳選")
assert "筋肉留学" not in s and "18選" not in re.sub(r"<[^>]+>", "", s).split("銀座駅")[0]
wr(p, s)
for p in ("data/urls-meta.json", "data/articles/articles__station__ginza.json"):
    s = rd(p); assert "銀座おすすめ18選" in s; wr(p, s.replace("銀座おすすめ18選", "銀座おすすめ17選"))
um = json.loads(rd("data/urls-meta.json"))
if um.pop(f"/gyms/listed/{SLUG}", None): dump_like("data/urls-meta.json", um); print("urls-meta からも削除")

# ブランド記事
p = H + "brand__ekimaego-go.html"; s = rd(p)
wr(p, sub1(s, f'<li><a href="/gyms/listed/{SLUG}">{NAME}</a>（各線銀座駅徒歩5分）</li>', ""))
p = "scripts/gen-brand-articles-20261015.py"; wr(p, sub1(rd(p), f'"{SLUG}", ', ""))

ag = json.loads(rd("data/article-gyms.json"))
old = ag["listed"].pop(SLUG)
a = ag["perArticle"]["/articles/station/ginza"]; n = len(a)
ag["perArticle"]["/articles/station/ginza"] = [x for x in a if SLUG not in x["href"]]
assert len(ag["perArticle"]["/articles/station/ginza"]) == n - 1
json.dump({"removed": "2026-12-16", "reason": "公式 ekimaego.jp/stores/ に銀座の掲載なし・/store/ginza/ 404（12/12・12/14・12/15・12/16 確認）。12/15 宣言の既定案", "listed": {SLUG: old}, "article_block": removed}, open("data/_closure-removed-20261216.json", "w", encoding="utf-8"), ensure_ascii=False)

# ③ ルルト（listed と新潟記事）
def lul(s, pr):
    s = sub1(s, "身体の専門家である理学療法士が、マンツーマンでPHIピラティスを指導。", "身体の専門家である理学療法士が監修した、マンツーマンのPHIピラティスプログラム。")
    s = sub1(s, "月8回：72,000円", "月4回：38,400円　※その他のコースもあり（月3回 29,700円／月6回 55,800円／月8回 72,000円）")
    s = sub1(s, "12,000円→1,000円 ※キャンペーン", "期間限定 3,000円（45分）※2026年12月16日 公式サイトで確認")
    s = sub1(s, "8回／1ヶ月", "4回／1ヶ月")
    if pr: s = sub1(s, "<p>公式 <a", "<p><strong>【PR】本ページは広告（プロモーション）を含みます。</strong><br><br>公式 <a")
    return s
ag["listed"]["gym-5c3de9f6"]["block"] = lul(ag["listed"]["gym-5c3de9f6"]["block"], True)
dump_like("data/article-gyms.json", ag)
p = H + "pref__niigata.html"; s = rd(p)
i = s.index('<h3 id="【JR新潟駅 車12分】ルルト'); j = s.index("<h3 id=", i + 10)
wr(p, s[:i] + lul(s[i:j], False) + s[j:])

# ② WHOEVER：公式 whoever.jp/course/（全店共通・12/16）
st = json.loads(rd("data/stores.json"))
def plan(pid, name, price, cnt, mins, days, note): return {"id": pid, "name": name, "membershipFee": 33000, "price": price, "sessionCount": cnt, "numberOfTimes": None, "minutes": mins, "days": days, "note": note, "isRecommended": False}
FEE = "入会金は当日入会の場合無料"
for path, x in st.items():
    if not path.startswith("/gyms/whoever/"): continue
    ids = {q["name"]: q for q in x["pricePlans"]}; sl = x["slug"]
    ext = ids["延長コース"]
    x["pricePlans"] = [
        plan(ids["クイックダイエットコース"]["id"], "クイックダイエットコース（2ヶ月）", 198000, "16", 75, 60, FEE),
        plan(f"who-q24-{sl}", "クイックダイエットコース（3ヶ月）", 290400, "24", 75, 90, FEE),
        plan(ids["ベリーショートコース"]["id"], "ベリーショートコース", 114400, "8", 75, 30, FEE),
        plan(ids["スタンダードボディメイクコース"]["id"], "スタンダードボディメイクコース（2ヶ月）", 290400, "16", 105, 60, FEE),
        plan(f"who-s24-{sl}", "スタンダードボディメイクコース（3ヶ月）", 422400, "24", 105, 90, FEE), ext]
    if sl == "kosugi2":
        x["address"] = "神奈川県川崎市中原区新丸子東1丁目982 MOANA静401号"
        x["access"] = "JR武蔵小杉北口から徒歩5分\n東横線新丸子西口から徒歩1分"
    x["updatedAt"] = "2026-12-16T00:00:00.000Z"
dump_like("data/stores.json", st)
for p in ("data/search-index.json", "public/data/search-index.json"):
    s = rd(p); s, n = re.subn(r'("p":"/gyms/whoever/[^}]*?"mp":)92400', r"\g<1>114400", s); assert n == 5, (p, n); wr(p, s)
for f in ("station__musashikosugi", "city__yokohama"):
    p = H + f + ".html"; s = rd(p); i = s.index('WHOEVER', s.index("<h3 id=")); 
    i = [m.start() for m in re.finditer(r'<h3 id="[^"]*WHOEVER', s)][0]; j = s.index("<h3 id=", i + 10)
    b = s[i:j]; b = sub1(b, "168,000円（税込184,800円）", "180,000円（税込198,000円）") if "musashi" in f else sub1(b, "184,800円（税込)", "198,000円（税込）")
    if "musashi" in f:
        b = sub1(b, "武蔵小杉2号店／武蔵小杉3号店／", "武蔵小杉2号店／")
        b = sub1(b, "3店舗", "2店舗")
    b = b.replace("無料キャンペーン中　※入会金はコースにより金額が異なります", "無料キャンペーン中")
    wr(p, s[:i] + b + s[j:])
# lastmod：直した記事だけ
lm = json.loads(rd("data/article-lastmod.json"))
for k in ("station/ginza", "pref/niigata", "station/musashikosugi", "city/yokohama", "brand/ekimaego-go"): assert "/articles/" + k in lm; lm["/articles/" + k] = "2026-12-16"
dump_like("data/article-lastmod.json", lm)
r = rd("public/_redirects"); wr("public/_redirects", r.rstrip("\n") + f"\n/gyms/listed/{SLUG} /articles/station/ginza 301\n")
n = rd("docs/redirects-notes.md"); wr("docs/redirects-notes.md", n.rstrip("\n") + f"\n- 2026-12-16: /gyms/listed/{SLUG} → /articles/station/ginza 301（駅前筋肉留学GO 銀座店：公式の店舗一覧に無し・店舗ページ 404 を12/16確認・12/15 宣言の既定案）\n")
print("ok")
