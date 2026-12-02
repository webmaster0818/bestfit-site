#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASP② の新規掲載ジムをエリア記事の掲載ジム欄の末尾に1件ずつ追加する（2026-12-02）。
   - 六本木（15選→16選）：Gym gym 六本木（公式 gymgym.net・2026-12-02 確認）
   - 梅田（16選→17選）：Deat-workout 梅田店（公式 deatworkout.com・2026-12-02 確認）
   既存の掲載ジム欄（施主自筆）は一切変えない。ブロックの型は QUICK PERSONAL 千葉駅前店（2026-10-27 追加）と同じ。
   ASP リンクは未設置（<!-- ASP: ... --> を設置予定位置に残す）。掲載順ルール（11/12）：アフィ設定前のため既存の非アフィ掲載の後ろ（問い合わせ掲載より前）。
   N選 は title（urls-meta）・h1・目次・h2・本文「N箇所」・twitter:title・他記事からのリンク文言（「六本木15選」）をそろえる。"""
import json, random, re, string
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
rnd = random.Random(202612021)


def bid():
    return "".join(rnd.choice(string.ascii_letters + string.digits) for _ in range(12))


TH = 'class="ui-border ui-border-[#D9D9D9] ui-whitespace-nowrap ui-bg-[#EFEFEF] md:ui-px-6 ui-px-4 ui-py-2 ui-text-start ui-text-[14px] ui-font-bold ui-leading-[1.4] ui-tracking-[0.08em] md:ui-min-w-72 ui-w-[30%]"'
TD = 'class="ui-border ui-border-[#D9D9D9] ui-whitespace-pre-line md:ui-px-6 ui-px-6 ui-py-2 ui-text-[14px] ui-leading-[1.4] ui-tracking-[0.08em] ui-w-[70%]"'
TXT = ('class="ui-text-[14px] ui-leading-[1.8] ui-tracking-[0.08em] ui-text-[#333333] ui-whitespace-pre-line [overflow-wrap:anywhere] '
       '[&amp;_u]:ui-underline [&amp;_u]:ui-decoration-[#FFD00033] [&amp;_u]:ui-decoration-solid [&amp;_u]:ui-decoration-[0.8em] '
       '[&amp;_u]:ui-underline-offset-[-0.25em] [&amp;_u]:[text-decoration-skip-ink:none] [&amp;_u]:selection:ui-underline '
       '[&amp;_u]:selection:ui-decoration-[#FFD00033] [&amp;_u]:selection:ui-decoration-solid [&amp;_u]:selection:ui-decoration-[0.8em] '
       '[&amp;_u]:selection:ui-underline-offset-[-0.25em] [&amp;_u]:selection:[text-decoration-skip-ink:none]"')
H3 = ('class="ui-leading-[1.4] ui-tracking-[0.08em] ui-relative ui-pb-[12px] ui-border-b-[4px] ui-border-[#EFEFEF] ui-text-[#333333] ui-font-bold '
      'ui-text-[16px] md:ui-text-[22px] before:ui-content-[counter(heading2)&#x27;-&#x27;counter(heading3)&#x27;｜&#x27;] [counter-increment:heading3] [counter-set:heading4_heading5]"')
H3BAR = '<span class="ui-bg-gradient-to-r ui-from-[rgba(25,112,252,0.99)] ui-to-[rgba(51,184,255,1)] ui-absolute ui-bottom-[-4px] ui-left-0 ui-w-[80px] ui-h-[4px]"></span>'
H4 = 'class="ui-leading-[1.4] ui-tracking-[0.08em] [counter-set:recommended-list] ui-relative ui-pb-[2px] ui-pl-[16px] ui-text-[#333333] ui-font-bold ui-text-[14px] md:ui-text-[18px]"'
H4BAR = '<div class="ui-absolute ui-left-0 ui-top-0 ui-bottom-0 ui-w-[4px] ui-rounded-l-[2px]" style="background:linear-gradient(180deg, #008BD6 0%, #1970FC 100%)"></div>'
TOC_A = 'class="leading-1.6 w-fit text-[12px] tracking-[0.08em] hover:underline md:text-[14px]"'


def u(x):
    return f'<strong><u class="best-fit-underline">{x}</u></strong>'


def h4(text):
    return (f'<div class="ui-my-[16px] md:ui-mt-[32px]" data-orizm-block-id="{bid()}" data-orizm-block-type="Heading">'
            f'<h4 id="{text}" {H4}>{H4BAR}<span data-orizm-text-property="children">{text}</span></h4></div>')


def block(g):
    rows = "".join(f"<tr><th {TH}>{k}</th><td {TD}>{v}</td></tr>" for k, v in g["table"])
    return (f'<div class="" data-orizm-block-id="{bid()}" data-orizm-block-type="Box"><div class=""><div data-orizm-slot-id="children">'
            f'<div class="ui-my-[16px] md:ui-my-[32px]" data-orizm-block-id="{bid()}" data-orizm-block-type="Heading">'
            f'<h3 id="{g["heading"]}" {H3}><span data-orizm-text-property="children">{g["heading"]}</span>{H3BAR}</h3></div>'
            f'<div class="" data-orizm-block-id="{bid()}" data-orizm-block-type="Text"><div {TXT}>'
            f'<p style="text-align: left">{g["asp"]}公式 <a target="_blank" rel="noopener noreferrer nofollow" href="{g["url"]}">{g["url"]}</a> <br><br>{g["text"]}</p></div></div>'
            + h4("こんな人におすすめ")
            + f'<div class="ui-my-[8px]" data-orizm-block-id="{bid()}" data-orizm-block-type="RecommendedListItem">'
            f'<div class="ui-grid ui-gap-y-[8px] ui-justify-start ui-px-[20px] md:ui-px-[24px] ui-py-[16px] ui-rounded-[2px] ui-bg-[#EFEFEF]">'
            f'<div class="ui-whitespace-pre-line ui-flex ui-font-bold ui-text-[14px] md:ui-text-[16px] ui-leading-[1.4] ui-tracking-[0.08em] items-center"><span data-orizm-text-property="title"></span></div>'
            f'<p class="ui-whitespace-pre-line ui-text-[12px] md:ui-text-[14px] ui-leading-[1.8] ui-tracking-[0.1em]"><span data-orizm-text-property="description">'
            + "\n".join("・" + x for x in g["rec"]) + '</span></p></div></div>'
            + h4("料金／コース内容／形式")
            + f'<div class="" data-orizm-block-id="{bid()}" data-orizm-block-type="Table"><div class=""><table class="ui-w-full"><tbody>{rows}</tbody></table></div></div>'
            '</div></div></div>')


C = "2026年12月2日"
GYMS = [
    dict(
        article="roppongi", area="六本木", old=15, href="/gyms/gymgym/roppongi", name="Gym gym 六本木",
        heading="【各線六本木駅 徒歩7分】Gym gym 六本木 / パーソナルジム",
        asp="<!-- ASP: A8 s00000027464001 承認後に設置 -->", url="https://gymgym.net/",
        text=("Gym gym（ジーワイエム ジム）は、2025年10月設立の株式会社 Gym gymが六本木で運営する、" + u("完全個室のプライベートパーソナルジム") + "です。"
              "トレーニング中にほかの利用者と顔を合わせることはなく、筋力トレーニングのほか、キックボクシングやストレッチなど、その日のコンディションに合わせたメニューを提案しています。\n\n"
              "料金は" + u("入会金0円") + "で、チケットプラン（16回・32回・48回）と月額プラン（月4回・月6回・月8回）から選べます。"
              "トレーニングウェア上下・シューズ・ソックス・タオル・ミネラルウォーター・プロテインは無料で、個室のシャワールームとパウダースペースを備えているため、"
              f"仕事の前後や会食の前にも手ぶらで通えます（{C} 公式確認）。"),
        rec=["六本木で、ほかの利用者と顔を合わせない完全個室のジムを探している人", "仕事帰りや会食の前に、手ぶらで通いたい人",
             "入会金をかけずに、回数券や月額制で始めたい人", "筋力トレーニングに加えて、キックボクシングで体を動かしたい人"],
        table=[("入会金", "0円"),
               ("コース料金", "チケット16回（＋特典1回）：スタンダード176,000円／エグゼクティブ211,200円\n月額 月4回：スタンダード48,400円／エグゼクティブ57,200円\n※いずれも税込・通常価格。2026年12月31日までの初回契約は10%OFF"),
               ("体験料金", "無料"),
               ("営業時間", "9:00〜21:00（年中無休）"),
               ("コース内容", "60分／16回・32回・48回のチケット、または月4回・月6回・月8回の月額制"),
               ("形式", "完全個室／マンツーマン指導")],
    ),
    dict(
        article="umeda", area="梅田", old=16, href="/gyms/deatworkout/umeda", name="Deat-workout 梅田店",
        heading="【大阪メトロ谷町線中崎町駅 徒歩5分】Deat-workout 梅田店 / パーソナルジム",
        asp="<!-- ASP: もしも 3745 承認後に設置 -->", url="https://deatworkout.com/",
        text=("Deat-workout（ディートワークアウト）は、梅田駅から徒歩8分・中崎町駅から徒歩5分の場所にある、" + u("女性専用・完全個室のパーソナルジム") + "です。"
              "会員の9割が初心者と公式に記載されており、NSCA-CPTの資格を持つ代表トレーナーのもと、一人ひとりに合わせたメニューでトレーニングを進めます。\n\n"
              "体験メニューは、無料カウンセリング（30分）のほか、" + u("3回トライアル体験（60分×3回）9,980円") + "、初心者向けのパーソナルトレーニング体験（60分）2,980円から選べます。"
              f"ウェアは無料でレンタルでき、シャワールーム・パウダールームやトレーニング後のプロテインも用意されているため、仕事帰りや買い物のついでにも通えます（{C} 公式確認）。"),
        rec=["女性専用・完全個室で、人目を気にせずトレーニングしたい人", "運動経験が少なく、初心者向けの進め方で始めたい人",
             "入会前に3回まで体験して、自分に合うか確かめたい人", "中崎町駅・梅田駅周辺で、手ぶらで通えるジムを探している人"],
        table=[("入会金", "公式サイトに記載がありません"),
               ("コース料金", "公式サイトに掲載がありません（16回・約2ヶ月以上のプランを無料カウンセリングで案内。コース料金以外の追加費用はないと記載）"),
               ("体験料金", "無料カウンセリング（30分）0円／3回トライアル体験（60分×3回）9,980円／初心者パーソナルトレーニング体験（60分）2,980円\n※いずれも税込"),
               ("営業時間", "11:00〜21:00（完全予約制・不定休）"),
               ("コース内容", "60分／短期プラン（2〜3ヶ月が目安）・長期プラン（半年〜1年が目安）"),
               ("形式", "女性専用／完全個室／マンツーマン指導")],
    ),
]


def main():
    um = json.loads((D / "urls-meta.json").read_text(encoding="utf-8"))
    ag = json.loads((D / "article-gyms.json").read_text(encoding="utf-8"))
    for g in GYMS:
        p = f"/articles/station/{g['article']}"
        f = D / "article-html" / f"articles__station__{g['article']}.html"
        t = f.read_text(encoding="utf-8")
        if g["heading"] in t:
            print("skip (already)", p)
            continue
        old, new = g["old"], g["old"] + 1
        rows = ag["perArticle"][p]
        assert len(rows) == old, (p, len(rows))
        last = rows[-1]["heading"]
        # 1) 本文：最後の掲載ジムのボックスの直後に追加
        i = t.find(f'<h3 id="{last}"') if f'<h3 id="{last}"' in t else None
        if i is None:
            # 見出しの id は空白の数が perArticle と違うことがある
            m = [mm for mm in re.finditer(r'<h3 id="([^"]+)"', t) if re.sub(r"\s+", " ", mm.group(1)).strip() == last]
            i = m[0].start()
        b = t.rfind('data-orizm-block-type="Box"', 0, i)
        b = t.rfind("<div", 0, b)
        depth = 0
        for mm in re.finditer(r"<div\b|</div>", t[b:]):
            depth += -1 if mm.group() == "</div>" else 1
            if depth == 0:
                e = b + mm.end()
                break
        t = t[:e] + block(g) + t[e:]
        # 2) 目次：最後の掲載ジムの li の直後
        j = [mm for mm in re.finditer(r'<li><a href="#([^"]+)"[^>]*>[^<]*</a></li>', t) if re.sub(r"\s+", " ", mm.group(1)).strip() == last]
        assert len(j) == 1, (p, len(j))
        k = j[0].end()
        t = t[:k] + f'<li><a href="#{g["heading"]}" {TOC_A}>{g["heading"]}</a></li>' + t[k:]
        # 3) N選・N箇所
        a0 = g["area"]
        reps = [(f"パーソナルジム{a0}おすすめ{old}選", f"パーソナルジム{a0}おすすめ{new}選"),
                (f"{a0}で人気のおすすめ・優良のパーソナルジム{old}選", f"{a0}で人気のおすすめ・優良のパーソナルジム{new}選"),
                (f"おすすめのパーソナルジムを{old}箇所厳選", f"おすすめのパーソナルジムを{new}箇所厳選"),
                (f"{a0}{old}選</", f"{a0}{new}選</")]
        for x, y in reps:
            t = t.replace(x, y)
        f.write_text(t, encoding="utf-8")
        # 4) urls-meta title / twitter:title / perArticle
        um[p]["title"] = um[p]["title"].replace(f"おすすめ{old}選", f"おすすめ{new}選")
        jf = D / "articles" / f"articles__station__{g['article']}.json"
        js = jf.read_text(encoding="utf-8").replace(f"パーソナルジム{a0}おすすめ{old}選", f"パーソナルジム{a0}おすすめ{new}選")
        jf.write_text(js, encoding="utf-8")
        rows.append({"heading": g["heading"], "href": g["href"], "name": g["name"]})
        # 5) 他記事のリンク文言（例：「六本木15選」→ /articles/station/roppongi へのリンクだけ）
        pat = re.compile(r'(href="' + re.escape(p) + r'"[^>]*>(?:<[^>]+>)*[\s　]*)' + re.escape(f"{a0}{old}選"))
        for of in (D / "article-html").glob("*.html"):
            s = of.read_text(encoding="utf-8")
            s2 = pat.sub(lambda mm: mm.group(1) + f"{a0}{new}選", s)
            if s2 != s:
                of.write_text(s2, encoding="utf-8")
                print("  link text:", of.name)
        print("added", p, old, "->", new)
    (D / "urls-meta.json").write_text(json.dumps(um, ensure_ascii=False), encoding="utf-8")
    (D / "article-gyms.json").write_text(json.dumps(ag, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
