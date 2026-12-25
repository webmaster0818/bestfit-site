#!/usr/bin/env python3
"""12/25 Getfit（dwing）削除要請への対応（MediaXAI 1585871804868599870・tomomi-2 指揮 1585871961198956565）
①G-PRIME 札幌・MORE FIT 練馬の店舗データを全て削除（店舗詳細URLは「非公開の案内」ページを残す）
②ブランド記事7本（rizap・247workout・exe・goodlife・gymcube・lastyle・outline）から Getfit の点数・件数・集計・引用・リンクと、それを根拠にした結論・FAQ を削除
移行元データ（bestfit-migration/）と git 履歴は消さない。削除した内容は data/_getfit-removed-20261225.json に記録する。
"""
import json, re
H = "data/article-html/articles__"
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def sub1(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), n, a[:100]); return s.replace(a, b)
def dump_like(p, obj):
    s = rd(p); nl = s.endswith("\n")
    for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
        if json.dumps(json.loads(s), ensure_ascii=False, **kw) == s.rstrip("\n"):
            wr(p, json.dumps(obj, ensure_ascii=False, **kw) + ("\n" if nl else "")); return
    raise SystemExit("format? " + p)
def cut_div(s, i):
    d = 0
    for m in re.compile(r"<(/?)div\b[^>]*>").finditer(s, i):
        d += -1 if m.group(1) else 1
        if d == 0: return s[:i] + s[m.end():], s[i:m.end()]

LOG = {"date": "2026-12-25", "reason": "Getfit（dwing）削除要請。MediaXAI 12/25 指示（1585871804868599870）", "stores": {}, "removed": {}}
PATHS = ["/gyms/gprime/sapporo", "/gyms/morefit/nerima"]

# ---- ① 店舗データ ----
st = json.loads(rd("data/stores.json"))
for p in PATHS: LOG["stores"][p] = st.pop(p)
dump_like("data/stores.json", st)

def drop_paths(obj):
    if isinstance(obj, dict):
        return {k: drop_paths(v) for k, v in obj.items() if k not in PATHS}
    if isinstance(obj, list):
        return [drop_paths(x) for x in obj if not (x in PATHS or (isinstance(x, dict) and any(x.get(k) in PATHS for k in ("path", "href", "url", "p"))))]
    return obj
for f in ["data/search-index.json", "public/data/search-index.json", "data/place-reviews.json", "data/_missing-store-reviews.json", "data/_closure-check.json", "data/urls-meta.json", "data/article-gyms.json"]:
    o = json.loads(rd(f)); n = drop_paths(o)
    assert not any(p in json.dumps(n, ensure_ascii=False) for p in PATHS), f
    dump_like(f, n)

vis = json.loads(rd("data/store-visibility.json"))
vis["removed"] = PATHS
vis["_removed説明"] = "removed は店舗データを削除した店舗（12/25 Getfit 削除要請）。店舗データは無いが、同じURLに「非公開の案内」ページだけを出す。"
dump_like("data/store-visibility.json", vis)

# 札幌の記事：G-Prime の紹介欄・目次・料金比較の行を削除し、件数と中央値を直す
p = H + "city__sapporo.html"; s = rd(p)
s = sub1(s, re.search(r'<li><a href="#【南北線中島公園駅徒歩4分】G-Prime / パーソナルジム"[^>]*>【南北線中島公園駅徒歩4分】G-Prime / パーソナルジム</a></li>', s).group(0), "")
h = s.index('<h3 id="【南北線中島公園駅徒歩4分】G-Prime'); i = s.rfind("<div", 0, h)
j = s.index('<h3 id=', h + 10); k = s.rfind("<div", 0, j)
blk = s[i:k]; assert blk.count("<div") == blk.count("</div") and blk.count("<h3 ") == 1 and "<h2" not in blk
LOG["removed"]["articles/city/sapporo 紹介欄"] = blk; s = s[:i] + s[k:]
row = re.search(r'<tr><td[^>]*><a href="#【南北線中島公園駅徒歩4分】G-Prime / パーソナルジム"[^>]*>G-Prime</a></td>.*?</tr>', s, re.S).group(0)
LOG["removed"]["articles/city/sapporo 料金比較の行"] = row; s = sub1(s, row, "")
s = sub1(s, "1回あたり4,675円〜20,488円（中央値9,059円）です。</b>本記事で紹介する18店のうち、公式サイトで料金を確認できた13店を、1回あたりの料金が安い順に並べました。1回1万円未満のジムは8店あります。",
         "1回あたり4,675円〜20,488円（中央値9,025円）です。</b>本記事で紹介する17店のうち、公式サイトで料金を確認できた12店を、1回あたりの料金が安い順に並べました。1回1万円未満のジムは7店あります。")
