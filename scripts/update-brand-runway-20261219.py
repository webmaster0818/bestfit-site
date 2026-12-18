#!/usr/bin/env python3
"""0:00 受け皿強化（2026-12-19）：runway。
公式（トップ・料金・恵比寿店・赤坂店・FAQ・特商法・会社概要）を12/19に再確認し、記載は12/2確認時と同じ。
上位の比較・紹介サイトに残る古い数字（営業時間・入会金33,000円・短期集中コース・3店舗）と公式の現行値の照合表、
ポータル2サイトの口コミ欄が0件であること、FAQ3問を追加。"""
import json, re
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
C, ISO, O = "2026年12月19日", "2026-12-19", "2026年12月2日"
S = "runway"; P = f"/articles/brand/{S}"


def a(u, t): return f'<a href="{u}" target="_blank" rel="nofollow noopener">{t}</a>'


def rep(h, pairs):
    for o, n in pairs:
        k = h.count(o); assert k == 1, (k, o[:60]); h = h.replace(o, n)
    return h


TB = ('<div style="overflow-x:auto;margin:12px 0"><table><thead><tr><th>項目</th><th>比較・紹介サイトの記載（更新日）</th><th>公式サイトの現行の記載</th></tr></thead><tbody>'
      '<tr><td>営業時間</td><td>7:00〜22:00（OCEANS・2026/9/16、パーソナルジム.co.jp）、7:00〜21:00（QOOL・2025/4/17）</td><td>記載なし（料金・店舗・FAQの各ページ）</td></tr>'
      '<tr><td>入会金</td><td>「通常33,000円→今なら0円」（OCEANS）、33,000円（QOOL）</td><td>入会金・初期費用なし</td></tr>'
      '<tr><td>短期集中ダイエットコース</td><td>2か月16回224,200円（QOOL）、総額198,000円〜252,000円（FitMap・2021/9/8）、1か月8回98,000円など（OCEANS）</td><td>料金ページに掲載なし。コースはパーソナル・ストレッチ・オンライン・出張の回数券と食事管理サポート</td></tr>'
      '<tr><td>店舗数</td><td>都内3店舗（QOOL）、恵比寿2店舗・赤坂1店舗（FitMap）</td><td>恵比寿店・赤坂店の2店舗</td></tr>'
      '<tr><td>パーソナル8回</td><td>63,630円（OCEANS）</td><td>8回チケット63,360円（1回あたり7,920円）</td></tr>'
      '<tr><td>顧客満足度</td><td>97.8%（OCEANS）</td><td>トップ・料金・店舗・FAQの各ページに記載なし</td></tr>'
      '</tbody></table></div>')

PAIRS = [
 ("<li>当サイトでは、口コミサイト・Googleマップの評点や件数は集計していません。評点の掲載はしていません</li></ul>",
  "<li>当サイトでは、口コミサイト・Googleマップの評点や件数は集計していません。評点の掲載はしていません</li>"
  f"<li>パーソナルジムの検索サイト2つの店舗ページでは、口コミ欄はいずれも0件でした（{a('https://personalgym.co.jp/shop/runway-ebisu/', 'パーソナルジム.co.jp 恵比寿店')}「口コミはまだありません」、{a('https://gymnavi.jp/gym/fitness-space-runway-akasaka', 'ジムナビ 赤坂店')}「まだ口コミはありません」・{C}確認）</li>"
  "<li>比較・紹介サイトに掲載されている口コミの多くは、出典（投稿元・投稿日）が示されていないか、サイト独自のアンケートです。件数と出典を確認できたのは、上記の公式サイトの声6件です</li></ul>"),
 ("<h3>入会前に確認しておくとスムーズな点</h3>",
  f"<h2>比較・紹介サイトの記載と公式サイトの違い（{C}確認）</h2>\n"
  "<p>「Runway ジム 口コミ」「Runway ジム 評判」で上位に表示される比較・紹介サイトには、公式サイトの現行の記載と異なる料金・営業時間が残っています。当サイトで各ページと公式サイトを読み比べた結果です。</p>\n"
  + TB +
  f"\n<p>出典：{a('https://oceans.tokyo.jp/choice/fitness/runway-review', 'OCEANS The Choice')}・{a('https://qool.jp/153428', 'QOOL')}・{a('https://fitmap.jp/magazine/gym/personal/reputation1/55226/', 'FitMap')}・{a('https://personalgym.co.jp/shop/runway-ebisu/', 'パーソナルジム.co.jp')}、公式サイト{a('https://fsrunway.com/plan/', '料金プラン')}・{a('https://fsrunway.com/faq/', 'よくあるご質問')}・{a('https://fsrunway.com/ebisu/', '恵比寿店')}・{a('https://fsrunway.com/akasaka/', '赤坂店')}（{C}確認）。以前の料金体系の情報が残っている可能性があります。申し込みの前に公式サイトの料金をご確認ください。</p>\n"
  "<h3>入会前に確認しておくとスムーズな点</h3>"),
 ("<li>営業時間は公式サイトに記載がないため、無料体験の申し込み時に希望の曜日・時間帯を伝えると予約を進めやすくなります</li>",
  "<li>営業時間は公式サイトに記載がないため、無料体験の申し込み時に希望の曜日・時間帯を伝えると予約を進めやすくなります。比較サイトに載っている「7:00〜22:00」などの時間は、公式サイトでは確認できませんでした</li>"),
]

