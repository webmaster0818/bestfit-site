import type { Metadata } from "next";
import Link from "next/link";
import StoreLink from "@/components/StoreLink";
import { unlinkHiddenStores } from "@/lib/store-visibility";
import { articleHtml, metaFor, urlMeta, brandPrice, brandPriceSlugs, areaArticleSiblings, areaArticleData, articleGyms, brands, stores, taxonomies, fit24Stores, brandSupplements, featurePathForTag, brandArticleForGymName } from "@/lib/data";

// brand-price.json に料金データの無い 2026-10-15 新設のブランド記事
const EXTRA_BRAND_ARTICLES = [
  { slug: "furdi", name: "FÜRDI" },
  { slug: "amazones", name: "Amazones" },
  { slug: "ekimaego-go", name: "駅前筋肉留学GO" },
  { slug: "bbb", name: "トリプルB(BBB)" },
  { slug: "tokiel", name: "TOKIEL" },
  { slug: "dee-gym", name: "Dee GYM" },
  { slug: "hper", name: "HPER" },
  { slug: "mybodylabo", name: "MY BODY LABO" },
  // 2026-11-28: 11/27 提携の複数店舗ブランド
  { slug: "applegym", name: "Apple GYM" },
  { slug: "t-balance", name: "T-BALANCE" },
  { slug: "evigym", name: "eviGym" },
  { slug: "gymcube", name: "GYM CUBE" },
  { slug: "workoutholic", name: "WORKOUTHOLIC" },
  { slug: "exe", name: "EXE" },
  { slug: "calorie-trade-japan", name: "CALORIE TRADE JAPAN" },
  // 2026-12-01: ブランド名の検索が店舗ページに分散していたための受け皿（16:00 遅れ挽回）
  { slug: "fit-place24", name: "FIT PLACE24" },
  // 2026-12-02: ブランド名の検索が店舗ページに分散していたための受け皿（16:00 遅れ挽回）
  { slug: "rhino-gym", name: "ライノジム" },
  { slug: "space-gym", name: "SPACE GYM" },
  // 2026-12-02: ASP② 新規掲載（ASP 承認後にリンク設置）
  { slug: "runway", name: "Runway" },
  { slug: "repupgym", name: "REP UP GYM" },
  { slug: "estretch", name: "E-STRETCH GYM" },
  { slug: "dandyhouse", name: "ダンディハウス PERSONAL GYM" },
  // 2026-12-03: 12/02 に提携リンクを設置したブランドの受け皿（12:00 成長ルーチン B）
  { slug: "gyms", name: "GYMS" },
  { slug: "bct", name: "BCT" },
  { slug: "sustina", name: "サスティナ" },
  // 2026-12-03: ブランド名の検索が店舗ページに分散していたための受け皿（16:00 遅れ挽回）
  { slug: "stream", name: "STREAM" },
  { slug: "w2", name: "W2" },
  // 2026-12-11: 12/10 にもしも 4751 を設置した YARD の受け皿（12:00 成長ルーチン B）
  { slug: "yard", name: "YARD（ヤード）" },
  // 2026-12-14: ASP 承認済み・紹介ページなしの8ブランドを新設（make_page・公式確認）
  { slug: "celestia", name: "Celestia（セレスティア）" },
  { slug: "dee-pilates", name: "Dee Pilates（ディーピラティス）" },
  { slug: "bodymakers", name: "BodyMakers'（ボディメーカーズ）" },
  { slug: "tough-brawn", name: "tough brawn（タフブローン）" },
  { slug: "studio-kompas", name: "STUDIO KOMPAS（スタジオコンパス）" },
  { slug: "e9th", name: "E9th PRIVATE GYM" },
  { slug: "base-body", name: "base BODY（ベースボディ）" },
  { slug: "fis-ladys", name: "fis.lady's（フィスレディース）" },
  // 2026-12-15: ASP 承認済み（もしも 3209）・紹介ページなしの CLOUD GYM を新設（make_page・公式確認）
  { slug: "cloud-gym", name: "CLOUD GYM（クラウドジム）" },
  // 2026-12-15: 掲載ブランドで記事が無かった3つ（kwexp 20:00 の回・公式確認）
  { slug: "rizapwoman", name: "RIZAP WOMAN（ライザップウーマン）" },
  { slug: "rebornmyself", name: "Reborn myself（リボーンマイセルフ）" },
  { slug: "exercisecoach", name: "エクササイズコーチ" },
  // 2026-12-16: 掲載ブランドで記事が無かった WHOEVER（kwexp 深夜4時の回・公式確認）
  { slug: "whoever", name: "WHOEVER（フーエバー）" },
  // 2026-12-16: 掲載ブランドで記事が無かった5つ（kwexp 20:00 の回・公式確認）
  { slug: "realworkout", name: "REAL WORKOUT（リアルワークアウト）" },
  { slug: "revina", name: "ReViNa（レビナ）" },
  { slug: "gos", name: "GO'S GYM（ゴーズジム）" },
  { slug: "karada-besta", name: "KARADA BESTA（カラダビスタ）" },
  { slug: "bosty", name: "BOSTY（ボスティ）" },
  // 2026-12-17: 掲載ブランドで記事が無かった5つ（kwexp 深夜2時の回・公式確認）
  { slug: "ezil", name: "EZIL（エジル）" },
  { slug: "nextbody", name: "NEXTBODY（ネクストボディ）" },
  { slug: "deed", name: "DEED" },
  { slug: "peachgym", name: "PEACH GYM（ピーチジム）" },
  { slug: "blue-fitness24", name: "BLUE FITNESS24（ブルーフィットネス24）" },
  // 2026-12-17: 掲載ブランドで記事が無かった3つ（kwexp 20:00の回・公式確認）
  { slug: "bazooka", name: "STUDIO BAZOOKA（スタジオバズーカ）" },
  { slug: "limit", name: "パーソナルジムLIMIT（リミット）" },
  { slug: "reset", name: "RESET（リセット）" },
  // 2026-12-18: kwexp 深夜2時の回（公式確認）
  { slug: "bodydesigngym", name: "Body Design GYM（ボディーデザインジム）" },
  // 2026-12-22: kwexp 20:00の回（公式確認）
  { slug: "fang", name: "FANG（ファング）" },
  { slug: "chancegym", name: "CHANCE GYM（チャンスジム）" },
  { slug: "blueoceangym", name: "Blue Ocean Gym（ブルーオーシャンジム）" },
  { slug: "switchbody", name: "SWITCH BODY（スイッチボディ）" },
  { slug: "bodystoic", name: "BODY STOIC（ボディストイック）" },
  // 2026-12-23: kwexp 20:00の回（公式確認）
  { slug: "alesco", name: "Alesco（アレスコ）" },
  { slug: "revia", name: "REVIA（レヴィア）" },
  { slug: "exeed", name: "EXEED（エクシード）" },
  { slug: "chart", name: "CHART（チャート）" },
  { slug: "soragym", name: "SORAGYM（ソラジム）" },
];
import PageHero from "@/components/PageHero";
import ArticleEnhancer from "@/components/ArticleEnhancer";
import DataAreaArticle from "@/components/DataAreaArticle";
import CurvesFinder from "@/components/CurvesFinder";
import fs from "node:fs";
import path from "node:path";

export const dynamicParams = false;

export function generateStaticParams() {
  return Object.keys(urlMeta())
    .filter((p) => /^\/articles\/[^/]+\/[^/]+$/.test(p))
    .map((p) => {
      const seg = p.split("/");
      return { type: seg[2], slug: seg[3] };
    });
}

function pagePath(prm: { type: string; slug: string }) {
  return `/articles/${prm.type}/${prm.slug}`;
}