s = sub1(s, "料金比較（13店・安い順）", "料金比較（12店・安い順）", s.count("料金比較（13店・安い順）"))
s = s.replace("パーソナルジム18選", "パーソナルジム17選").replace("おすすめ18選", "おすすめ17選").replace("18箇所厳選", "17箇所厳選")
s = s.replace("公式サイトで料金を確認できた13店", "公式サイトで料金を確認できた12店")
s = sub1(s, "表の13店のうち9店が中央区にあります。", "表の12店のうち8店が中央区にあります。")
s = sub1(s, "札幌市のパーソナルジム18店の特徴", "札幌市のパーソナルジム17店の特徴")
assert not re.search(r"G-Prime|ジープライム|g-prime", s, re.I) and "18選" not in s and "13店" not in s
wr(p, s)

# 練馬の記事：morefit の紹介欄・目次を削除し、件数を直す
p = H + "city__nerima.html"; s = rd(p)
s = sub1(s, re.search(r'<li><a href="#【各線練馬駅 徒歩2分】morefit 練馬店 / パーソナルジム"[^>]*>【各線練馬駅 徒歩2分】morefit 練馬店 / パーソナルジム</a></li>', s).group(0), "")
h = s.index('<h3 id="【各線練馬駅 徒歩2分】morefit'); i = s.rfind('data-orizm-block-type="Box"', 0, h); i = s.rfind("<div", 0, i)
s, blk = cut_div(s, i); assert blk.count("<h3 ") == 1 and "morefit" in blk
LOG["removed"]["articles/city/nerima 紹介欄"] = blk
s = s.replace("パーソナルジム15選", "パーソナルジム14選").replace("おすすめ15選", "おすすめ14選").replace("15箇所厳選", "14箇所厳選").replace("練馬15選", "練馬14選")
assert not re.search(r"more ?fit|モアフィット", s, re.I) and "練馬15選" not in s
wr(p, s)
for f in ["data/urls-meta.json", "data/articles/articles__city__sapporo.json", "data/articles/articles__city__nerima.json"]:
    s = rd(f); s = s.replace("札幌のパーソナルジムおすすめ18選", "札幌のパーソナルジムおすすめ17選").replace("札幌おすすめ18選", "札幌おすすめ17選").replace("練馬おすすめ15選", "練馬おすすめ14選"); wr(f, s)
import glob
for f in glob.glob(H + "*.html"):
    s = rd(f)
    if "練馬15選" in s: wr(f, s.replace("練馬15選", "練馬14選"))

# ---- ② ブランド記事 ----
bs = json.loads(rd("data/brand-supplements.json"))
def keep(lst, pred):
    out = [x for x in lst if not pred(x)]; return out
gf = lambda x: "Getfit" in json.dumps(x, ensure_ascii=False)
LOG["removed"]["brand-supplements(前)"] = {b: bs[b] for b in ("rizap", "247workout", "exe", "goodlife")}
LOG["removed"]["brand-supplements(前)"] = json.loads(json.dumps(LOG["removed"]["brand-supplements(前)"], ensure_ascii=False))

