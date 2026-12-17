#!/usr/bin/env python3
"""12:00 成長ルーチン（2026-12-17）：ピラティス＆ジム1to1。
公式（料金・FAQ・店舗一覧・お客様の声）を12/17に再確認。評判記事8本の集計と、コースと都度払いの総額比較を追加する。"""
import json, re
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
C, ISO, OLD = "2026年12月17日", "2026-12-17", "2026年12月1日"
P = "/articles/brand/1to1"
def tb(h, rows):
    return ("<table><thead><tr>" + "".join(f"<th>{i}</th>" for i in h) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")
f = D / "article-html/articles__brand__1to1.html"
h = f.read_text(encoding="utf-8")
def rep(o, n, k=1):
    global h
    assert h.count(o) == k, (h.count(o), o[:60]); h = h.replace(o, n)
# --- 取りやめの断り書き → 評判記事8本の集計
m = re.search(r'<p style="text-align: left">当サイトでは以前、第三者サイトの口コミを傾向.*?</p></div></div>', h, re.S)
assert m and h.count("当サイトでは以前、第三者サイトの口コミを傾向") == 1
H3 = '<h3 style="font-weight:700;font-size:16px;margin:24px 0 8px">'
new = (f'<p style="text-align: left">「ピラティス＆ジム1to1 口コミ」で検索して表示される評判記事のうち、内容を読めた8本を{C}に確認し、取り上げている評価と指摘を本数で数えました。サービスを紹介する目的の記事が中心のため、好意的な内容に偏っている可能性があります。</p></div>\n'
  + tb(["記事に書かれている内容", "本数（8本中）"], [
      ["「3ヶ月通い、食事指導も受けて体重と胴囲が減った」という同じ口コミを引用", "7本"],
      ["「体験時に目的や進め方の説明が分かりやすかった」という同じ口コミを引用", "7本"],
      ["「マンツーマンで続けやすく、姿勢の変化を感じる」という同じ口コミを引用", "4本"],
      ["平日19時以降は予約が取りにくいことがあると説明", "5本"],
      ["悪い口コミは見つからなかったと記載", "3本"],
      ["予約の取りにくさや、マンションの一室への不安を悪い口コミとして掲載", "1本"]])
  + '\n<div class="ui-text-[14px] ui-leading-[1.8]"><p>7本の記事が、Googleマップなどに投稿された同じ口コミを引用していました。記事の本数が多くても、もとになった口コミは少数です。良い評価の中心は、体験時の説明の丁寧さと1対1の指導で、体重や体型の変化は個人の感想のため、同じ結果が得られることを示すものではありません。公式サイトの「お客様の声/成功事例」は画像の掲載のみで、文章の口コミはありません（'
  + f'<a href="https://azure-collaboration.co.jp/voice/" target="_blank" rel="noopener">公式 お客様の声</a>・{C}確認）。</p>'
  + '<p>確認した記事：<a href="https://zerobody.jp/articles/68082/" target="_blank" rel="nofollow noopener">ZERO BODY</a>、<a href="https://cuteness.jpn.org/pilates-gym-1to1/" target="_blank" rel="nofollow noopener">Cultivate cuteness</a>、<a href="https://smdweb.co.jp/pilates/1to1/" target="_blank" rel="nofollow noopener">ピラティスの女神</a>、<a href="https://pilates.arcrea.co.jp/1to1-kuchikomi/" target="_blank" rel="nofollow noopener">Pilates Times</a>、<a href="https://qool.jp/244422" target="_blank" rel="nofollow noopener">QOOL</a>、<a href="https://hotyoga-komachi.jp/pilates/1to1/" target="_blank" rel="nofollow noopener">ホットヨガ小町</a>、<a href="https://pilates-map.jp/one-to-one/" target="_blank" rel="nofollow noopener">ピラティスマップ</a>、<a href="https://beautyreview.wpx.jp/pilatesgym1on1-review/" target="_blank" rel="nofollow noopener">街ピラ</a></p>'
  + '<p>次に、口コミで評価されている点を、公式サイトに記載されている内容と照らし合わせて整理します。</p></div></div>')
h = h[:m.start()] + new + h[m.end():]
rep("低評価の口コミについても、件数と出典を示せる形で確認できていないため、ここでは", "悪い口コミとして挙がっていたのは、予約の取りにくさとマンションの一室であることへの不安の2点でした（評判記事8本中1本）。公式サイトの案内とあわせて、")
# --- コースと都度払いの比較（料金表の直後の注記に続ける）
note = "※上記は2026年12月1日に公式サイトで確認した内容です。"
i = h.index(note); assert h.count(note) == 1
j = h.index("</div></div>", i) + len("</div></div>")
cmp_ = (f'\n<div class="ui-text-[14px] ui-leading-[1.8]">{H3}ダイエットコースと都度払い、同じ回数ならどちらが安いですか</h3>'
  '<p>60分のセッションを同じ回数受けた場合の総額を、公式の料金から計算しました（税込・当サイト計算）。</p></div>\n'
  + tb(["回数", "ダイエットコース", "都度払い60分（9,900円×回数）", "差額"], [
      ["18回（体験当日に入会）", "179,685円（1回あたり約9,983円）", "178,200円", "コースが1,485円高い"],
      ["12回", "—", "118,800円", "—"],
      ["8回", "—", "79,200円", "—"]])
  + '\n<div class="ui-text-[14px] ui-leading-[1.8]"><p>1回あたりの金額はほとんど同じで、コースに回数の割引はありません。違いは、コースに<strong>LINEでの食事指導</strong>が付くことと、2ヶ月で通い切る前提であることです。食事の指導を受けて短期間で取り組みたい方はコース、回数や時期を自分で決めたい方は都度払いが合います。公式サイトには体験当日に入会しない場合（16回）の金額が書かれていないため、後日入会を考えている方は体験時に総額をご確認ください。都度払いは回数券でも購入できますが、回数券の割引の有無は公式サイトに記載がありません。</p></div>')
h = h[:j] + cmp_ + h[j:]
h = h.replace(OLD + "に取りやめ", "@@KEEP@@").replace(OLD, C).replace("@@KEEP@@", OLD + "に取りやめ")
left = [x.start() for x in re.finditer("取りやめ", h)]; print("取りやめ残り", [h[x-120:x+20] for x in left])
for x in ("出典と件数を示せない口コミの傾向の要約は、2026年12月1日に取りやめました。",):
    h = h.replace(x, f"評判記事8本の集計は{C}に行いました。")
assert "取りやめ" not in h
f.write_text(h, encoding="utf-8")
# --- supplements
sp = D / "brand-supplements.json"; sup = json.loads(sp.read_text(encoding="utf-8"))
o = json.loads(json.dumps(sup["1to1"], ensure_ascii=False).replace(OLD, C)); o["surveyedAt"] = C
o["lead"]["items"][2] = (f"評判記事8本を{C}に確認したところ、良い評価は体験時の説明の丁寧さと1対1の指導に集まり、5本が平日19時以降の予約の取りにくさに触れていました。7本が同じ口コミを引用しており、もとになった口コミは少数です")
o["lead"]["items"].insert(2, "60分を18回受ける場合、都度払いの合計は178,200円で、ダイエットコースの179,685円とほぼ同額です。コースにはLINEでの食事指導が付きます（税込・当サイト計算）")
o["faqs"] += [
 {"q": "コースと都度払いはどちらが安いですか？", "a": f"60分を18回受ける場合、都度払いの合計は178,200円（9,900円×18回）、ダイエットコースは179,685円（体験当日の入会で全18回）で、ほとんど差がありません（税込・{C}確認）。コースにはLINEでの食事指導が付くため、食事のサポートが必要かどうかで選ぶ方法があります。"},
 {"q": "友達や家族と一緒に受けられますか？", "a": f"公式のよくある質問では、ペアセッションを希望する場合、同時に2名まで受けられると案内されています（{C}確認）。ペアの料金は記載がないため、申込前にご確認ください。"},
 {"q": "どのくらいのペースで通うとよいですか？", "a": f"公式のよくある質問では週2回が勧められており、生活スタイルや希望に合わせて調整できると案内されています（{C}確認）。2ヶ月のダイエットコースを18回で通う場合、週2回ほどのペースになります。"}]
assert "取りやめ" not in json.dumps(o, ensure_ascii=False)
sup["1to1"] = o; sp.write_text(json.dumps(sup, ensure_ascii=False, indent=1), encoding="utf-8")
# --- price note
bf = D / "brand-price.json"; bt = bf.read_text(encoding="utf-8"); bp = json.loads(bt)
bp["1to1"]["note"] = f"{C} 公式確認"; bp["1to1"]["price"] = bp["1to1"]["price"].replace("60分×16回", "60分×16回、体験当日の入会で全18回")
bf.write_text(json.dumps(bp, ensure_ascii=False, indent=1) + ("\n" if bt.endswith("\n") else ""), encoding="utf-8")
# --- meta
u = D / "urls-meta.json"; um = json.loads(u.read_text(encoding="utf-8")); e = um[P]
e["title"] = "ピラティス＆ジム1to1の口コミ・評判と料金｜評判記事8本を集計【2026年12月】｜BEST-FIT"
e["h1"] = "ピラティス＆ジム1to1の口コミ・評判と料金【2026年12月】"
e["desc"] = "ピラティス＆ジム1to1の評判記事8本を集計しました。体験時の説明と1対1の指導が評価される一方、平日19時以降の予約の取りにくさも挙がっています。2ヶ月コース179,685円と都度払い9,900円の総額比較、18店舗の一覧も公式の情報で整理しています。"
assert len(e["desc"]) <= 150, len(e["desc"])
u.write_text(json.dumps(um, ensure_ascii=False), encoding="utf-8")
lf = D / "article-lastmod.json"
pg = D.parent / "app/articles/[type]/[slug]/page.tsx"
for q in (lf, pg):
    t, n = re.subn(rf'("{P}": ")[0-9-]+', rf"\g<1>{ISO}", q.read_text(encoding="utf-8")); assert n == 1, q; q.write_text(t, encoding="utf-8")
# FAQ定型文：傾向をまとめていないブランド用の言い回しを、1to1だけ実際の内容に合わせる
t = pg.read_text(encoding="utf-8")
a = "a: bsAvg ? `当サイトがGoogleマップの店舗評点"; assert t.count(a) == 1
t = t.replace(a, 'a: prm.slug === "1to1" ? "評判記事8本を当サイトで集計したところ（2026年12月17日）、体験時の説明の分かりやすさと1対1の指導を評価する口コミが多く引用されていました。一方、5本が平日19時以降の予約の取りにくさに触れています。複数の記事が同じ口コミを引用しているため、もとになった口コミの数は多くありません。" : bsAvg ? `当サイトがGoogleマップの店舗評点')
pg.write_text(t, encoding="utf-8"); print("ok")