NEWFAQ = [
 {"q": "Runwayの営業時間は何時から何時までですか？", "a": f"公式サイトの料金・店舗・よくある質問の各ページに営業時間の記載はありません（{C}確認）。比較サイトには「7:00〜22:00」「7:00〜21:00」などの記載がありますが、公式サイトでは確認できませんでした。無料体験の申し込み時に希望の曜日・時間帯を伝えてご確認ください。"},
 {"q": "Runwayに短期集中ダイエットコースはありますか？", "a": f"現在の公式の料金ページには、短期集中ダイエットコースの掲載はありません（{C}確認）。パーソナル・ストレッチ・オンライン・出張の各コースの回数券と、食事管理サポート（月9,900円）が掲載されています。比較サイトに載っている「2か月16回224,200円」などは、以前の料金体系の情報である可能性があります。"},
 {"q": "Runwayの入会金は33,000円ですか？", "a": f"公式の料金ページでは、入会金・初期費用はかからないと記載されています（{C}確認）。比較サイトの一部に「入会金33,000円」と記載されていますが、公式サイトの現行の記載とは異なります。"},
]


def main():
    um = json.loads((D / "urls-meta.json").read_text(encoding="utf-8"))
    sup = json.loads((D / "brand-supplements.json").read_text(encoding="utf-8"))
    lm = (D / "article-lastmod.json").read_text(encoding="utf-8")
    pg = D.parent / "app/articles/[type]/[slug]/page.tsx"; t = pg.read_text(encoding="utf-8")
    F = D / "article-html" / f"articles__brand__{S}.html"
    H0 = F.read_text(encoding="utf-8"); H = rep(H0, PAIRS).replace(O, C)
    assert re.search(r"<h1.*?</h1>", H0, re.S) is None or re.search(r"<h1.*?</h1>", H0, re.S).group(0) in H
    assert re.findall(r"afi-b\.com/[^\"]+", H0) == re.findall(r"afi-b\.com/[^\"]+", H)
    sup[S] = json.loads(json.dumps(sup[S], ensure_ascii=False).replace(O, C)); assert sup[S]["surveyedAt"] == C
    sup[S]["faqs"] += NEWFAQ
    desc = "Runway（ランウェイ）の料金を公式で確認しました。入会金0円、パーソナル60分は都度9,900円・8回券63,360円（税込）。比較サイトに残る営業時間・入会金33,000円・短期集中コースと公式の違い、恵比寿・赤坂の2店舗、公式の声6件を整理しています。"
    assert len(desc) <= 150, len(desc); um[P]["desc"] = desc
    lm, n = re.subn(rf'("{P}": ")[0-9-]+', rf"\g<1>{ISO}", lm); assert n == 1
    t, n = re.subn(rf'("{P}": ")[0-9-]+', rf"\g<1>{ISO}", t); assert n == 1
    F.write_text(H, encoding="utf-8")
    (D / "urls-meta.json").write_text(json.dumps(um, ensure_ascii=False), encoding="utf-8")
    (D / "brand-supplements.json").write_text(json.dumps(sup, ensure_ascii=False, indent=1), encoding="utf-8")
    (D / "article-lastmod.json").write_text(lm, encoding="utf-8"); pg.write_text(t, encoding="utf-8")
    print("ok")


main()