r = bs["rizap"]["lead"]
r["title"] = "ライザップの料金と口コミの要点(当サイト調べ)"
r["items"] = [
    "BASICプラン2ヶ月(全16回)の総額は入会金込みで<strong>382,800円(税込)</strong>、1回あたり23,925円です(公式料金ページ・2026年11月13日確認)。分割60回の場合は支払総額602,906円になるため、総額で比較することをおすすめします(詳細は本記事下部の「始める前に確認したい制度」)",
    "良い口コミではトレーナーの指導と食事管理、気になる口コミでは料金・トレーナーによる差・勧誘が挙げられています。本記事では、これらの指摘を公式の料金表・よくある質問・返金保証の条件と照合しています",
]

w = bs["247workout"]
w["lead"]["title"] = "24/7ワークアウトの料金と返金制度の要点(当サイト調べ)"
w["lead"]["items"] = keep(w["lead"]["items"], lambda x: x.startswith("<strong>トレーナーと立地の評価が高く"))
w["lead"]["items"][-1] = sub1(w["lead"]["items"][-1], "。Getfitの集計は同サイト経由の入会者に限られ、高評価に偏る可能性があります", "")
w["sections"][3]["items"] = keep(w["sections"][3]["items"], gf)
w["sections"][4]["items"] = keep(w["sections"][4]["items"], gf)
w["faqs"][3]["a"] = sub1(w["faqs"][3]["a"], "たとえばGetfitの24/7Workoutページでは総合評価4.43(口コミ245件、2026年10月17日確認)と掲載されていますが、これは同サイトを経由して入会した方の口コミを同サイトが厳選したものです。", "")

e = bs["exe"]; e["faqs"] = keep(e["faqs"], gf)

g = bs["goodlife"]
g["lead"]["title"] = "GOODLIFE GYMの料金と店舗数の要点(当サイト調べ)"
g["lead"]["items"] = keep(g["lead"]["items"], gf)
g["faqs"][3]["a"] = sub1(g["faqs"][3]["a"], "Getfitに掲載された口コミ16件のうち4件が、トレーナーによる差や担当が日ごとに変わることに触れています。", "")
assert not gf(bs) or all(not gf(bs[b]) for b in ("rizap", "247workout", "exe", "goodlife"))
dump_like("data/brand-supplements.json", bs)

# exe
p = H + "brand__exe.html"; s = rd(p)
s = sub1(s, "<li>比較サイトGetfitに掲載された利用者の口コミ25件では、総合の満足度は5点が17件・4点が7件・3点が1件でした。評価が割れたのは<strong>価格</strong>と<strong>予約の取りやすさ</strong>です</li>", "")
i = s.index("<h3>Getfitに掲載された口コミ25件の集計</h3>"); j = s.index("<h3>公式サイトなどの確認状況")
LOG["removed"]["articles/brand/exe"] = s[i:j]; s = s[:i] + s[j:]
s = sub1(s, "BEST GYM AWARD 2019・2020、Getfit AWARD 2023「価格満足度1位」の受賞表示", "BEST GYM AWARD 2019・2020の受賞表示")
s = sub1(s, "口コミは、出典を確認できた範囲に限って掲載しています。", "口コミの評点・件数の集計は掲載していません。")
assert "getfit" not in s.lower(); wr(p, s)

# goodlife：Getfit の口コミ16件から数えた2つの節（高評価・低評価の口コミ分析）を削除
p = H + "brand__goodlife.html"; s = rd(p)
for a in ["高評価の口コミ分析", "低評価の口コミ分析"]:
    s = sub1(s, re.search(r'<li class="grid gap-\[8px\]"><a href="#GOODLIFE GYMの' + a + r'"[^>]*>\d<!-- -->｜<!-- -->GOODLIFE GYMの' + a + r'</a></li>', s).group(0), "")
def renum(s):
    n = [0]
    def f(m):
        n[0] += 1; return m.group(1) + str(n[0]) + "<!-- -->｜<!-- -->GOODLIFE GYM" + m.group(2)
    return re.sub(r'(hover:underline md:text-\[16px\]">)\d+<!-- -->｜<!-- -->GOODLIFE GYM([のに])', f, s)
