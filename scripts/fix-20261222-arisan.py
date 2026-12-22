#!/usr/bin/env python3
"""2026-12-22 ARISAN FIT：東高円寺店の12月の料金改定を反映。渋谷店ページの旧料金・定休日・終了したコース・銀行振込を公式どおりに"""
import json
D = "2026年12月22日"; O = "2026年12月2日"
F = "data/article-html/articles__brand__arisan-fit.html"; t = open(F, encoding="utf-8").read()
def R(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:60]); t = t.replace(a, b)
R("4ページとも同じ表記で、税抜価格（カッコ内が税込）で表示されています。",
  "東高円寺店は「2026年12月より料金を改定しました」と案内されており、渋谷店・池袋店と金額が異なります。"
  "いずれも税抜価格（カッコ内が税込）で表示されています。")
R("▼キャンペーン価格（公式に", "▼渋谷店・池袋店のキャンペーン価格（公式に")
R("\n\n入会金は50,000円（税込55,000円）で、キャンペーン中は0円",
  "\n\n▼東高円寺店の料金（2026年12月改定）\n・週1回（月4回）：月50,000円（税込55,000円）／週2回（月8回）：月90,000円（税込99,000円）"
  "\n・1回60分あたりは、週1回プランが12,500円（税込13,750円）、週2回プランが11,250円（税込12,375円）です"
  "\n\n入会金は50,000円（税込55,000円）で、キャンペーン中は0円")
i = t.index("※当サイトは以前「本体サイトと渋谷店ページで"); j = t.index("休会後に再開する場合は", i); t = t[:i] + t[j:]
R("通常 月50,000円（税込55,000円）／キャンペーン価格 月44,000円（税込48,400円）</td>",
  "渋谷・池袋：キャンペーン価格 月44,000円（税込48,400円）※通常 月50,000円\n東高円寺：月50,000円（税込55,000円）</td>")
a = "通常 月100,000円（税込110,000円）／キャンペーン価格 月80,000円（税込88,000円）</td>"
R(a, "渋谷・池袋：キャンペーン価格 月80,000円（税込88,000円）※通常 月100,000円\n東高円寺：月90,000円（税込99,000円）</td>")
R("・キャンペーン価格 月80,000円（税込88,000円）（2026年12月2日公式サイト確認）",
  f"・キャンペーン価格 月80,000円（税込88,000円）。東高円寺店は週1回 月50,000円（税込55,000円）・週2回 月90,000円（税込99,000円）（{D}公式サイト確認）")
R(f"以下は{O}に", f"以下は{D}に"); R(f"料金・条件は{O}に", f"料金・条件は{D}に")
R(f"キャンペーン（{O}時点）", f"キャンペーン（{D}時点）"); R(f"{O}時点では「渋谷店5周年", f"{D}時点では「渋谷店5周年")
R(f"表示されています（{O}確認）。キャンペーンは", f"表示されています（{D}確認）。キャンペーンは")
import re
t = re.sub(r'dateTime="2026-12-\d\d">2026\.12\.\d\d', 'dateTime="2026-12-22">2026.12.22', t)
open(F, "w", encoding="utf-8").write(t)
def save(P, fn):
    raw = open(P, encoding="utf-8").read(); o = json.loads(raw)
    for kw in ({"indent": 2}, {"indent": 1}, {"separators": (",", ":")}, {}):
        if json.dumps(o, ensure_ascii=False, **kw) == raw.rstrip("\n"):
            fn(o); open(P, "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, **kw) + ("\n" if raw.endswith("\n") else "")); return
    raise SystemExit("format " + P)
def sup(s):
    x = s["arisan-fit"]; x["surveyedAt"] = D
    k = x["lead"]["items"][1]; link = k[k.rindex("（<a"):] if "（<a" in k else ""
    x["lead"]["items"][1] = ("料金は税抜表示です。渋谷店・池袋店はキャンペーン価格で週1回（月4回）月44,000円（税込48,400円）、"
        "週2回（月8回）月80,000円（税込88,000円）です。<strong>東高円寺店は2026年12月に料金を改定</strong>し、"
        f"週1回が月50,000円（税込55,000円）、週2回が月90,000円（税込99,000円）です（{D}確認）") + link
    for q in x["faqs"]:
        if "税込ですか" in q["q"]: q["a"] = ("公式の料金表は税抜価格で、カッコ内に税込価格が併記されています。週1回プランは、渋谷店・池袋店が月44,000円（税込48,400円）、"
            f"東高円寺店が月50,000円（税込55,000円）です（{D}確認）。")
save("data/brand-supplements.json", sup)
def bp(b):
    b["arisan-fit"].update(price="週1回 月44,000円（税込48,400円・渋谷/池袋のキャンペーン価格）・東高円寺は月50,000円（税込55,000円）", note=f"税抜表示（カッコ内税込）・{D}公式確認")
save("data/brand-price.json", bp)
save("data/article-lastmod.json", lambda l: l.update({"/articles/brand/arisan-fit": "2026-12-22"}))
def st(d):
    s = d["/gyms/arisanfit/shibuya"]; p = s["pricePlans"][:2]
    for x, n, y in zip(p, ("週1回（月4回）プラン", "週2回（月8回）プラン"), (48400, 88000)):
        x.update(name=n, membershipFee=55000, price=y)
    p[0]["note"] = f"食事指導込みです。公式のキャンペーン価格（税込）で、通常は月55,000円です。2026年12月28日までは、先着5名は入会金が0円です（{D}確認）。"
    p[1]["note"] = "食事指導込みです。公式のキャンペーン価格（税込）で、通常は月110,000円です。"
    s["pricePlans"] = p; s["openingHours"] = "9:00~22:00 定休日:木曜日"
    s["paymentMethods"] = [m for m in s["paymentMethods"] if m["paymentMethod"]["category"] != "銀行"]
save("data/stores.json", st)
P = "app/articles/[type]/[slug]/page.tsx"; p = open(P, encoding="utf-8").read(); a = '"/articles/brand/arisan-fit": "2026-12-02",'
assert p.count(a) == 1; open(P, "w", encoding="utf-8").write(p.replace(a, '"/articles/brand/arisan-fit": "2026-12-22", // 2026-12-22: 東高円寺店の料金改定'))
