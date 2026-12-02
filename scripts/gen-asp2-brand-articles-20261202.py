#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASP② のブランド記事（/articles/brand/<slug>）を生成する（2026-12-02。gen-brand-articles-20261202.py と同じ構成）。
   中身は各ブランド公式サイトで 2026-12-02 に確認した事実だけ。口コミは公式サイト掲載の利用者の声を要約（出典URL・閲覧日つき）。
   ASP リンクは未設置：設置予定の位置に <!-- ASP: ... 承認後に設置 --> を残す。cta は公式トップ（sponsored なし）。
   出力: data/article-html/articles__brand__<slug>.html と data/urls-meta.json・data/brand-supplements.json への追記（brand-price には入れない）。"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp2_brand_data_20261202 import B, C  # noqa: E402

D = Path(__file__).resolve().parent.parent / "data"


def a(url, text):
    return f'<a href="{url}" target="_blank" rel="nofollow noopener">{text}</a>'


def table(rows, head=None):
    h = "<thead><tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr></thead>" if head else ""
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table>{h}<tbody>{b}</tbody></table>"


def ul(items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def box(inner):
    return f'<div data-orizm-block-type="Box"><div>{inner}</div></div>'


def body(b, stores):
    asp = f"<!-- ASP: {b['asp']} 承認後に設置 -->"
    s = []
    s.append(f"<h1>{b['title'].split('｜')[0]}</h1>")
    s.append(f"<p>本記事では、{b['name']}の料金・店舗・入会前に確認しておきたい規定と、公式サイトに掲載されている利用者の声を、<strong>{C}に公式サイトで確認した内容</strong>に基づいて整理しています。</p>")
    s.append(box("<p><strong>" + b["short"] + "の料金と特徴</strong></p>" + ul(b["summary"])))
    s.append(asp)
    s.append(f"<p>{a(b['cta'], b['short'] + 'の公式サイトで最新の料金・無料体験を確認する')}</p>")
    s.append(f"<h2>{b['short']}の基本情報</h2>")
    s.append(table(b["basic"]))
    s.append(f"<h2>{b['short']}の料金（公式確認）</h2>")
    s.append(table(b["price_rows"], ["プラン・費用", "金額（税込）", "備考"]))
    s.append(f"<p>{b['price_note']}</p>")
    s.append(f"<h2>{b['short']}の口コミ・評判</h2>")
    s.append(f"<h3>口コミ・評判の確認状況（{C}時点）</h3>")
    s.append(ul(b["kuchikomi_status"]))
    s.append("<h3>公式サイトに掲載されている利用者の声（要約）</h3>")
    s.append(ul(b["voices"]))
    s.append(f"<p>上記は{b['voices_src']}に掲載されている内容を当サイトが要約したものです（{C}閲覧）。公式サイトが選んで掲載している声のため、良い内容が中心である点にご留意ください。当サイトでは口コミの創作はしていません。</p>")
    s.append("<h3>入会前に確認しておくとスムーズな点</h3>")
    s.append(ul(b["check_points"]))
    s.append(f"<h2>{b['short']}の入会・予約変更・返金の規定</h2>")
    s.append(ul(b["contract"]))
    s.append(f"<p>出典：{b['contract_src']}</p>")
    s.append(f"<h2>{b['short']}が向いている方・ほかと比べたい方</h2>")
    s.append(table([["向いている方", "<br>".join("・" + x for x in b["fit_yes"])], ["ほかのジムと比べたい方", "<br>".join("・" + x for x in b["fit_no"])]]))
    if stores:
        s.append(f"<h2>BEST-FITに掲載している{b['short']}の店舗（{len(stores)}店舗）</h2>")
        s.append(ul([f'<a href="{h}">{n}</a>' + (f"（{acc}）" if acc else "") for h, n, acc in stores]))
    s.append(asp)
    s.append(f"<p>{a(b['cta'], b['short'] + 'の公式サイトで店舗・無料体験を確認する')}</p>")
    s.append(f"<p>※料金・店舗・規定は{C}に公式サイトで確認した内容です。変更される場合がありますので、お申し込みの前に公式サイトで最新の情報をご確認ください。</p>")
    return "\n".join(s) + "\n"


def main():
    um = json.loads((D / "urls-meta.json").read_text(encoding="utf-8"))
    sup = json.loads((D / "brand-supplements.json").read_text(encoding="utf-8"))
    st = json.loads((D / "stores.json").read_text(encoding="utf-8"))
    for b in B:
        p = f"/articles/brand/{b['slug']}"
        rows = []
        for k, v in st.items():
            if k.startswith(f"/gyms/{b['store_brand']}/"):
                acc = v.get("access") or ""
                if "公式サイトに記載がありません" in acc:
                    acc = ""
                rows.append((k, f"{b['short']} {v.get('name')}", acc))
        (D / "article-html" / f"articles__brand__{b['slug']}.html").write_text(body(b, rows), encoding="utf-8")
        assert len(b["desc"]) <= 150, (b["slug"], len(b["desc"]))
        um[p] = {"title": b["title"], "desc": b["desc"], "canonical": p, "h1": b["title"].split("｜")[0], "robots": "index, follow"}
        sup[b["slug"]] = {"surveyedAt": C, "sections": [], "faqs": [{"q": q, "a": x} for q, x in b["faqs"]]}
    (D / "urls-meta.json").write_text(json.dumps(um, ensure_ascii=False), encoding="utf-8")
    (D / "brand-supplements.json").write_text(json.dumps(sup, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", len(B))


if __name__ == "__main__":
    main()