// description は160字以内に収める。長い順に「定型の後半文→note の括弧書き→入会金」を外す(料金と確認日は必ず残す)
function brandDesc(bp: { name: string; price: string; join?: string; note: string }) {
  const noteShort = bp.note.split(/[（(]/)[0].trim();
  const joinPart = bp.join ? "・" + bp.join : "";
  const head = (note: string, join: string) => `${bp.name}の料金は${bp.price}${join}（${note}）。`;
  const cands = [
    head(bp.note, joinPart) + "月額・入会金の一覧、口コミ・評判、他社との料金比較、キャンペーン情報まで、実際にお支払いいただく総額をもとに解説します。",
    head(bp.note, joinPart),
    head(noteShort, joinPart),
    head(noteShort, ""),
  ];
  return cands.find((d) => d.length <= 160) ?? cands[cands.length - 1];
}

export async function generateMetadata({ params }: { params: Promise<{ type: string; slug: string }> }): Promise<Metadata> {
  const p = pagePath(await params);
  const m = metaFor(p);
  const bslug = p.startsWith("/articles/brand/") ? p.split("/").pop()! : null;
  const bp = bslug ? brandPrice(bslug) : null;
  if (!m) return {};
  // 料金intentが最大流入(curves料金67k imp等)→titleに実額を前出しでCTR回収
  // fit24=全118店舗実査(2026-08-02)を訴求(「fit24 料金」pos5.3のtop3奪取・公式が一覧を出していない空白)
  // curves: 「カーブス 料金 月額」群が10〜13位・0クリック(GSC 10/17〜21)→公式3プランの実額をtitleに前出し(2026-10-24)
  const brandTitle = bslug === "curves"
    // 2026-11-15: 「カーブス 口コミ」147表示・14.2位(GSC 10/16〜11/12)。上位はみん評(件数・平均点)→自社のGoogleマップ集計をtitleに追加
    ? `カーブスの料金は月額いくら？店舗7,150円〜・入会金16,500円(税込)｜口コミはGoogle2.3万件で平均4.46【2026年11月】｜BEST-FIT`
    // 口コミ・評判の語で11位以下が続く4ブランド(GSC 10/14〜11/10)→titleの先頭を口コミ・評判に(2026-11-13)
    : bslug === "rizap"
    ? `ライザップ(RIZAP)の口コミ・評判｜第三者448件の評価4.5・価格3.07と総額382,800円〜【2026年11月】｜BEST-FIT`
    : bslug === "247workout"
    ? `24/7ワークアウトの口コミ・評判｜第三者245件の評価4.43・月4回33,000円〜と返金条件【2026年11月】｜BEST-FIT`
    : bslug === "drtraining"
    ? `Dr.トレーニングの口コミ・評判｜マイベスト検証スコア4.67は37ジム中最高・都度払い60分9,900円〜【2026年12月】｜BEST-FIT`
    : bslug === "b-concept"
    ? `B-CONCEPTの口コミ・評判｜公式19店舗・太もも総額179,685円と返金制度【2026年11月】｜BEST-FIT`
    // furdi は brand-price に無いため urls-meta の title を使う(2026-11-14 に口コミ・評判の形へ更新)
    : bslug === "nexus"
    ? `NEXUSパーソナルジムの口コミ・評判｜現行料金は月18,000円〜・旧料金との違いと68店舗【2026年12月】｜BEST-FIT`
    : bslug === "rat"
    ? `Ratの口コミ・評判｜8回コースの料金と返金保証の対象条件・34店舗【2026年12月】｜BEST-FIT`
    : bslug === "fit24"
    ? `FIT24の料金｜全118店舗の月会費を実査【2026年8月】割引・退会方法まで｜BEST-FIT`
    : bp ? `${bp.name}の料金｜月額・入会金・口コミ・評判を比較【2026年】｜BEST-FIT` : m.title;
  if (bslug === "chocozap") {
    return {
      title: { absolute: "チョコザップの料金｜月額3,278円(税込)・入会金0円【2026年8月】年額プランの注意点・解約方法まで｜BEST-FIT" },
      description: "チョコザップ(chocoZAP)の料金は月額3,278円(税込)。入会金・事務手数料は2025年4月1日から無料です(公式FAQ確認)。年額プラン32,780円の注意点(休会不可・再入会金3,000円)、初月日割り、清掃協力で安くなるフレンドリー会員、解約・休会の手順まで2026年8月2日の公式確認情報で解説します。",
      alternates: m.canonical ? { canonical: m.canonical } : undefined,
    };
  }
  if (bslug === "fit24") {
    return {
      title: { absolute: brandTitle },
      description: `FIT24の月会費を全118店舗の公式ページで実査(2026年8月2日)。111店舗は月6,980円(税込7,678円)・7店舗のみ7,480円。家族3,980円・U22 4,980円・高校生は親権者会員なら0円。入会金なし(事務手数料2,200円)・割引・退会/休会方法まで一覧で解説します。`,
      alternates: m.canonical ? { canonical: m.canonical } : undefined,
    };
  }
  return {
    title: { absolute: brandTitle },
    description: bp ? brandDesc(bp) : m?.desc,
    alternates: m.canonical ? { canonical: m.canonical } : undefined,
  };
}

export default async function ArticlePage({ params }: { params: Promise<{ type: string; slug: string }> }) {
  const prm = await params;
  const p = pagePath(prm);
  const m = metaFor(p);
  const bodyRaw = articleHtml(p);
  // CMS移植HTMLに残る「中身が空のBoxブロック」はカード化CSSで謎の白枠になるため描画前に除去(全記事656個・原本は不変)
  const stripEmptyBoxes = (html: string) => {
    const pat = /<div class="[^"]*" data-orizm-block-id="[^"]+" data-orizm-block-type="Box"><div class="[^"]*">\s*(?:<div data-orizm-slot-id="children">\s*<\/div>)?\s*<\/div><\/div>/g;
    let prev = "";
    let cur = html;
    while (cur !== prev) { prev = cur; cur = cur.replace(pat, ""); }
    return cur;
  };
  // 記事掲載ジムの見出し直下に詳細ページへのリンクを注入(既存店舗ページ or 記事由来のlistedページ)
  const injectGymLinks = (html: string, rows: { heading: string; href: string; name: string }[]) => {
    if (!rows.length) return html;
    const normTxt = (s: string) => s.replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
    const escHtml = (s: string) => s.replace(/&(?!#?\w+;)/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const map = new Map(rows.map((r) => [r.heading, r]));
    const re = /<h3[^>]*>([\s\S]*?)<\/h3>/g;
    let out = "";
    let last = 0;
    let m: RegExpExecArray | null;
    while ((m = re.exec(html))) {
      out += html.slice(last, re.lastIndex);
      const r = map.get(normTxt(m[1]));
      if (r) {
        out += `<p class="bf-gym-detail-link"><a href="${r.href}">📋 ${escHtml(r.name)}の料金・詳細ページを見る →</a></p>`;
        const ba = isBrandPage ? null : brandArticleForGymName(r.name);
        if (ba) out += `<p class="bf-gym-detail-link"><a href="${ba.href}">💬 ${escHtml(ba.name)}の口コミ・評判を見る →</a></p>`;
      }
      last = re.lastIndex;
    }
    return out + html.slice(last);
  };
  const gymLinkRows = articleGyms().perArticle[p] || [];
  const isBrandPage = prm.type === "brand";
  // CMS移植HTMLの広告バナー・計測ピクセルに alt が無いため空 alt を補う(2026-10-14)
  const body = bodyRaw ? injectGymLinks(stripEmptyBoxes(bodyRaw.replace(/<h1[\s\S]*?<\/h1>/, "")), gymLinkRows).replace(/<img(?![^>]*\salt=)/g, '<img alt=""') : null;
  const isBrand = prm.type === "brand";
  // FIT24専用: 全118店舗の料金実査サプリメント(2026-08-02・公式が一覧を出していない情報の一次集約)
  const isFit24 = isBrand && prm.slug === "fit24";
  const f24 = isFit24 ? fit24Stores() : null;
  const f24Prefs: Record<string, { name: string; regular: string; golf: boolean; opening?: string }[]> = {};
  if (f24) for (const s of f24.stores as any[]) (f24Prefs[s.pref] ||= []).push({ name: s.name, regular: s.regular, golf: s.golf, opening: s.opening });
  const f24Faqs = f24
    ? [
        { q: "FIT24の月会費は店舗によって違いますか？", a: "公式サイトに掲載された123店舗(うち1店舗はオープン予定)の店舗ページを2026年12月24日にすべて確認した結果、通常プランは116店舗が月6,980円(税込7,678円)、7店舗(BiVi仙台駅東口・長野若槻・長野南バイパス・長野昭和通り・千曲屋代・西宮丸橋・夙川)のみ7,480円(税込8,228円)の2パターンです。家族プラン3,980円・U22プラン4,980円は123店舗とも同じでした。" },
        { q: "FIT24は何店舗ありますか？", a: "2026年12月24日時点で、公式サイトには123店舗が掲載されています。このうち新潟寺尾店は2027年1月8日のオープン予定です。2026年8月2日の確認時は118店舗で、その後6店舗が加わり、瑞穂店が閉店しました。" },
        { q: "FIT24の満足度は第三者の調査でどう評価されていますか？", a: "オリコン顧客満足度調査(2026年・24時間ジム)では、調査対象9社のうち総合3位・72.0点でした(回答者3,438人)。項目別では通いやすさ79.3点・コストパフォーマンス73.8点で、施設の充実さは65.6点(第4位)です。継続意向は88.2%、推奨意向は76.4%と公表されています(2026年12月3日閲覧)。" },
        { q: "FIT24に入会金はかかりますか？", a: "入会金の徴収は公式に記載がなく、初期費用は事務手数料2,000円(税込2,200円)のみです。新規契約時は事務手数料+月会費2ヶ月分(初月は日割り)をまとめて決済します。支払いはクレジットカードのみで現金は使えません。" },
        { q: "高校生は月0円で通えますか？", a: "親権者がFIT24会員(休会・高校生プラン以外)であれば高校生プランの月会費は0円です(事務手数料2,200円は必要)。高校生だけで契約する場合は月2,980円(税込3,278円)。利用可能時間は7時〜20時(19時以降入館不可)で、手続きは店頭のみ・親権者同伴です。" },
        { q: "FIT24の退会・休会はどのように手続きしますか？", a: "退会はマイページの『契約管理』→『退会』から手続きでき、店頭に行く必要はありません。休会もマイページから休会プランへ変更する方式で、毎月10日までの手続きで翌月から適用、休会中は管理費として月1,100円(税込)がかかります(利用開始2ヶ月以内やキャンペーン在籍条件中は休会不可。2026年12月24日に公式のよくある質問で再確認)。" },
        { q: "FIT24の割引にはどんなものがありますか？", a: "家族プラン(2人目以降3,980円)・U22プラン(4,980円)・高校生プラン(親権者会員なら0円)のほか、紹介割、店舗限定の乗りかえ割、契約ロッカー最大2ヶ月無料キャンペーン(一部店舗)があります。なお退会後6ヶ月間は入会キャンペーン特典が適用されません(いずれも2026年8月2日公式確認)。" },
        { q: "FIT24はほかの店舗も利用できますか？", a: "公式のよくある質問では、他店舗の利用は契約内容によると記載されています。コミコミプランなど店舗限定のプランは、所属店舗のみの利用です(2026年12月24日確認)。" },
      ]
    : [];
  const f24FaqLd = f24
    ? { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: f24Faqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }
    : null;
  // chocoZAP専用: 公式FAQ一次検証サプリメント(2026-08-02・chocozap_facts.md)
  const isChoco = isBrand && prm.slug === "chocozap";
  const chocoFaqs = isChoco
    ? [
        { q: "チョコザップの入会金・事務手数料はいくらですか？", a: "2025年4月1日から入会金・事務手数料は無料です(公式FAQで日付まで確認・2026年12月25日時点)。初回は初月会費の日割り分+翌月会費3,278円(税込)を入会時に決済します。2026年12月25日の公式料金ページでも「入会金・事務手数料不要(初回入会に限る)」と記載されており、再入会の場合は再入会金3,000円(税込)がかかります。" },
        { q: "チョコザップのスターターキットには何が入っていますか？", a: "公式のスターターキットのページでは、chocoZAP専用の体組成計とスターターガイドを店頭で受け取れると案内されています(初回入会時のみ・おひとり1セット。2026年12月3日確認)。アプリへのデータ連携は有料会員のみ利用できます。" },
        { q: "チョコザップの満足度は第三者の調査でどう評価されていますか？", a: "オリコン顧客満足度調査(2026年・24時間ジム)では、調査対象9社のうち総合5位・68.0点でした(回答者3,438人)。項目別では通いやすさ76.1点・コストパフォーマンス74.7点、施設の充実さは57.6点です。継続意向は88.2%、推奨意向は72.3%と公表されています(2026年12月3日閲覧)。" },
        { q: "チョコザップの年額プランのメリットと注意点は何ですか？", a: "年額一括32,780円(税込)で、月額プラン12ヶ月分(39,336円)より2ヶ月分お得です。なお、①プラン適用中の休会は不可、②途中解約は返金がありますが手数料1,100円が控除され、10ヶ月目以降の解約は返金なし、③解約後の再入会には再入会金3,000円がかかる、④フレンドリー会員などの割引と併用不可、という公式規定があります(①〜③は2026年12月25日に公式FAQ・料金ページで再確認)。" },
        { q: "チョコザップの料金を安くする方法はありますか？", a: "店舗の清掃に協力する「フレンドリー会員」制度があり、月4回の清掃で1,000円引き、月8回で2,000円引きになります(公式FAQ確認)。なお2026年12月25日時点で、会費が割引になるキャンペーンは公式の料金ページに掲載されていません。友達紹介による割引は、2024年9月23日に新規の受付を終了しています。" },
        { q: "月の途中で入会した場合は日割りになりますか？", a: "初月会費は日割り計算です(1日利用開始の場合は満額)。入会時に「初月の日割り分+翌月会費1ヶ月分」をまとめて決済します。一方、退会時の日割り返金は月額・年額ともありません(公式FAQ確認)。" },
        { q: "チョコザップの解約・退会はどのように手続きしますか？", a: "アプリの【メニュー>退会の手続き】またはマイページから行います(電話・メールでは不可)。締め日は毎月10日で、1〜10日の手続きなら当月末、11日以降なら翌月末での解約になります(公式FAQ・利用規約確認)。" },
        { q: "チョコザップに休会制度はありますか？", a: "月額プランにはあります。アプリからプラン変更(休会)を選び、1・2・3ヶ月から選択します(月単位・延長不可)。手続き料・休会中の会費はいずれも無料です。入会直後は、最短で契約月の翌々月1日から休会できます。年額プランは休会できません(公式FAQ確認)。" },
      ]
    : [];
  // 汎用ブランドサプリメント(④横展開: 解約/休会/支払/保証+FAQ)
  const bsup = isBrand && !isFit24 && !isChoco ? (brandSupplements() as any)[prm.slug] || null : null;
  const bsupFaqLd = bsup && bsup.faqs.length
    ? { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: bsup.faqs.map((f: any) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }
    : null;
  const chocoFaqLd = isChoco
    ? { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: chocoFaqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }
    : null;
  const bp = isBrand ? brandPrice(prm.slug) : null;
  // ブランド記事×店舗DB統合(2026-07-31): 店舗一覧+独自集計(全て自社DB/Googleマップ実測評点から自動生成・捏造なし)
  const STORE_BRAND_MAP: Record<string, string> = { katagirijuku: "katagiri", "miyazaki-gym": "miyazakigym", "b-concept": "bconcept", "the-personal-gym": "tpg" };
  const storeBrandSlug = isBrand ? (STORE_BRAND_MAP[prm.slug] || prm.slug) : null;
  // 公式の店舗一覧に無い店舗はブランド記事の店舗一覧・集計から外す(2026-11-14 公式確認)
  // rizap: 公式店舗検索100店に新宿女性専用店・上野女性専用店が無い / b-concept: 公式19店に横浜・蒲田・北千住・神楽坂・銀座・下北沢が無い
  const ARTICLE_STORE_EXCLUDE: Record<string, string[]> = {
    rizap: ["/gyms/rizap/wshinjuku", "/gyms/rizap/wueno"],
    "b-concept": ["/gyms/bconcept/yokohama", "/gyms/bconcept/kamata", "/gyms/bconcept/kitasenjyu", "/gyms/bconcept/kagurazaka", "/gyms/bconcept/ginza", "/gyms/bconcept/shimokita"],
  };
  const brandStores = (() => {
    if (!storeBrandSlug) return [] as { path: string; name: string; pref: string; prefCode: string; rating?: number; freeJoin: boolean }[];
    const all = stores() as Record<string, any>;
    const tax = taxonomies() as any;
    const reviews = JSON.parse(fs.readFileSync(path.join(process.cwd(), "data", "place-reviews.json"), "utf-8"));
    const list: { path: string; name: string; pref: string; prefCode: string; rating?: number; freeJoin: boolean }[] = [];
    const excluded = new Set(ARTICLE_STORE_EXCLUDE[prm.slug] || []);
    for (const [sp, st] of Object.entries(all)) {
      if (!sp.startsWith(`/gyms/${storeBrandSlug}/`)) continue;
      if (excluded.has(sp)) continue;
      const plans = (Array.isArray(st.pricePlans) ? st.pricePlans : []).filter((pl: any) => typeof pl.price === "number" && pl.price > 0);
      const joinFees = plans.map((pl: any) => pl.membershipFee).filter((n: any) => typeof n === "number");
      const prefCode = st._prefCode || "";
      list.push({ path: sp, name: st.name || "", pref: (tax.pref || {})[prefCode] || "その他", prefCode, rating: typeof reviews[sp]?.rating === "number" ? reviews[sp].rating : undefined, freeJoin: joinFees.length > 0 && Math.min(...joinFees) === 0 });
    }
    return list;
  })();
  const bsRated = brandStores.filter((s) => typeof s.rating === "number");
  const bsAvg = bsRated.length >= 3 ? bsRated.reduce((a, s) => a + (s.rating || 0), 0) / bsRated.length : null;
  // 2026-11-28: brand-price に無いブランド記事（gymcube・workoutholic・exe）は本文に店舗リストがあるため出さない（bp が null で落ちるのも防ぐ）
  const showStores = isBrand && !!bp && brandStores.length >= 2;
  // モバイル最適化: 診断用の全国店舗データ(約820KB)はHTML同梱をやめCurvesFinder側でfetch
  const isCurvesArticle = prm.type === "brand" && prm.slug === "curves";
  const areaArticlesIdx = isCurvesArticle
    ? JSON.parse(fs.readFileSync(path.join(process.cwd(), "data", "area-articles-index.json"), "utf-8"))
    : null;
  const brandFaqs = bp
    ? [
        { q: `${bp.name}の料金はいくらですか？`, a: `${bp.name}の料金は${bp.price}です${bp.join && !bp.price.includes(bp.join) ? `（${bp.join}）` : ""}（${bp.note}・税込）。月額・入会金を含めた総額での比較をおすすめします。ご利用前に、公式サイトにて最新情報をご確認ください。` },
        { q: `${bp.name}に入会金はかかりますか？`, a: bp.join ? `${bp.name}は${bp.join}です（${bp.note}）。時期によって入会金無料キャンペーンが実施される場合があるため、公式サイトの最新情報もあわせてご確認ください。` : `${bp.name}の入会金は公式サイトで金額の明記が確認できませんでした（${bp.note}）。カウンセリング時または公式サイトにてご確認ください。` },
        { q: `${bp.name}の口コミ・評判はどのような内容ですか？`, a: prm.slug === "1to1" ? "評判記事8本を当サイトで集計したところ（2026年12月17日）、体験時の説明の分かりやすさと1対1の指導を評価する口コミが多く引用されていました。一方、5本が平日19時以降の予約の取りにくさに触れています。複数の記事が同じ口コミを引用しているため、もとになった口コミの数は多くありません。" : bsAvg ? `当サイトがGoogleマップの店舗評点（2026年7月取得）を集計したところ、評点のある${bsRated.length}店の平均は★${bsAvg.toFixed(2)}でした。店舗ごとの評点は本記事の店舗一覧で確認できます。Googleマップの評点は投稿者が任意に付けたもので、店舗や担当トレーナーによって差があるため、良い評判と気になる点の両面もあわせてご確認ください。そのうえで、無料カウンセリングで実際の雰囲気をお確かめいただくことをおすすめします。` : `本記事では${bp.name}の口コミ・評判の傾向と、料金・特徴・おすすめの方をまとめています。良い評判・気になる点の両面と、他社との料金比較をご確認のうえ、無料カウンセリングで実際の雰囲気をお確かめいただくことをおすすめします。` },
      ]
    : [];
  const brandFaqLd = bp
    ? { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: brandFaqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }
    : null;
  const siblings = !isBrand ? areaArticleSiblings(p) : [];
  // エリア記事のデータ駆動化(全記事で試行・店舗3未満はnullで移植HTMLにフォールバック)
  const areaRaw = !isBrand ? areaArticleData(prm.type, prm.slug) : null;
  const brandsMap = areaRaw ? brands() : null;
  const brandName = (slug: string) => (brandsMap ? Object.values(brandsMap).find((b) => b.slug.toLowerCase() === slug.toLowerCase())?.name || "" : "");
  const area = areaRaw ? { ...areaRaw, cards: areaRaw.cards.map((c: any) => ({ ...c, brandName: brandName(c.brand) })) } : null;
  const areaFaqs = area
    ? [
        { q: `${area.areaName}のパーソナルジムの料金相場はいくらですか？`, a: area.priceRange ? `1回あたり（コース総額÷回数）に換算すると、最安クラスで${area.priceRange.min.toLocaleString()}円〜、中央値の目安は${area.priceRange.mid.toLocaleString()}円前後、高価格帯で${area.priceRange.max.toLocaleString()}円ほどです（税込・当サイト集計・入会金別）。回数の違うプランを公平に比べるための指標です。` : `店舗により幅があります。無料カウンセリングで総額の見積もりをご確認いただくのが確実です。` },
        { q: `${area.areaName}で女性専用や完全個室のジムはありますか？`, a: `あります。${area.areaName}のパーソナルジムはこだわり条件で絞り込めます。女性専用・完全個室・食事指導などの条件別一覧から、目的に合う店舗を探せます。` },
        { q: `${area.areaName}のパーソナルジムは体験・カウンセリングを受けられますか？`, a: `多くの店舗が無料カウンセリングや体験トレーニングを用意しています。料金や雰囲気は店舗ごとに異なるため、各ジムの詳細ページと公式サイトでご確認のうえ、複数のジムを比較してお決めいただくことをおすすめします。` },
      ]
    : [];
  const areaFaqLd = area
    ? { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: areaFaqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }
    : null;
  // S1: Article schema(鮮度・E-E-A-T)。dateModifiedは記事の実質更新日=直近の全記事一括改修日。個別更新時はここを更新すること
  const ARTICLE_DATE_MODIFIED = "2026-07-19";
  // 個別に改修した記事はこちらで上書きする。触っていない記事に新しい日付を出さないため、
  // 一括の定数は変えずに記事単位で持つ(2026-10-09: エクササイズコーチの表記・営業時間・料金を公式実査で修正した20本)
  const ARTICLE_DATE_MODIFIED_BY_PATH: Record<string, string> = {
    "/articles/brand/drtraining": "2026-12-14", // 2026-12-14: 12:00 C（マイベストの順位・スコアを 12/14 の値に是正：39サービス中1位4.56→37ジム中17位・スコア4.67は最高）
    "/articles/city/kawasaki": "2026-10-09",
    "/articles/city/kobe": "2026-10-09",
    "/articles/city/tachikawa": "2026-10-09",
    "/articles/pref/chiba": "2026-10-09",
    "/articles/pref/fukuoka": "2026-10-09",
    "/articles/pref/hiroshima": "2026-10-09",
    "/articles/pref/kyoto": "2026-10-09",
    "/articles/pref/oita": "2026-10-09",
    "/articles/pref/okinawa": "2026-10-09",
    "/articles/station/funabashi": "2026-10-09",
    "/articles/station/ginza": "2026-10-09",
    "/articles/station/hakata": "2026-10-09",
    "/articles/station/ikebukuro": "2026-10-09",
    "/articles/station/jiyugaoka": "2026-10-09",
    "/articles/station/kashiwa": "2026-10-09",
    "/articles/station/nishishinjuku": "2026-10-09",
    "/articles/station/omiya": "2026-10-09",
    "/articles/station/sakae": "2026-10-09",
    "/articles/station/umeda": "2026-10-09",
    "/articles/station/utsunomiya": "2026-10-09",
    // 2026-10-14: TRYVEの料金・体験料金・紹介文を運営会社の依頼と公式サイトで更新
    "/articles/city/sendai": "2026-10-14",
    // 2026-10-15: 提携8ブランドの口コミ・評判記事を新設（公式確認）
    "/articles/brand/furdi": "2026-12-03", // 2026-12-03: 公式FAQ（12/3確認）の補足を追加（12:00 成長ルーチン C）
    "/articles/brand/amazones": "2026-10-15",
    "/articles/brand/ekimaego-go": "2026-12-12", // 2026-12-12: 0:00受け皿強化（総額・成果保証プラン・体験の流れ・解約と返金の是正）
    "/articles/brand/bbb": "2026-12-22", // 2026-12-22: 12:00成長（5店舗の住所・会則の条件・締め日の例）
    "/articles/brand/tokiel": "2026-12-11", // 2026-12-11: 0:00受け皿強化（16回の総額比較・トレーナー資格・口コミサイトの再確認）
    "/articles/brand/the-personal-gym": "2026-12-11", // 2026-12-11: 0:00受け皿強化（入会金無料の是正・2ヶ月16回の総額比較・分割）
    "/articles/brand/dee-gym": "2026-12-25",
    "/articles/brand/hper": "2026-12-14", // 2026-12-14: 0:00受け皿強化（是正：トレーナー変更・女性トレーナーの記載を公式どおりに）
    "/articles/brand/mybodylabo": "2026-12-13", // 2026-12-13: 0:00受け皿強化（1回単価・分割総額・入会の流れ・店舗分布と営業時間・FAQ5問）
    // 2026-10-17: 口コミ・評判の上位記事と比較し、料金総額・返金/退会の規約・口コミ集計の出典を追加（公式確認）
    "/articles/brand/rizap": "2026-12-09",
    "/articles/brand/247workout": "2026-12-09",
    "/articles/brand/curves": "2026-12-06",
    "/articles/brand/b-concept": "2026-12-09",
    // 2026-11-27: 0:00受け皿強化（ELEMENT：規約・メニュー・店舗数・口コミの出典件数／ASPI：マンスリー料金と入会金条件を公式店舗ページどおりに是正）
    "/articles/brand/element": "2026-12-14", // 2026-12-14: 0:00受け皿強化（是正：店舗数57・入会金の当日割引の記載を削除）
    "/articles/brand/aspi": "2026-11-27",
    // 2026-11-28: 0:00受け皿強化（UNDEUX：月額制への改定・宅配食・完全個室/専任制の記載を公式どおりに是正／MIYAZAKI GYM：店舗数46・48回の入会金無料の記載を削除・入会金の記載差を明記／Dr.トレーニング：店舗数42・地域別料金・口コミ集計の出典）
    "/articles/brand/undeux": "2026-11-28",
    "/articles/brand/miyazaki-gym": "2026-11-28",
    "/articles/brand/katagirijuku": "2026-12-14", // 2026-12-14: 0:00受け皿強化（店舗数314に更新・利用店舗のルール・女性専門店14・公式の口コミ集計・FAQ2問）
    // 2026-12-01: 0:00受け皿強化（HABIT：店舗19・日曜営業時間・分割払いの対象・体験料を是正し出典の無い口コミ傾向を削除（10日ルール中のため是正のみ）／1to1：設備・ウェアの扱い・18回の注記・店舗18・出典の無い口コミ傾向を公式の確認点に／MMM：表示されなくなった体験1,100円の記載を是正／Lastyle：公式に無い12回191,400円・分割月々4,700円を16回コースの公式値に是正し返金規定・キャッシュバック条件を追記）
    "/articles/brand/habit": "2026-12-23",
    "/articles/brand/1to1": "2026-12-17",
    "/articles/brand/mmm": "2026-12-23",
    "/articles/brand/lastyle": "2026-12-23",
    // 2026-12-02: 0:00受け皿強化（NINE：非表示の割引額を削除・ダイエットコースの回数・大平台店の日曜営業・支払い方法／ハコジム：34店舗・パーソナル全店共通・栄養の相談・シャワーなし・入会金の当日無料・退会休会／ARISAN FIT：通常価格50,000円とキャンペーン価格44,000円の取り違えを是正・返金休会キャンセル規定／ACCEPT：営業時間8:00〜23:00・公式に無い「30分単価7,678円〜」を当サイト計算の1回単価に・12月キャンペーン。4本とも出典の無い推測を削除）
    "/articles/brand/nine": "2026-12-24",
    "/articles/brand/hacogym": "2026-12-24",
    "/articles/brand/arisan-fit": "2026-12-22", // 2026-12-22: 東高円寺店の料金改定
    "/articles/brand/accept": "2026-12-24",
    // 2026-12-03: 0:00受け皿強化（Fit24：公式掲載124店舗の月会費を再実査・店舗数の不一致と入会金FAQの矛盾を是正・出典のない口コミ傾向の断定を削除・オリコン顧客満足度と公式QAの節を追加／chocoZAP：スターターキットの中身・「全店舗共通」・再入会時の費用・出典のない総評を是正し、オリコン調査・App Store評価・支払い時期を追加／Dee GYM：店舗数表記・30回40回チケット・パフォーマンスプラン・入会金の記載状況・口コミ件数（ジムセレ3件）を更新）
    // 2026-12-24: 0:00受け皿強化（NINE・ハコジム・ACCEPT・Fit24：公式を全件確認し直し、店舗一覧・総額の試算・設備の集計・公式の声の集計を追加。Fit24は123店舗に更新）
    "/articles/brand/fit24": "2026-12-24",
    "/articles/brand/chocozap": "2026-12-25",
    // 2026-11-30: 0:00受け皿強化（RITA-STYLE：運営会社・店舗4・入会金と返金制度の対象を是正／Rat：店舗32・営業時間・料金水準・アフターサポートを是正／メルメイク：停止中の店舗・返金条件・口コミをHPB 30件の件数つきに／NEXUS：運営会社・店舗68・現行料金・保証制度・同名の別ジム。4本とも出典の無い口コミ傾向を削除）
    "/articles/brand/ritastyle": "2026-12-22", // 2026-12-22: 現行の公式料金に更新
    "/articles/brand/rat": "2026-12-22", // 2026-12-22: 返金保証の条件・割引後の料金・34店舗を公式で是正
    "/articles/brand/mermake": "2026-12-23",
    "/articles/brand/nexus": "2026-12-22", // 2026-12-22: 現行の公式料金に更新
    // 2026-11-29: 0:00受け皿強化（OUTLINE：店舗数10・75分の記載の削除・クラブメンバー単価・通常/ミニマムコース・口コミを公式店舗ページ30件と比較サイトの件数つきに／GOODLIFE・ReXeR：公式どおりに是正／B-CONCEPT：FAQの店舗数を19店に是正）
    "/articles/brand/outline": "2026-12-17",
    "/articles/brand/rexer": "2026-12-17",
    "/articles/brand/goodlife": "2026-12-17",
    // 2026-11-28: 11/27 提携の複数店舗ブランドの受け皿記事を新設（公式確認）
    "/articles/brand/applegym": "2026-12-16",
    "/articles/brand/t-balance": "2026-12-16",
    "/articles/brand/evigym": "2026-12-16",
    "/articles/brand/gymcube": "2026-12-16",
    "/articles/brand/workoutholic": "2026-12-17",
    "/articles/brand/exe": "2026-12-18",
    "/articles/brand/calorie-trade-japan": "2026-11-28",
    // 2026-12-01: FIT PLACE24 の受け皿記事を新設（公式確認）
    "/articles/brand/fit-place24": "2026-12-01",
    // 2026-12-02: ライノジム・SPACE GYM の受け皿記事を新設（公式確認）
    "/articles/brand/rhino-gym": "2026-12-02",
    "/articles/brand/space-gym": "2026-12-02",
    // 2026-12-02: ASP② 新規掲載のブランド記事（公式確認）
    "/articles/brand/runway": "2026-12-19",
    "/articles/brand/repupgym": "2026-12-02",
    "/articles/brand/estretch": "2026-12-02",
    "/articles/brand/dandyhouse": "2026-12-02",
    // 2026-12-03: GYMS・BCT・サスティナ の受け皿記事を新設（公式確認）
    "/articles/brand/gyms": "2026-12-18",
    "/articles/brand/bct": "2026-12-18",
    "/articles/brand/sustina": "2026-12-18",
    // 2026-12-11: YARD の受け皿記事を新設（公式確認）
    "/articles/brand/yard": "2026-12-22",
    // 2026-12-14: ASP make_page の8ブランドの記事を新設（公式確認）
    "/articles/brand/celestia": "2026-12-15",
    "/articles/brand/dee-pilates": "2026-12-15",
    "/articles/brand/bodymakers": "2026-12-15",
    "/articles/brand/tough-brawn": "2026-12-15",
    "/articles/brand/studio-kompas": "2026-12-15",
    "/articles/brand/e9th": "2026-12-15",
    "/articles/brand/base-body": "2026-12-15",
    "/articles/brand/fis-ladys": "2026-12-15",
    // 2026-12-15: ASP make_page の CLOUD GYM の記事を新設（公式確認）
    "/articles/brand/cloud-gym": "2026-12-15",
    "/articles/brand/rizapwoman": "2026-12-15",
    "/articles/brand/rebornmyself": "2026-12-15",
    "/articles/brand/exercisecoach": "2026-12-15",
    "/articles/brand/whoever": "2026-12-16",
    "/articles/brand/realworkout": "2026-12-16",
    "/articles/brand/revina": "2026-12-16",
    "/articles/brand/gos": "2026-12-16",
    "/articles/brand/karada-besta": "2026-12-16",
    "/articles/brand/bosty": "2026-12-16",
    "/articles/brand/ezil": "2026-12-17",
    "/articles/brand/nextbody": "2026-12-17",
    "/articles/brand/deed": "2026-12-17",
    "/articles/brand/peachgym": "2026-12-17",
    "/articles/brand/blue-fitness24": "2026-12-17",
    "/articles/brand/bazooka": "2026-12-17",
    "/articles/brand/limit": "2026-12-17",
    "/articles/brand/reset": "2026-12-17",
    "/articles/brand/bodydesigngym": "2026-12-18",
    "/articles/brand/fang": "2026-12-22",
    "/articles/brand/chancegym": "2026-12-22",
    "/articles/brand/blueoceangym": "2026-12-22",
    "/articles/brand/switchbody": "2026-12-22",
    "/articles/brand/bodystoic": "2026-12-22",
    "/articles/brand/alesco": "2026-12-23",
    "/articles/brand/revia": "2026-12-23",
    "/articles/brand/exeed": "2026-12-23",
    "/articles/brand/chart": "2026-12-23",
    "/articles/brand/soragym": "2026-12-23",
    // 2026-12-03: STREAM・W2 の受け皿記事を新設（公式確認）
    "/articles/brand/stream": "2026-12-03",
    "/articles/brand/w2": "2026-12-03",
    // 2026-12-04: チキンジム 料金・入会金・店舗一覧（公式3店舗）・運営会社を公式で再確認し、冒頭の要点とFAQを追加（16:00 遅れ挽回）
    "/articles/brand/chicken": "2026-12-04",
  };
  const canonicalUrl = `https://fit-best.com${m?.canonical || p}`;
  const articleLd = {
    "@context": "https://schema.org",
    "@type": "Article",
    headline: (bp ? `${bp.name}の料金｜月額・入会金・口コミ・評判を比較【2026年】` : m?.title.split("｜")[0]) || "",
    ...(m?.desc ? { description: m.desc } : {}),
    mainEntityOfPage: { "@type": "WebPage", "@id": canonicalUrl },
    url: canonicalUrl,
    dateModified: ARTICLE_DATE_MODIFIED_BY_PATH[p] || ARTICLE_DATE_MODIFIED,
    author: { "@type": "Organization", name: "BEST-FIT編集部", url: "https://fit-best.com" },
    publisher: { "@id": "https://fit-best.com/#organization" },
    inLanguage: "ja",
  };

  return (
    <article>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(articleLd) }} />
      {areaFaqLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(areaFaqLd) }} />}
      {brandFaqLd && !isFit24 && !isChoco && !bsupFaqLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(brandFaqLd) }} />}
      {f24FaqLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(f24FaqLd) }} />}
      {chocoFaqLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(chocoFaqLd) }} />}
      {bsupFaqLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(bsupFaqLd) }} />}
      <PageHero eyebrow={isBrand ? "BRAND REVIEW" : "AREA FEATURE"} title={m?.title.split("｜")[0] || ""} />
      <div className="max-w-3xl mx-auto px-4 py-8">
      <nav className="text-xs text-gray-500 mb-4">
        <Link href="/" className="hover:underline">ホーム</Link> ›{" "}
        <Link href="/articles" className="hover:underline">{isBrand ? "ブランド記事" : "エリア記事"}</Link> › {m?.title.split("｜")[0] || ""}
      </nav>
      {bp && (
        <div className="bf-card p-5 mb-6" style={{ borderTop: "4px solid var(--bf-primary)" }}>
          <p className="text-xs font-bold mb-2" style={{ color: "var(--bf-muted)" }}>料金の目安（{bp.note}）</p>
          <p className="text-lg font-extrabold" style={{ color: "var(--bf-primary)" }}>{bp.price}</p>
          {bp.join && <p className="text-sm mt-1" style={{ color: "var(--bf-ink)" }}>{bp.join}</p>}
          <p className="text-[11px] mt-2 mb-3" style={{ color: "var(--bf-muted)" }}>※税込・{bp.note}の目安です。<strong>入会金無料などのキャンペーンや店舗により変わる</strong>ため、実際にお支払いいただく総額は記事内の詳細と公式サイトでご確認ください。</p>
          <div className="border-t pt-3" style={{ borderColor: "var(--bf-line)" }}>
            <p className="text-xs font-bold mb-2" style={{ color: "var(--bf-ink)" }}>この記事でわかること</p>
            <div className="flex flex-wrap gap-2">
              <span className="bf-chip">料金プランの内訳と総額</span>
              <span className="bf-chip">入会金無料キャンペーンの有無</span>
              <span className="bf-chip">口コミ・評判の傾向</span>
              <span className="bf-chip">他ジムとの料金比較</span>
            </div>
          </div>
        </div>
      )}
      {isCurvesArticle && (
        <section className="bf-card p-5 mb-6">
          <h2 className="bf-h2 mb-3">カーブスの月会費・入会金一覧と1年目の総額の目安</h2>
          <p className="text-sm leading-7 mb-3" style={{ color: "var(--bf-muted)" }}>
            カーブスの月会費は、店舗に通う「店舗プラン」で月7,150円～8,360円（税込）、入会金は通常16,500円（税込）です。下表の月会費・入会金は
            <a href="https://www.curves.co.jp/" target="_blank" rel="noopener" className="underline">カーブス公式サイト</a>の記載（2026年10月24日確認・2026年11月25日再確認）で、初月・1年目の総額は当サイトがその金額から計算した目安です。
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr style={{ background: "var(--bf-line)" }}>
                  <th className="p-2 text-left">プラン</th>
                  <th className="p-2 text-right">月会費（税込）</th>
                  <th className="p-2 text-right">初月の目安<br />（入会金＋1か月分）</th>
                  <th className="p-2 text-right">1年目の目安<br />（入会金＋12か月分）</th>
                </tr>
              </thead>
              <tbody>
                {[
                  { plan: "店舗プラン（月に何回でも）", min: 7150, max: 8360 },
                  { plan: "おうちプラン", min: 6050, max: 7260 },
                  { plan: "Wプラン（店舗＋おうち）", min: 9130, max: 9130 },
                ].map((r) => {
                  const yen = (a: number, b: number) => (a === b ? `${a.toLocaleString()}円` : `${a.toLocaleString()}～${b.toLocaleString()}円`);
                  return (
                    <tr key={r.plan} className="border-b" style={{ borderColor: "var(--bf-line)" }}>
                      <td className="p-2">{r.plan}</td>
                      <td className="p-2 text-right">{yen(r.min, r.max)}</td>
                      <td className="p-2 text-right">{yen(16500 + r.min, 16500 + r.max)}</td>
                      <td className="p-2 text-right">{yen(16500 + r.min * 12, 16500 + r.max * 12)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <ul className="text-[12px] leading-6 mt-3" style={{ color: "var(--bf-muted)" }}>
            <li>・公式サイトには「お支払い額はコースによって異なります」とあり、同じプランでも店舗・コースにより月会費が異なります。年契約割引のあるコースを途中で退会した場合は、割引額の差額精算金がかかります（会員規約第15条）。</li>
            <li>・入会金無料などのキャンペーンを実施している時期は、初月・1年目の総額が上表より下がります。総額には退会時の手数料や物販は含めていません。</li>
            <li>・店舗プランは月に何回通っても同じ料金です。週2回（月8回）通った場合、1回あたりは約894円～1,045円です（月会費÷8回で当サイトが計算）。</li>
          </ul>
        </section>
      )}
      {isCurvesArticle && (
        <section className="bf-card p-5 mb-6">
          <h2 className="bf-h2 mb-3">カーブスの口コミ・評判の結論（Googleマップ1,044店舗・23,009件を当サイトが集計）</h2>
          <p className="text-sm leading-7 mb-3" style={{ color: "var(--bf-ink)" }}>
            当サイトがGoogleマップ（Google Places API）から取得したカーブスの店舗データ（2026年7月8日取得）のうち、本社（株式会社カーブスジャパン）とメンズ・カーブス10店舗を除いた1,059店舗について、評点のある1,044店舗・口コミ合計23,009件を集計した結果は次のとおりです。全体としては高い評価が多い一方で、評価は店舗によって差があります。
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse mb-3">
              <tbody>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">口コミ件数で重みづけした平均</td><td className="p-2 text-right font-bold">★4.46</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">店舗評点の中央値（1店舗あたりの口コミ件数の中央値）</td><td className="p-2 text-right">★4.5（20件）</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">★4.5以上の店舗</td><td className="p-2 text-right">596店舗（57.1%）</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">★4.0〜4.4の店舗</td><td className="p-2 text-right">359店舗（34.4%）</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">★3.5〜3.9の店舗</td><td className="p-2 text-right">70店舗（6.7%）</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">★3.5未満の店舗</td><td className="p-2 text-right">19店舗（1.8%）</td></tr>
              </tbody>
            </table>
          </div>
          <ul className="text-[12px] leading-6" style={{ color: "var(--bf-muted)" }}>
            <li>・集計対象は当サイトがGoogleマップで取得できた店舗（女性向けのカーブス1,059店舗）で、公式サイトが案内する全国約2,000店舗の約半数です。公式の店舗一覧との1店舗ずつの照合はしていません。取得後に評点が変わっている場合があります。</li>
            <li>・Googleマップの評点は投稿者が任意に付けたもので、カーブス以外の要因（立地・駐車場など）を含む場合があります。口コミ件数が少ない店舗は1件で評点が大きく動くため、件数もあわせてご確認ください。</li>
            <li>・通う予定の店舗の評点と件数は、下の「カーブスとの相性と近くの店舗を診断」で確認できます。</li>
            <li>・公式サイトには年代別の<a href="https://www.curves.co.jp/voice/" target="_blank" rel="noopener" className="underline">お客様の声</a>が掲載されています（2026年11月15日確認）。口コミサイト「みん評」にもカーブスのページがありますが、当サイトの環境からは閲覧できなかったため、件数・点数は掲載しておりません。</li>
          </ul>
        </section>
      )}
      {isCurvesArticle && (
        <section className="bf-card p-5 mb-6" id="w-plan">
          {/* 2026-11-25 12:00成長ルーチン：「カーブス wプラン 口コミ」37表示・10.8位（GSC 11/16〜24）。上位はみん評（全般）のみでWプラン専用の情報が無い → 公式（11/25確認）と公式エッセイ9件の当サイト集計を追加 */}
          <h2 className="bf-h2 mb-3">カーブスのWプラン（店舗＋おうち）の料金・口コミ</h2>
          <p className="text-sm leading-7 mb-3" style={{ color: "var(--bf-ink)" }}>
            Wプランは、店舗での運動と、スマホ・タブレットで受講する「おうちでカーブス」の両方を利用できるプランです。<a href="https://www.curves.co.jp/" target="_blank" rel="noopener" className="underline">カーブス公式サイト</a>では月8,300円（税込9,130円）と案内されています（2026年11月25日確認）。店舗プラン（税込7,150円～8,360円）との差額は月770円～1,980円、年間では9,240円～23,760円です（当サイトが公式の金額から計算）。
          </p>
          <h3 className="font-bold text-sm mb-2" style={{ color: "var(--bf-ink)" }}>「おうちでカーブス」で利用できる内容（公式サイト・2026年11月25日確認）</h3>
          <ul className="text-sm leading-7 mb-3" style={{ color: "var(--bf-ink)" }}>
            <li>・1回の運動は1日6分から選べます。録画メニューは24時間視聴でき、予約不要で参加できる生放送メニューもあります。</li>
            <li>・飛んだり跳ねたりしない運動で、椅子1つ分のスペースがあれば実施できると案内されています。</li>
            <li>・専用アプリが必要です。アプリは初回の無料体験時に店舗でインストールし、ログインできるのは入会した方のみです。</li>
            <li>・初回の無料体験は店舗への来店と予約が必要です。また、おうちでカーブスを実施していない店舗が一部あります。</li>
          </ul>
          <h3 className="font-bold text-sm mb-2" style={{ color: "var(--bf-ink)" }}>Wプラン利用者の声の傾向（公式エッセイ9件を当サイトが分類）</h3>
          <p className="text-sm leading-7 mb-2" style={{ color: "var(--bf-ink)" }}>
            Wプランに絞った口コミをまとめたページは、2026年11月25日時点で見当たりませんでした。そこで、カーブス公式サイトの「カーブス体験談 エッセイ大賞 2023」で<a href="https://www.curves.co.jp/convey/essay/2023/symptom/cat-9000/cat-9024/" target="_blank" rel="noopener" className="underline">「おうちでカーブス」に分類されている入賞作品9件</a>を当サイトがすべて読み、使い方と理由を数えました。
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse mb-3">
              <tbody>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">店舗とおうちを併用（うち「Wプラン」と明記3件）</td><td className="p-2 text-right font-bold">5件</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">おうちのみ、または一時的におうちへ切り替え（帰省先での滞在・店舗の閉鎖・店舗が遠い）</td><td className="p-2 text-right">3件</td></tr>
                <tr className="border-b" style={{ borderColor: "var(--bf-line)" }}><td className="p-2">本文から併用かどうか判断できない</td><td className="p-2 text-right">1件</td></tr>
              </tbody>
            </table>
          </div>
          <ul className="text-sm leading-7 mb-3" style={{ color: "var(--bf-ink)" }}>
            <li>・<strong>併用を始めた理由（5件）</strong>：仕事や予定で店舗に行ける回数が減った3件、店舗まで遠く通えない日がある1件、Wプランを知って興味を持った1件でした。雪の時期や職場の事情で店舗に行けない間も自宅で続けられた、という内容が目立ちます。</li>
            <li>・<strong>よかった点として書かれていること</strong>：短いメニューやストレッチなら毎日できる、生放送で店舗のコーチとつながれる、予約なしで空いた時間に運動できる、といった点です。</li>
            <li>・<strong>始めは戸惑った点として書かれていること（2件）</strong>：マシンの代わりに使うボールやバンドに慣れるまで時間がかかった、マシンなしで筋トレになるのか不安だった、という内容です。</li>
            <li>・個人のブログ（<a href="https://ameblo.jp/uka0914/entry-12875534254.html" target="_blank" rel="noopener" className="underline">うっかりうかちゃん「おうちでカーブス始めました」</a>）では、店舗に行けない月が続いたためWプランに切り替えたこと、会費とは別にヨガマット・ボール・ゴムバンドなどの用具一式を購入したことが書かれています（金額の記載はありません）。用具の要否と費用は、入会予定の店舗でご確認ください。</li>
          </ul>
          <ul className="text-[12px] leading-6" style={{ color: "var(--bf-muted)" }}>
            <li>・公式エッセイは入賞作品のため、好意的な内容に偏っています。満足度の割合を示すものではありません。</li>
            <li>・店舗に月に何回も通える方は店舗プランで足ります。店舗に行けない週がある方、店舗まで遠い方は、差額（月770円～1,980円）と自宅で続けられるかを比べてご判断ください。</li>
          </ul>
        </section>
      )}
      {bsup?.lead && (
        <section className="bf-card p-5 mb-6">
          <h2 className="bf-h2 mb-3">{bsup.lead.title}</h2>
          <ul className="space-y-2 text-sm leading-7" style={{ color: "var(--bf-ink)" }}>
            {bsup.lead.items.map((it: string, i: number) => (
              <li key={i} dangerouslySetInnerHTML={{ __html: "・" + unlinkHiddenStores(it) }} />
            ))}
          </ul>
        </section>
      )}
      {isCurvesArticle && <CurvesFinder areaArticles={areaArticlesIdx} />}
      {brandFaqs.length > 0 && (
        <section className="mb-8">
          <h2 className="bf-h2 mb-3">{bp!.name}の料金・評判に関するよくある質問</h2>
          <div className="space-y-2">
            {brandFaqs.map((f, i) => (
              <details key={i} className="bf-card group">
                <summary className="cursor-pointer px-4 py-3 font-bold text-sm flex justify-between items-center">
                  {f.q}<span className="group-open:rotate-45 transition-transform text-lg shrink-0 ml-3" style={{ color: "var(--bf-primary)" }}>＋</span>
                </summary>
                <p className="px-4 pb-4 text-sm leading-7" style={{ color: "var(--bf-muted)" }}>{f.a}</p>
              </details>
            ))}
          </div>
        </section>
      )}
      {body ? (
        <>
          <ArticleEnhancer /><div className="article-body" dangerouslySetInnerHTML={{ __html: unlinkHiddenStores(body) }} />
          {bsup && (
            <div className="mt-12">
              {bsup.sections.map((sec: any) => (
                <section key={sec.title} className="mb-10">
                  <h2 className="bf-h2 mb-4">{sec.title}</h2>
                  <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                    {sec.items.map((it: string, i: number) => (
                      <li key={i} dangerouslySetInnerHTML={{ __html: "・" + unlinkHiddenStores(it) }} />
                    ))}
                  </ul>
                </section>
              ))}
              {bsup.faqs.length > 0 && (
                <section className="mb-8">
                  <h2 className="bf-h2 mb-3">入会前に知っておくと安心なQ&A</h2>
                  <div className="space-y-2">
                    {bsup.faqs.map((f: any, i: number) => (
                      <details key={i} className="bf-card group">
                        <summary className="cursor-pointer px-4 py-3 font-bold text-sm flex justify-between items-center">
                          {f.q}<span className="group-open:rotate-45 transition-transform text-lg shrink-0 ml-3" style={{ color: "var(--bf-primary)" }}>＋</span>
                        </summary>
                        <p className="px-4 pb-4 text-sm leading-7" style={{ color: "var(--bf-muted)" }}>{f.a}</p>
                      </details>
                    ))}
                  </div>
                  <p className="text-[11px] mt-3" style={{ color: "var(--bf-muted)" }}>※本セクションは各ブランド公式サイト・公式FAQで{bsup.surveyedAt}に確認した情報です。変更される場合があるため、申込前に公式サイトでご確認ください。</p>
                </section>
              )}
            </div>
          )}
          {isChoco && (
            <div className="mt-12">
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">入会金・事務手数料は2025年4月1日から無料(公式FAQ確認)</h2>
                <p className="text-sm leading-8 mb-3" style={{ color: "var(--bf-muted)" }}>
                  chocoZAPの<strong>入会金・事務手数料は2025年4月1日から無料</strong>になっています(公式FAQで日付まで確認・2026年12月25日時点)。初回は「初月会費の日割り分+翌月会費3,278円(税込)」を入会時にまとめて決済します(1日利用開始の場合、初月は満額)。退会時の日割り返金は月額・年額ともありません。
                </p>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">年額プラン32,780円のメリットと注意点(公式規定)</h2>
                <div className="bf-card p-5">
                  <p className="text-sm leading-7 mb-2" style={{ color: "var(--bf-muted)" }}>年額一括<strong>32,780円(税込)</strong>は月額12ヶ月分(39,336円)より<strong>2ヶ月分お得</strong>ですが、公式規定に次の注意点があります(2026年12月25日・公式FAQ確認)。</p>
                  <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                    <li>・<strong>休会不可</strong>(「年額プランの会員様は休会いただく事ができません」と公式明記)</li>
                    <li>・途中解約は返金あり、ただし<strong>手数料1,100円が控除</strong>。<strong>10ヶ月目以降の解約は返金なし</strong>(最後の2ヶ月が実質無料分のため)</li>
                    <li>・解約後の再入会は<strong>再入会金3,000円</strong>(月額→年額への切替時は不要)</li>
                    <li>・年額プラン中はフレンドリー会員などの<strong>割引と併用不可</strong>。12ヶ月ごとの自動更新で、更新しない場合は<strong>満了月の10日まで</strong>に手続きが必要</li>
                  </ul>
                </div>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">料金を安くする方法: フレンドリー会員(清掃協力割引)</h2>
                <p className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  店舗の清掃に協力する<strong>フレンドリー会員</strong>になると、<strong>月4回の清掃で1,000円引き・月8回で2,000円引き</strong>になります(公式FAQ確認)。なお<strong>2026年12月25日時点で、会費が割引になるキャンペーンは公式の料金ページに掲載されていません</strong>。最新のキャンペーンは公式サイトでご確認ください。
                </p>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">解約・休会の方法(アプリで完結・締め日は毎月10日)</h2>
                <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  <li>・<strong>解約</strong>: アプリ【メニュー&gt;退会の手続き】またはマイページから(電話・メール不可)。<strong>1〜10日の手続き=当月末解約/11日以降=翌月末解約</strong></li>
                  <li>・<strong>休会(月額プランのみ)</strong>: アプリからプラン変更で1・2・3ヶ月を選択(月単位・延長不可)。<strong>手続き料・休会中会費とも無料</strong></li>
                  <li>・支払い済み契約期間中の解約や、未納がある場合のアプリ退会手続きは不可</li>
                </ul>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">第三者の満足度調査とアプリの評価</h2>
                <p className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>オリコン顧客満足度調査(2026年・24時間ジム)で、chocoZAPは調査対象9社のうち<strong>総合5位・68.0点</strong>でした(1位 FIT-EASY 73.1点・2位 エニタイムフィットネス 72.4点・3位 FiT24 72.0点・4位 ジョイフィット24 70.7点)。回答者は過去3年以内に24時間ジムを利用し料金を把握している3,438人で、調査期間は2025/10/20〜11/07(ほか2024年・2023年の調査分を含む)と公表されています。</p>
                <div className="overflow-x-auto my-3">
                  <table className="bf-table w-full text-sm">
                    <thead><tr><th className="px-3 py-2.5 text-left">評価項目</th><th className="px-3 py-2.5 text-left">chocoZAPの得点</th></tr></thead>
                    <tbody>
                      <tr><td className="px-3 py-2.5">通いやすさ</td><td className="px-3 py-2.5">76.1点(第5位)</td></tr>
                      <tr><td className="px-3 py-2.5">コストパフォーマンス</td><td className="px-3 py-2.5">74.7点</td></tr>
                      <tr><td className="px-3 py-2.5">入会手続き</td><td className="px-3 py-2.5">70.2点(第5位)</td></tr>
                      <tr><td className="px-3 py-2.5">衛生管理</td><td className="px-3 py-2.5">66.4点(第5位)</td></tr>
                      <tr><td className="px-3 py-2.5">セキュリティ体制</td><td className="px-3 py-2.5">66.2点(第5位)</td></tr>
                      <tr><td className="px-3 py-2.5">施設の充実さ</td><td className="px-3 py-2.5">57.6点(第5位)</td></tr>
                      <tr><td className="px-3 py-2.5">継続意向／推奨意向</td><td className="px-3 py-2.5">88.2%／72.3%</td></tr>
                      <tr><td className="px-3 py-2.5">年代別(10・20代)</td><td className="px-3 py-2.5">71.3点(第2位)</td></tr>
                    </tbody>
                  </table>
                </div>
                <p className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>公式アプリ「チョコザップ」のApp Storeでの評価は<strong>★4.2(138,500件・2026年12月25日取得)</strong>です。直近の投稿500件の内訳は、本記事上部の「App Storeの直近の投稿500件の内訳」に掲載しています。</p>
                <p className="text-[11px]" style={{ color: "var(--bf-muted)" }}>出典:<a href="https://life.oricon.co.jp/rank_fitness/24hours/company/chocozap/" target="_blank" rel="nofollow noopener" className="underline">オリコン顧客満足度 chocoZAPの評判・口コミ</a>(ランキング更新日 2026/02/02)・App Store(iTunes Search APIの表示値・2026年12月25日取得)。オリコンは2026年12月3日に閲覧。本記事上部のGoogleマップの口コミ3件は当サイトが選んで引用したもので、件数を集計したものではありません。</p>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">支払いの時期と方法(公式料金ページ・2026年12月3日確認)</h2>
                <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  <li>・月額プランは<strong>毎月11日に自動更新</strong>され、20日までの間に翌月分の会費3,278円(税込)が決済されます</li>
                  <li>・年額プランは入会手続き完了と同時に<strong>年会費32,780円(税込)</strong>を決済(月あたり約2,731円)。12か月ごとの自動更新です</li>
                  <li>・決済はクレジットカード(VISA・Mastercard・JCB・American Express・Diners Club)。都度払いができる店舗では、クレジットカードに加えPayPay・LINE Payも使えます</li>
                  <li>・解約金はかかりません。毎月10日までの解約手続きで当月末解約、11日以降は翌月末解約です</li>
                </ul>
              </section>
              <section className="mb-8">
                <h2 className="bf-h2 mb-3">チョコザップの料金でよくある質問</h2>
                <div className="space-y-2">
                  {chocoFaqs.map((f, i) => (
                    <details key={i} className="bf-card group">
                      <summary className="cursor-pointer px-4 py-3 font-bold text-sm flex justify-between items-center">
                        {f.q}<span className="group-open:rotate-45 transition-transform text-lg shrink-0 ml-3" style={{ color: "var(--bf-primary)" }}>＋</span>
                      </summary>
                      <p className="px-4 pb-4 text-sm leading-7" style={{ color: "var(--bf-muted)" }}>{f.a}</p>
                    </details>
                  ))}
                </div>
                <p className="text-[11px] mt-3" style={{ color: "var(--bf-muted)" }}>※本セクションの料金・規定はchocoZAP公式サイト・公式FAQ・利用規約で確認した情報です(料金・年額プラン・休会は2026年12月25日、その他は2026年8月2日〜12月3日)。変更される場合があるため、申込前に公式サイトでご確認ください。</p>
              </section>
            </div>
          )}
          {f24 && (
            <div className="mt-12">
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">FIT24の店舗別の料金【公式掲載の全{f24.stores.length}店舗を実査・{f24.surveyedAt.replace(/-/g, "/")}】</h2>
                <div className="bf-card p-5 mb-5" style={{ borderLeft: "4px solid var(--bf-primary)" }}>
                  <p className="font-bold mb-2">月会費は実質2パターンです</p>
                  <ul className="text-sm leading-7 space-y-1" style={{ color: "var(--bf-muted)" }}>
                    <li>・<strong>{f24.stores.filter((s) => s.regular === "6,980").length}店舗 = 月6,980円(税込7,678円)</strong>/<strong>{f24.stores.filter((s) => s.regular === "7,480").length}店舗のみ 月7,480円(税込8,228円)</strong></li>
                    <li>・前回(2026/08/02)の実査時は118店舗でした。その後、茂原店(2026/10/16)・いずみ中央店(10/23)・春日井店(11/1)・大阪千里店(12/10)・羽村店(12/16)がオープンし、新潟寺尾店(2027/1/8)がオープン予定として掲載されています。瑞穂店は閉店と表示されています。新しい6店舗の通常プランはいずれも6,980円です</li>
                    <li>・家族プラン3,980円(税込4,378円)・U22プラン4,980円(税込5,478円)・高校生プラン(親権者が会員なら<strong>0円</strong>)は<strong>全店一律</strong></li>
                    <li>・公式店舗ページの大きな価格表示は<strong>税抜</strong>(税込=×1.1)</li>
                  </ul>
                </div>
                <h3 className="font-bold mb-2">通常プランが7,480円の7店舗(それ以外はすべて6,980円)</h3>
                <div className="overflow-x-auto mb-5">
                  <table className="bf-table w-full text-sm">
                    <thead><tr><th className="px-3 py-2.5 text-left">店舗</th><th className="px-3 py-2.5 text-left">都道府県</th><th className="px-3 py-2.5 text-left">通常プラン</th></tr></thead>
                    <tbody>
                      {f24.stores.filter((s) => s.regular === "7,480").map((s) => (
                        <tr key={s.name}><td className="px-3 py-2.5 font-bold">{s.name}</td><td className="px-3 py-2.5">{s.pref}</td><td className="px-3 py-2.5">7,480円(税込8,228円)</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <details className="bf-card">
                  <summary className="cursor-pointer px-4 py-3 font-bold text-sm">全{f24.stores.length}店舗の月会費一覧を開く(都道府県別・公式店舗ページ全数実査)</summary>
                  <div className="px-4 pb-4">
                    {Object.entries(f24Prefs).map(([pref, list]) => (
                      <div key={pref} className="mt-3">
                        <p className="font-bold text-sm mb-1">{pref}({list.length}店)</p>
                        <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs" style={{ color: "var(--bf-muted)" }}>
                          {list.map((s) => (
                            <li key={s.name}>{s.name} {s.regular}円{s.golf ? "・ゴルフ併設" : ""}{s.opening ? `(${s.opening}オープン予定)` : ""}</li>
                          ))}
                        </ul>
                      </div>
                    ))}
                    <p className="text-[11px] mt-3" style={{ color: "var(--bf-muted)" }}>※税抜表示(税込=×1.1)。家族3,980円・U22 4,980円・高校生(親権者会員0円/単独2,980円)は全店一律のため省略。{f24.surveyedAt.replace(/-/g, "/")}に公式各店舗ページで実査。</p>
                  </div>
                </details>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">初期費用と支払い方法</h2>
                <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  <li>・<strong>入会金なし</strong>(公式に徴収の記載なし)。初期費用は<strong>事務手数料2,000円(税込2,200円)のみ</strong></li>
                  <li>・新規契約時は「事務手数料+月会費2ヶ月分(初月は日割り)」を一括決済。月会費は前月20日に翌月分を決済</li>
                  <li>・支払いは<strong>クレジットカードのみ</strong>(現金不可。Visa/Master/JCB/AmEx等・デビット/プリペイド可)</li>
                </ul>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">割引・お得なプラン(公式確認2026/08/02)</h2>
                <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  <li>・<strong>高校生プラン: 親権者が会員なら月0円</strong>(単独契約は2,980円。利用は7時〜20時・手続きは店頭で親権者同伴)</li>
                  <li>・<strong>家族プラン3,980円</strong>: 2人目以降は人数の上限なし。家族1名が通常等のプラン契約を維持していることが条件(同居/家族の証明書類が必要)</li>
                  <li>・<strong>紹介割</strong>(マイページ申込・1ヶ月以内に2名以上紹介なら人数分の月数が割引)/<strong>乗りかえ割</strong>(店舗限定・月額制ジムの在籍証明が必要)</li>
                  <li>・<strong>契約ロッカー最大2ヶ月無料</strong>(一部店舗・満室次第終了)/<strong>ジム&ゴルフ会員</strong>(対象16店舗・月12,000〜18,000円税抜)</li>
                  <li>・<strong>退会後6ヶ月間は入会キャンペーン特典の対象外</strong>(公式QA)</li>
                </ul>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">退会・休会の方法(店頭に行かずマイページで完結)</h2>
                <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  <li>・<strong>退会</strong>: マイページ『契約管理』→『退会』で完結。最終支払いは退会前月の20日決済分</li>
                  <li>・<strong>休会</strong>: マイページから休会プランへ変更。毎月10日までの手続きで翌月から適用・期間無期限。<strong>休会中は管理費 月1,100円(税込)</strong></li>
                  <li>・休会できないケース: 利用開始2ヶ月以内/キャンペーン在籍条件中/退会手続き済み 等</li>
                  <li>・解約金・違約金の記載なし(キャンペーン利用時は在籍条件あり)</li>
                </ul>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">第三者の満足度調査:オリコン顧客満足度(2026年・24時間ジム)</h2>
                <p className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>FiT24は、調査対象9社のうち<strong>総合3位・72.0点</strong>でした(1位 FIT-EASY 73.1点・2位 エニタイムフィットネス 72.4点・4位 ジョイフィット24 70.7点・5位 chocoZAP 68.0点)。回答者は過去3年以内に24時間ジムを利用し料金を把握している3,438人で、調査期間は2025/10/20〜11/07(ほか2024年・2023年の調査分を含む)と公表されています。</p>
                <div className="overflow-x-auto my-3">
                  <table className="bf-table w-full text-sm">
                    <thead><tr><th className="px-3 py-2.5 text-left">評価項目</th><th className="px-3 py-2.5 text-left">FiT24の得点</th></tr></thead>
                    <tbody>
                      <tr><td className="px-3 py-2.5">通いやすさ</td><td className="px-3 py-2.5">79.3点</td></tr>
                      <tr><td className="px-3 py-2.5">コストパフォーマンス</td><td className="px-3 py-2.5">73.8点</td></tr>
                      <tr><td className="px-3 py-2.5">入会手続き</td><td className="px-3 py-2.5">73.7点</td></tr>
                      <tr><td className="px-3 py-2.5">衛生管理</td><td className="px-3 py-2.5">72.4点</td></tr>
                      <tr><td className="px-3 py-2.5">セキュリティ体制</td><td className="px-3 py-2.5">71.7点</td></tr>
                      <tr><td className="px-3 py-2.5">施設の充実さ</td><td className="px-3 py-2.5">65.6点(第4位)</td></tr>
                      <tr><td className="px-3 py-2.5">継続意向／推奨意向</td><td className="px-3 py-2.5">88.2%／76.4%</td></tr>
                    </tbody>
                  </table>
                </div>
                <p className="text-[11px]" style={{ color: "var(--bf-muted)" }}>出典:<a href="https://life.oricon.co.jp/rank_fitness/24hours/company/fit24/" target="_blank" rel="nofollow noopener" className="underline">オリコン顧客満足度 FiT24の評判・口コミ</a>・<a href="https://life.oricon.co.jp/rank_fitness/24hours/" target="_blank" rel="nofollow noopener" className="underline">24時間ジムランキング</a>(2026年12月3日閲覧・ランキング更新日 2026/02/02)。本記事上部のGoogleマップの口コミは当サイトが内容ごとに選んで引用したもので、件数を集計したものではありません。満足度を数で比べる場合は、こちらの調査結果をご参照ください。</p>
              </section>
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">公式のよくある質問で確認できること(2026/12/24)</h2>
                <ul className="text-sm leading-8" style={{ color: "var(--bf-muted)" }}>
                  <li>・<strong>無料体験会</strong>:全店舗で実施(事前予約制・マイページの予約スケジュールから)。スタッフ対応時間内は予約なしで見学もできます</li>
                  <li>・<strong>スタッフ不在の時間帯</strong>も24時間利用できます。マシンの使い方はスタッフ対応時間内に案内があり、個人別のトレーニングメニューの作成は行っていません</li>
                  <li>・<strong>シャワー</strong>:店舗により4〜6室、追加料金なしで24時間利用可。1回15〜20分が目安。リンスインシャンプー・ボディソープあり、タオルなし</li>
                  <li>・<strong>ロッカー</strong>:無料ロッカーはなく、扉・鍵のない荷物置き場(防犯カメラあり)。鍵付きは有料の契約ロッカー(所属店舗のみ)</li>
                  <li>・<strong>1dayチケット</strong>:利用日の0:00〜23:59、当日は出入り自由。18歳未満・高校生は利用不可。休会中の会員も利用可</li>
                  <li>・<strong>休会</strong>中も永久割引・長期在籍特典などの権利は保持されます。退会後6か月間は入会キャンペーン特典の対象外です</li>
                </ul>
                <p className="text-[11px] mt-2" style={{ color: "var(--bf-muted)" }}>出典:<a href="https://www.fit24.jp/qa/" target="_blank" rel="nofollow noopener" className="underline">FiT24公式 よくある質問</a>(2026年12月24日確認)</p>
              </section>
              <section className="mb-8">
                <h2 className="bf-h2 mb-3">FIT24の料金でよくある質問</h2>
                <div className="space-y-2">
                  {f24Faqs.map((f, i) => (
                    <details key={i} className="bf-card group">
                      <summary className="cursor-pointer px-4 py-3 font-bold text-sm flex justify-between items-center">
                        {f.q}<span className="group-open:rotate-45 transition-transform text-lg shrink-0 ml-3" style={{ color: "var(--bf-primary)" }}>＋</span>
                      </summary>
                      <p className="px-4 pb-4 text-sm leading-7" style={{ color: "var(--bf-muted)" }}>{f.a}</p>
                    </details>
                  ))}
                </div>
                <p className="text-[11px] mt-3" style={{ color: "var(--bf-muted)" }}>※店舗数・店舗別の月会費は{f24.surveyedAt.replace(/-/g, "/")}に公式の全店舗ページで、支払い・退会・休会は同日に公式のよくある質問で確認しました。事務手数料の金額・割引制度は2026/08/02に公式サイトで確認した情報です。変更される場合があるため、申込前に公式サイトでご確認ください。</p>
              </section>
            </div>
          )}
          {area && (
            <div className="mt-12">
              {area.priceRange && (
                <section className="mb-10">
                  <h2 className="bf-h2 mb-4">{area.areaName}のパーソナルジム料金相場（1回あたり換算・当サイト集計）</h2>
                  <div className="overflow-x-auto">
                    <table className="bf-table w-full text-sm">
                      <tbody>
                        <tr><th className="text-left px-4 py-3">最安クラス</th><td className="px-4 py-3 font-bold">1回あたり {area.priceRange.min.toLocaleString()}円〜</td></tr>
                        <tr><th className="text-left px-4 py-3">中央値の目安</th><td className="px-4 py-3">1回あたり {area.priceRange.mid.toLocaleString()}円前後</td></tr>
                        <tr><th className="text-left px-4 py-3">高価格帯</th><td className="px-4 py-3">1回あたり 〜{area.priceRange.max.toLocaleString()}円</td></tr>
                      </tbody>
                    </table>
                  </div>
                  <p className="text-[11px] mt-2" style={{ color: "var(--bf-muted)" }}>※<strong>1回あたり＝コース総額÷回数</strong>で換算した値（税込）です。当サイト掲載の{area.areaName}のパーソナルジム{area.total}件のコースプランの分布から算出した目安で、入会金は含みません。回数の異なるプランを公平に比較するための指標です。最新の料金は各公式サイトでご確認ください。</p>
                </section>
              )}
              <section className="mb-10">
                <h2 className="bf-h2 mb-4">{area.areaName}のジムを条件で絞り込む</h2>
                <div className="flex flex-wrap gap-2">
                  <Link href={area.listPath} className="bf-chip-link">すべての{area.areaName}のジムを見る（{area.total}件）</Link>
                </div>
              </section>
              <section className="mb-8">
                <h2 className="bf-h2 mb-3">よくある質問</h2>
                <div className="space-y-2">
                  {areaFaqs.map((f, i) => (
                    <details key={i} className="bf-card group">
                      <summary className="cursor-pointer px-4 py-3 font-bold text-sm flex justify-between items-center">
                        {f.q}<span className="group-open:rotate-45 transition-transform text-lg shrink-0 ml-3" style={{ color: "var(--bf-primary)" }}>＋</span>
                      </summary>
                      <p className="px-4 pb-4 text-sm leading-7" style={{ color: "var(--bf-muted)" }}>{f.a}</p>
                    </details>
                  ))}
                </div>
              </section>
            </div>
          )}
        </>
      ) : area ? (
        <DataAreaArticle areaName={area.areaName} total={area.total} cards={area.cards} priceRange={area.priceRange} listPath={area.listPath} />
      ) : (
        <p className="text-sm text-gray-500">本文の移行処理中です。</p>
      )}

      {showStores && (() => {
        const byPref: Record<string, typeof brandStores> = {};
        for (const st of brandStores) (byPref[st.pref] ||= []).push(st);
        const prefOrder = Object.keys(byPref).sort((a, b) => (byPref[a][0].prefCode || "z").localeCompare(byPref[b][0].prefCode || "z"));
        return (
          <section className="mt-12" id="stores">
            <h2 className="bf-h2 mb-3">{bp!.name}の店舗一覧・実データ（当サイト集計）</h2>
            <div className="bf-card p-5 mb-4">
              <div className="grid grid-cols-3 gap-3 text-center">
                <div><p className="text-2xl font-extrabold" style={{ color: "var(--bf-primary)" }}>{brandStores.length}</p><p className="text-xs text-gray-500 mt-0.5">掲載店舗数</p></div>
                <div><p className="text-2xl font-extrabold" style={{ color: "var(--bf-primary)" }}>{brandStores.filter((s) => s.freeJoin).length}</p><p className="text-xs text-gray-500 mt-0.5">入会金0円プランあり</p></div>
                <div><p className="text-2xl font-extrabold" style={{ color: "var(--bf-primary)" }}>{bsAvg ? `★${bsAvg.toFixed(2)}` : "—"}</p><p className="text-xs text-gray-500 mt-0.5">Google口コミ平均{bsRated.length > 0 ? `（${bsRated.length}店）` : ""}</p></div>
              </div>
              <p className="text-[11px] text-gray-400 mt-3">※当サイト掲載の{bp!.name}店舗データベースと、Googleマップの実測評点（2026年7月取得）を集計した値です。店舗ごとの料金プラン・アクセス・口コミは各店舗ページでご確認ください。</p>
            </div>
            <div className="space-y-2">
              {prefOrder.map((pref) => (
                <details key={pref} className="bf-card" open={prefOrder.length <= 4}>
                  <summary className="cursor-pointer px-4 py-3 font-bold text-sm">{pref}（{byPref[pref].length}店）</summary>
                  <ul className="px-4 pb-4 flex flex-wrap gap-2">
                    {byPref[pref].map((st) => (
                      <li key={st.path}>
                        <StoreLink href={st.path} className="bf-chip-link">{st.name}{typeof st.rating === "number" ? ` ★${st.rating.toFixed(1)}` : ""}</StoreLink>
                      </li>
                    ))}
                  </ul>
                </details>
              ))}
            </div>
          </section>
        );
      })()}

      {isBrand && (() => {
        // 他ブランド記事への相互リンク(2026-10-22 追加: 登録済みのブランド記事から未クロールの記事へ巡回経路を作る)
        const list = [
          ...brandPriceSlugs().map((slug) => ({ slug, name: brandPrice(slug)?.name as string | undefined })),
          ...EXTRA_BRAND_ARTICLES,
        ].filter((b) => b.name && b.slug !== prm.slug);
        return (
          <section className="mt-12 bf-card p-5">
            <h2 className="bf-h2 mb-3">ほかのジムブランドの料金・口コミ記事</h2>
            <ul className="flex flex-wrap gap-2 text-sm">
              {list.map((b) => (
                <li key={b.slug}><Link href={`/articles/brand/${b.slug}`} className="bf-chip-link">{b.name}</Link></li>
              ))}
            </ul>
          </section>
        );
      })()}

      {siblings.length > 0 && (
        <section className="mt-12 bf-card p-5">
          <h2 className="bf-h2 mb-3">同じエリアの特集記事</h2>
          <ul className="grid sm:grid-cols-2 gap-2 text-sm">
            {siblings.map((sib) => (
              <li key={sib.path}>
                <StoreLink href={sib.path} className="font-semibold hover:underline" style={{ color: "var(--bf-primary)" }}>{sib.name}</StoreLink>
              </li>
            ))}
          </ul>
        </section>
      )}

      {(() => {
        const sb = JSON.parse(fs.readFileSync(path.join(process.cwd(), "data", "article-sidebar.json"), "utf-8"));
        const meta = urlMeta();
        const t = (href: string) => (meta[href]?.title || "").split("｜")[0];
        return (
          <div className="mt-12 space-y-8">
            <section className="bf-card p-5">
              <h2 className="bf-h2 mb-3">タグから探す</h2>
              <div className="flex flex-wrap gap-2">
                {sb.tags.map(([href, label]: [string, string]) => (
                  <Link key={href} href={featurePathForTag(href)} className="bf-chip-link">{label}</Link>
                ))}
              </div>
            </section>
            <section className="bf-card p-5">
              <h2 className="bf-h2 mb-3">新着記事</h2>
              <ul className="space-y-2 text-sm">
                {sb.new.map((href: string) => t(href) && (
                  <li key={href}><Link href={href} className="font-semibold hover:underline" style={{ color: "var(--bf-primary)" }}>{t(href)}</Link></li>
                ))}
              </ul>
            </section>
            <section className="bf-card p-5">
              <h2 className="bf-h2 mb-3">人気の記事</h2>
              <ul className="space-y-2 text-sm">
                {sb.popular.map((href: string) => t(href) && (
                  <li key={href}><Link href={href} className="font-semibold hover:underline" style={{ color: "var(--bf-primary)" }}>{t(href)}</Link></li>
                ))}
              </ul>
            </section>
          </div>
        );
      })()}
      </div>
    </article>
  );
}