s = renum(s)
h1 = s.index('<h2 id="GOODLIFE GYMの高評価の口コミ分析"'); i = s.rfind("<div", 0, h1)
h2 = s.index('<h2 id="GOODLIFE GYMのメリット・デメリット"'); j = s.rfind("<div", 0, h2)
blk = s[i:j]; assert blk.count("<div") == blk.count("</div") and blk.count("<h2") == 2
LOG["removed"]["articles/brand/goodlife"] = blk; s = s[:i] + s[j:]
s = sub1(s, "本記事では、GOODLIFE GYMの料金体系や特徴、口コミサイトに掲載された口コミの傾向を整理し、メリット・デメリットをまとめています。", "本記事では、GOODLIFE GYMの料金体系や特徴を整理し、メリット・デメリットをまとめています。")
s = sub1(s, "これまでの特徴・料金・口コミの傾向をふまえ、", "これまでの特徴・料金をふまえ、")
s = sub1(s, "口コミサイトの口コミでも、トレーナーによる差や担当が日ごとに変わることを指摘する声がありました。", "公式サイトには担当制の有無についての記載がありません。")
assert "getfit" not in s.lower() and "口コミ分析" not in s; wr(p, s)

# gymcube：第三者サイトの表から Getfit の行を削除
p = H + "brand__gymcube.html"; s = rd(p)
row = re.search(r'<tr><td><a href="https://getfit\.jp/[^"]*"[^>]*>Getfit</a></td>.*?</tr>', s, re.S).group(0)
LOG["removed"]["articles/brand/gymcube"] = row; s = sub1(s, row, "")
assert "getfit" not in s.lower(); wr(p, s)

# lastyle・outline：Getfit AWARD の受賞表示への言及を削除
p = H + "brand__lastyle.html"; s = rd(p)
s = sub1(s, "公式サイトにはGetFitAWARD「女性に選ばれているパーソナルジム1位」の受賞も掲載されています（受賞年の明記は確認できず）。", "")
assert "getfit" not in s.lower(); wr(p, s)
p = H + "brand__outline.html"; s = rd(p)
s = sub1(s, "Getfit Awardでは「入会者満足度 第1位（2021年）」「女性に選ばれるパーソナルジム 第1位（2023・2024年）」を受賞したと公式サイトで案内されています（受賞歴・店舗数・料金は2026年12月17日に公式サイトで確認）。", "（店舗数・料金は2026年12月17日に公式サイトで確認）")
assert "getfit" not in s.lower(); wr(p, s)

json.dump(LOG, open("data/_getfit-removed-20261225.json", "w", encoding="utf-8"), ensure_ascii=False)
print("ok")

# 追記：札幌の description（urls-meta）の件数と中央値も直す（初回実行後に追加・単独でも実行可）
s = rd("data/urls-meta.json")
a = "札幌市のパーソナルジム18店を紹介しています。2026年12月17日に公式サイトで料金を確認できた13店を、1回あたりの安い順に並べました。相場は1回4,675円〜20,488円（中央値9,059円）"
if a in s:
    wr("data/urls-meta.json", sub1(s, a, "札幌市のパーソナルジム17店を紹介しています。2026年12月17日に公式サイトで料金を確認できた12店を、1回あたりの安い順に並べました。相場は1回4,675円〜20,488円（中央値9,025円）"))

# 追記2：EXE の description から Getfit の口コミ25件の集計を削除（ライザップ・24/7 の title は app/articles/[type]/[slug]/page.tsx で修正）
s = rd("data/urls-meta.json")
a = "パーソナルジムEXE（駒沢大学店・都立大学店）の口コミ25件を集計しました。評価が割れたのは価格と予約です。60分4回44,000円〜・40分4回26,400円〜の料金、6つの保証制度、営業時間も公式で確認しています。"
if a in s:
    wr("data/urls-meta.json", sub1(s, a, "パーソナルジムEXE（駒沢大学店・都立大学店）についてまとめました。60分4回44,000円〜・40分4回26,400円〜の料金、6つの保証制度、営業時間を公式で確認しています。"))
