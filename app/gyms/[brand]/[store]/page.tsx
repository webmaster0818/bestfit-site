import fs from "fs";
import path from "path";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { isStoreHidden, REMOVED_STORES } from "@/lib/store-visibility";
import StoreLink from "@/components/StoreLink";
import { stores, metaFor, brands, storeReviews, brandPrice, listPaths, articleHtml } from "@/lib/data";
import { IcoPin, IcoTrain, IcoYen, IcoClock, IcoPhone, IcoStore, IcoChevron } from "@/components/Ico";
import PageHero from "@/components/PageHero";
import { planPriceLabel } from "@/lib/data";
import { isSeoPilot, freshRating, storeDisplayName, compareRows, areaPerSessionMedian, storeFaq } from "@/lib/store-seo";
import StoreDetailV2, { type StoreV2 } from "@/components/StoreDetailV2";
import storeV2Data from "@/data/store-v2.json";

// 新レイアウト（2026-12-26 見本・12-28 公開開始）：data/store-v2.json に照合済みデータがある店舗だけ新レイアウトで出す。
// 公開は data/store-visibility.json の show に入れた店だけ（非公開店は上の HiddenStorePage のまま noindex）
const STORE_V2 = storeV2Data as unknown as Record<string, StoreV2>;
function v2For(p: string): StoreV2 | null {
  const v = STORE_V2[p];
  return v && typeof v === "object" && "courses" in v ? v : null;
}

// 現行サイト踏襲: カテゴリ別の全項目マスタ(該当=青・非該当=薄グレー表示)
const FEATURE_CATEGORIES: { en: string; ja: string; items: string[] }[] = [
  { en: "Service", ja: "サービス", items: ["月額制", "女性専用", "食事指導", "入会金不要", "通い放題", "ウォーターサーバー", "早朝深夜", "トライアルプラン", "モニタープラン"] },
  { en: "Trainer", ja: "トレーナー", items: ["女性トレーナー在籍", "トレーナー担当制", "トレーナー変動制", "トレーナー指名あり(有料)"] },
  { en: "Facility", ja: "施設", items: ["施設", "子連れOK", "駐車場", "完全個室", "半個室", "シャワー", "パウダールーム", "手ぶらOK", "シューズ預かり"] },
  { en: "Machine", ja: "トレーニング種類・器具", items: ["フリーウエイト", "チューブ", "マシン", "自重", "EMS", "加圧", "キックボクシング", "有酸素マシン", "HIIT"] },
  { en: "Nutrition coaching", ja: "食事指導", items: ["毎日", "毎食", "LINE", "専用アプリ", "食事報告必須", "食事報告自由", "食事制限管理", "厳しい制限無し", "管理栄養士", "カロリー計算", "メニューアドバイス", "レシピ提供"] },
  { en: "Purpose", ja: "トレーニング目的", items: ["ダイエット", "筋力アップ(バルクアップ)", "ボディシェイプ", "脱・リバウンド", "肩こり改善", "姿勢改善", "アンチエイジング", "健康診断の数値改善", "健康・体型維持", "運動不足解消", "ストレス発散", "産後ダイエット"] },
];
const RENTAL_ITEM_MAP: Record<string, string> = { "8CMxu7D9N8vxonZd": "ウェア", "6yWXeMc7LMI1deai": "シューズ", "rmNeHCFxvd5Sf6Jt": "タオル" };
// 行ごとの個数を揃えるための均等分割(例: 9個→3+3+3、12個→4+4+4、7個→4+3)
// 構造化データの streetAddress は、addressRegion（都道府県）・addressLocality（市区町村）と重ならないよう、先頭の都道府県名・市区町村名を外す（tomomi-2 1586182943129215018）
function streetOnly(addr: string, pref?: string, city?: string): string {
  let a = addr.trim();
  if (pref && a.startsWith(pref)) a = a.slice(pref.length);
  if (city && a.startsWith(city)) a = a.slice(city.length);
  return a.trim() || addr;
}

function balancedRows<T>(items: T[], maxPerRow = 4): T[][] {
  if (items.length === 0) return [];
  const rows = Math.ceil(items.length / maxPerRow);
  const base = Math.floor(items.length / rows);
  const extra = items.length % rows;
  const out: T[][] = [];
  let i = 0;
  for (let r = 0; r < rows; r++) {
    const size = base + (r < extra ? 1 : 0);
    out.push(items.slice(i, i + size));
    i += size;
  }
  return out;
}

const RENTAL_TYPES: { key: string; label: string }[] = [
  { key: "free", label: "無料" },
  { key: "paid", label: "有料" },
  { key: "unavailable", label: "レンタル不可" },
];

export const dynamicParams = false;

export function generateStaticParams() {
  // 非公開の店舗も同じURLに「非公開の案内」だけのページを出す（Cloudflare Pages が削除済みページを最大1週間出し続けるため上書きする・12/25）
  return [...Object.keys(stores()), ...REMOVED_STORES.filter((p) => !stores()[p])]
    .map((p) => p.split("/"))
    .map((seg) => ({ brand: seg[2], store: seg[3] }));
}

function pagePath(params: { brand: string; store: string }) {
  return `/gyms/${params.brand}/${params.store}`;
}

// urls-meta に description が無い店舗(約1,250件)は、店舗データの店名・住所だけで作る(推測の文言は入れない)
function storeDesc(p: string, brandSlug: string) {
  const s = stores()[p];
  if (!s) return undefined;
  const brand = Object.values(brands()).find((b) => b.slug.toLowerCase() === brandSlug.toLowerCase());
  const name = `${brand?.name || ""} ${s.name}`.trim();
  const addr = typeof s.address === "string" && s.address.trim() ? `（${s.address.trim()}）` : "";
  return `${name}${addr}の料金プラン・体験・アクセス・設備をまとめた店舗ページです。近くのパーソナルジムとも比較できます。`;
}

const HIDDEN_TITLE = "このページは現在非公開です";

function HiddenStorePage() {
  return (
    <div className="max-w-2xl mx-auto px-4 py-16 text-center">
      <h1 className="text-xl font-bold mb-4">{HIDDEN_TITLE}</h1>
      <p className="mb-8">このページは、掲載内容の確認のため、現在非公開にしています。</p>
      <p className="flex flex-wrap justify-center gap-4">
        <Link href="/" className="underline" style={{ color: "var(--bf-primary)" }}>トップページへ</Link>
        <Link href="/gyms/list" className="underline" style={{ color: "var(--bf-primary)" }}>ジムを探す（一覧）へ</Link>
      </p>
    </div>
  );
}

// 2026-12-30: ページ側の openGraph は layout の openGraph を丸ごと置き換えるため、images を明示しないと og:image が消える（433店すべてで欠落・tomomi-2 指摘）。
// 店の公式画像は使わない（画像を載せられない店があるため）。サイト共通の画像に揃える。
const STORE_OG_IMAGE = "https://fit-best.com/og.jpg";

export async function generateMetadata({ params }: { params: Promise<{ brand: string; store: string }> }): Promise<Metadata> {
  const prm = await params;
  if (isStoreHidden(pagePath(prm))) {
    // 2026-12-31 公開前チェック [1a]・[10]（tomomi-2 fit-best 1587987963932057612）：
    // canonical は自分のURL。title は URL のパスだけで一つずつ別にする（店名・住所などの店舗データは出さない）。og の title も同じ。noindex, follow はそのまま
    const hp = pagePath(prm);
    const ht = `非公開のページ（${hp}）`;
    return { title: { absolute: `${ht}｜BEST-FIT` }, description: "このページは、掲載内容の確認のため、現在非公開にしています。", robots: { index: false, follow: true }, alternates: { canonical: `https://fit-best.com${hp}` }, openGraph: { title: ht, description: "このページは、掲載内容の確認のため、現在非公開にしています。", images: [STORE_OG_IMAGE] }, twitter: { card: "summary_large_image", images: [STORE_OG_IMAGE] } };
  }
  const p = pagePath(prm);
  const m = metaFor(p);
  if (!m) return {};
  const v2m = v2For(p);
  if (v2m) {
    const s = stores()[p];
    const brand = Object.values(brands()).find((b) => b.slug.toLowerCase() === prm.brand.toLowerCase());
    const nm = `${brand?.name || ""} ${s?.name || ""}`.trim();
    const unit = /月額/.test(v2m.glance.cheapest.unit) ? "月額" : "";
    const desc = `${nm}の料金（${v2m.glance.cheapest.label} ${unit}${v2m.glance.cheapest.price.toLocaleString()}円〜）、3か月の総額、近隣ジムとの料金比較、体験・入会金、アクセス・営業時間を掲載しています。`;
    return {
      title: { absolute: `${nm}の料金・体験・行き方｜BEST-FIT` },
      description: desc,
      robots: { index: true, follow: true },
      alternates: { canonical: `https://fit-best.com${p}` },
      openGraph: { title: `${nm}の料金・体験・行き方`, description: desc, images: [STORE_OG_IMAGE] },
      twitter: { card: "summary_large_image", images: [STORE_OG_IMAGE] },
    };
  }
  // 試験導入店（lib/store-seo.ts）：title に読みを入れ、取得30日以内の Google 評点がある店だけ「口コミ・評判」を入れる
  if (isSeoPilot(p)) {
    const s = stores()[p];
    const brand = Object.values(brands()).find((b) => b.slug.toLowerCase() === prm.brand.toLowerCase());
    const dn = storeDisplayName(brand?.name || "", prm.brand, s?.name || "");
    const fr = freshRating(p);
    return {
      title: { absolute: fr ? `${dn}の口コミ・評判・料金｜BEST-FIT` : `${dn}の料金・アクセス｜BEST-FIT` },
      description: `${dn}${s?.address ? `（${s.address}）` : ""}の${fr ? "Googleの口コミ評価、" : ""}料金プラン、近くのパーソナルジムとの料金比較、よくある質問をまとめた店舗ページです。`,
      alternates: m.canonical ? { canonical: m.canonical } : undefined,
    };
  }
  return {
    title: { absolute: m.title },
    description: m.desc || storeDesc(p, prm.brand),
    alternates: m.canonical ? { canonical: m.canonical } : undefined,
  };
}

const yen = (n: number | null | undefined) =>
  typeof n === "number" ? `${n.toLocaleString()}円` : "—";

export default async function StorePage({ params }: { params: Promise<{ brand: string; store: string }> }) {
  const prm = await params;
  const p = pagePath(prm);
  if (isStoreHidden(p)) return <HiddenStorePage />; // 一時非公開(data/store-visibility.json)：店舗データは一切出さない
  if (!stores()[p]) notFound();
  const s = stores()[p];
  const m = metaFor(p);
  const brand = Object.values(brands()).find((b) => b.slug.toLowerCase() === prm.brand.toLowerCase());
  // ブランド記事への逆リンク(双方向ハブ化・2026-07-31)。店舗ブランドslug→記事slugの差異を吸収
  const ARTICLE_SLUG_MAP: Record<string, string> = { katagiri: "katagirijuku", miyazakigym: "miyazaki-gym", bconcept: "b-concept", tpg: "the-personal-gym" };
  const articleSlug = ARTICLE_SLUG_MAP[prm.brand.toLowerCase()] || prm.brand.toLowerCase();
  // 2026-11-28: brand-price に無いブランド記事（11/27 提携の gymcube・workoutholic・exe）も本文があれば逆リンクする
  const brandArticleHref = brandPrice(articleSlug) || articleHtml(`/articles/brand/${articleSlug}`) ? `/articles/brand/${articleSlug}` : null;
  // 2026-12-08: 公式の受付状況などの注記（data/store-notices.json・確認日と出典つきの事実だけ）
  const storeNotice: { text: string; source: string } | undefined = (() => {
    try { return JSON.parse(fs.readFileSync(path.join(process.cwd(), "data", "store-notices.json"), "utf-8"))[p]; } catch { return undefined; }
  })();
  const plans: any[] = Array.isArray(s.pricePlans) ? s.pricePlans : [];
  const features: any[] = Array.isArray(s.features) ? s.features : [];
  // 2026-12-26: 非公開店は件数を切る前に外す（公開店が増えると近い順・同ブランドの公開店で自動的に埋まる）
  // 近隣店舗: CMSのnearbyStoresは全nullのため、concierge座標DBから実距離で算出(ブランド不問・4件)
  const nearby: { path: string; label: string; access: string; km: number | null }[] = (() => {
    try {
      const cs = JSON.parse(fs.readFileSync(path.join(process.cwd(), "data", "concierge-stores.json"), "utf-8")) as any[];
      const byPath = new Map(cs.map((x) => [x.path, x]));
      const meC = byPath.get(p);
      const validTargets = cs.filter((x) => x.path !== p && !isStoreHidden(x.path) && (stores() as Record<string, any>)[x.path]);
      if (meC && typeof meC.lat === "number" && typeof meC.lng === "number") {
        const R = 6371;
        const dist = (a: any, b: any) => {
          const dLat = ((b.lat - a.lat) * Math.PI) / 180, dLng = ((b.lng - a.lng) * Math.PI) / 180;
          const s2 = Math.sin(dLat / 2) ** 2 + Math.cos((a.lat * Math.PI) / 180) * Math.cos((b.lat * Math.PI) / 180) * Math.sin(dLng / 2) ** 2;
          return R * 2 * Math.atan2(Math.sqrt(s2), Math.sqrt(1 - s2));
        };
        return validTargets
          .filter((x) => typeof x.lat === "number" && typeof x.lng === "number")
          .map((x) => ({ path: x.path, label: `${x.brand || ""} ${x.name || ""}`.trim(), access: x.access || "", km: Math.round(dist(meC, x) * 10) / 10 }))
          .sort((a, b) => (a.km ?? 999) - (b.km ?? 999))
          .slice(0, 4);
      }
      // 座標なし店舗: 同市区の店舗から4件
      const all = stores() as Record<string, any>;
      const sameArea = Object.entries(all)
        .filter(([sp, st2]) => sp !== p && !isStoreHidden(sp) && (st2._wardCode ? st2._wardCode === s._wardCode : st2._cityCode === s._cityCode))
        .slice(0, 4)
        .map(([sp, st2]) => {
          const b2 = Object.values(brands()).find((x) => x.brandId === st2.brandId);
          return { path: sp, label: `${b2?.name || ""} ${st2.name || ""}`.trim(), access: st2.access || "", km: null };
        });
      return sameArea;
    } catch {
      return [];
    }
  })();
  const allStores = stores();
  const sameBrand = Object.entries(allStores)
    .filter(([path]) => path.split("/")[2] === prm.brand.toLowerCase() && path !== p && !isStoreHidden(path))
    .slice(0, 12)
    .map(([path, st]: [string, any]) => ({ path, name: st.name, city: st._cityName as string | undefined }));
  const v2 = v2For(p);
  if (v2) {
    const nm = `${brand?.name || ""} ${s.name}`.trim();
    const prefName = s._prefName as string | undefined;
    const ld = {
      "@context": "https://schema.org",
      "@type": "ExerciseGym",
      name: nm,
      ...(v2.address ? { address: { "@type": "PostalAddress", addressCountry: "JP", ...(prefName ? { addressRegion: prefName } : {}), ...(s._cityName ? { addressLocality: s._cityName } : {}), streetAddress: streetOnly(v2.address, prefName, s._cityName) } } : {}),
      ...(v2.openingHoursLd ? { openingHours: v2.openingHoursLd } : {}),
      priceRange: `${/月額/.test(v2.glance.cheapest.unit) ? "月額" : ""}${v2.glance.cheapest.price.toLocaleString()}円〜`,
      url: `https://fit-best.com${p}`,
    };
    const crumbs = [
      { path: "/", label: "ホーム" },
      ...(s._prefCode ? [{ path: `/gyms/list/pref-${s._prefCode}`, label: prefName || "" }] : []),
      ...(s._prefCode && s._cityCode ? [{ path: `/gyms/list/pref-${s._prefCode}/city-${s._cityCode}`, label: (s._cityName as string) || "" }] : []),
      { path: p, label: nm },
    ];
    const crumbLd = { "@context": "https://schema.org", "@type": "BreadcrumbList", itemListElement: crumbs.map((c, i) => ({ "@type": "ListItem", position: i + 1, name: c.label, item: `https://fit-best.com${c.path === "/" ? "" : c.path}` })) };
    return (
      <>
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(ld) }} />
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(crumbLd) }} />
        <StoreDetailV2
          brandName={brand?.name || ""}
          storeName={s.name}
          catchcopy={s.catchcopy}
          lead={s.lead}
          v2={v2}
          affiliateLink={s.affiliateLink}
          affiliateLinkCvTag={s.affiliateLinkCvTag}
          crumbs={crumbs}
          nearby={nearby.filter((n) => !isStoreHidden(n.path)).map((n) => ({ path: n.path, label: n.label, sub: [n.access, n.km != null ? `約${n.km}km` : ""].filter(Boolean).join("　") }))}
          sameBrand={sameBrand.filter((n) => !isStoreHidden(n.path)).map((n) => ({ path: n.path, label: `${n.name}${n.city ? `（${n.city}）` : ""}` }))}
          brandArticleHref={brandArticleHref}
        />
      </>
    );
  }
  const minPlan = plans.filter((pl) => typeof pl.price === "number" && pl.price > 0).sort((a, c) => a.price - c.price)[0];
  const prefName = s._prefName as string | undefined;
  const pilot = isSeoPilot(p);
  const displayName = pilot ? storeDisplayName(brand?.name || "", prm.brand, s.name) : `${brand?.name || ""} ${s.name}`.trim();
  const fresh = pilot ? freshRating(p) : null;
  const cmpRows = pilot ? compareRows(p, nearby.map((n) => n.path)) : [];
  const areaMed = pilot ? areaPerSessionMedian(p) : null;
  const faqs = pilot ? storeFaq(`${brand?.name || ""} ${s.name}`.trim(), s) : [];
  const faqLd = faqs.length
    ? { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: faqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) }
    : null;
  const cityName = s._cityName as string | undefined;

  // S4: geo(Places API実測座標)とurl補完
  const placeRev = storeReviews()[p];
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": ["ExerciseGym", "LocalBusiness"],
    name: `${brand?.name || ""} ${s.name}`.trim(),
    ...(placeRev && typeof placeRev.lat === "number" && typeof placeRev.lng === "number"
      ? { geo: { "@type": "GeoCoordinates", latitude: placeRev.lat, longitude: placeRev.lng } }
      : {}),
    ...(s.catchcopy ? { description: s.catchcopy } : {}),
    ...(s.address
      ? {
          address: {
            "@type": "PostalAddress",
            addressCountry: "JP",
            ...(prefName ? { addressRegion: prefName } : {}),
            ...(cityName ? { addressLocality: cityName } : {}),
            streetAddress: streetOnly(s.address, prefName, cityName),
          },
        }
      : {}),
    ...(s.telephoneNumber ? { telephone: s.telephoneNumber } : {}),
    ...(s.openingHours ? { openingHours: s.openingHours } : {}),
    ...(minPlan ? { priceRange: `¥${minPlan.price.toLocaleString()}〜` } : {}),
    ...(cityName ? { areaServed: cityName } : {}),
    url: `https://fit-best.com${p}`,
  };

  const brandCrumbLd = brandArticleHref
    ? {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "ホーム", item: "https://fit-best.com" },
          { "@type": "ListItem", position: 2, name: `${brand?.name || ""}の料金・口コミ解説`, item: `https://fit-best.com${brandArticleHref}` },
          { "@type": "ListItem", position: 3, name: `${brand?.name || ""} ${s.name}`.trim(), item: `https://fit-best.com${p}` },
        ],
      }
    : null;
  const breadcrumbLd = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      { "@type": "ListItem", position: 1, name: "ホーム", item: "https://fit-best.com" },
      ...(s._prefCode ? [{ "@type": "ListItem", position: 2, name: prefName, item: `https://fit-best.com/gyms/list/pref-${s._prefCode}` }] : []),
      { "@type": "ListItem", position: s._prefCode ? 3 : 2, name: `${brand?.name || ""} ${s.name}`.trim(), item: `https://fit-best.com${p}` },
    ],
  };

  return (
    <article>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbLd) }} />
      {faqLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(faqLd) }} />}
      {brandCrumbLd && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(brandCrumbLd) }} />}
      <PageHero
        eyebrow="PERSONAL GYM"
        title={displayName}
        subtitle={s.catchcopy || [prefName, cityName].filter(Boolean).join(" ")}
      />
      <div className="max-w-4xl mx-auto px-4 py-6 md:py-10">
      <nav className="text-xs mb-5" style={{ color: "var(--bf-muted)" }}>
        <Link href="/" className="hover:underline">ホーム</Link>
        <span className="mx-1">›</span>
        {s._prefCode && <><Link href={`/gyms/list/pref-${s._prefCode}`} className="hover:underline">{prefName}</Link><span className="mx-1">›</span></>}
        {s._prefCode && s._cityCode && <><Link href={`/gyms/list/pref-${s._prefCode}/city-${s._cityCode}`} className="hover:underline">{cityName}</Link><span className="mx-1">›</span></>}
        {/* 区の一覧ページがあれば区まで辿れるようにする(区ページが市ページからしか張られていなかった・2026-10-15) */}
        {s._prefCode && s._cityCode && s._wardCode && listPaths().includes(`/gyms/list/pref-${s._prefCode}/city-${s._cityCode}/ward-${s._wardCode}`) && <><Link href={`/gyms/list/pref-${s._prefCode}/city-${s._cityCode}/ward-${s._wardCode}`} className="hover:underline">{s._wardName}</Link><span className="mx-1">›</span></>}
        <span>{brand?.name} {s.name}</span>
      </nav>
      {brandArticleHref && (
        <nav className="text-xs -mt-3 mb-5" style={{ color: "var(--bf-muted)" }}>
          <Link href="/" className="hover:underline">ホーム</Link>
          <span className="mx-1">›</span>
          <Link href={brandArticleHref} className="hover:underline">{brand?.name}の料金・口コミ解説</Link>
          <span className="mx-1">›</span>
          <span>{brand?.name} {s.name}</span>
        </nav>
      )}

      {/* ヒーローカード: 結論ファースト */}
      <div className="bf-card p-6 md:p-8 mb-8" style={{ borderTop: "4px solid var(--bf-primary)" }}>
        <div className="grid sm:grid-cols-3 gap-3 mb-5 text-sm">
          <div className="rounded-lg p-3" style={{ background: "var(--bf-bg)" }}>
            <p className="text-xs mb-0.5 flex items-center gap-1" style={{ color: "var(--bf-muted)" }}><IcoYen className="text-xs" />{s.minPlanLabel ? s.minPlanLabel : <>最安プラン{minPlan ? `（${planPriceLabel(minPlan)}）` : ""}</>}</p>
            <p className="font-bold">{minPlan ? <span className="bf-price">{yen(minPlan.price)}</span> : "要問い合わせ"}{minPlan?.sessionCount ? <span className="text-xs font-normal">（{minPlan.sessionCount}回）</span> : null}</p>
          </div>
          <div className="rounded-lg p-3" style={{ background: "var(--bf-bg)" }}>
            <p className="text-xs mb-0.5 flex items-center gap-1" style={{ color: "var(--bf-muted)" }}><IcoPin className="text-xs" />エリア</p>
            <p className="font-bold">{[prefName, cityName].filter(Boolean).join(" ") || "—"}</p>
          </div>
          <div className="rounded-lg p-3" style={{ background: "var(--bf-bg)" }}>
            <p className="text-xs mb-0.5 flex items-center gap-1" style={{ color: "var(--bf-muted)" }}><IcoClock className="text-xs" />営業時間</p>
            <p className="font-bold text-xs leading-relaxed">{s.openingHours || "公式サイトでご確認ください"}</p>
          </div>
        </div>
        {features.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mb-5">
            {features.slice(0, 8).map((f) => f?.name && <span key={f.id} className="bf-chip">{f.name}</span>)}
          </div>
        )}
        {s.affiliateLink && (
          <div className="text-center sm:text-left">
            {s.affiliateLinkCvTag ? <span aria-hidden="true" dangerouslySetInnerHTML={{ __html: String(s.affiliateLinkCvTag).replace(/<img(?![^>]*\salt=)/g, '<img alt=""') }} /> : null}
            <a href={s.affiliateLink} rel="sponsored nofollow" target="_blank" className="bf-cta w-full sm:w-auto">
              無料カウンセリングを申し込む
            </a>
            <p className="text-[10px] mt-2" style={{ color: "var(--bf-muted)" }}>※広告リンクを含みます</p>
          </div>
        )}
      </div>

      {storeNotice && (
        <div className="text-sm leading-relaxed mb-6 p-4 rounded-lg" style={{ background: "#FEF3C7", color: "#78350F", border: "1px solid #FCD34D" }}>
          <strong>受付状況のお知らせ：</strong>{storeNotice.text}
          （出典：<a href={storeNotice.source} target="_blank" rel="noopener nofollow" className="underline">公式サイト</a>）
        </div>
      )}
      {s.lead && <p className="text-sm leading-relaxed mb-10" style={{ color: "#334155" }}>{s.lead}</p>}

      {plans.length > 0 && (
        <section className="mb-10">
          <h2 className="bf-h2">料金プラン</h2>
          <div className="bf-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="bf-table min-w-[560px]">
                <thead>
                  <tr>
                    <th>プラン</th>
                    <th className="whitespace-nowrap">料金</th>
                    <th className="whitespace-nowrap">回数</th>
                    <th className="whitespace-nowrap">時間</th>
                    <th className="whitespace-nowrap">入会金</th>
                  </tr>
                </thead>
                <tbody>
                  {plans.map((pl) => (
                    <tr key={pl.id} style={pl.isRecommended ? { background: "var(--bf-primary-soft)" } : undefined}>
                      <td className="font-bold min-w-[10em]">{pl.name}{pl.isRecommended && <span className="ml-1 text-xs" style={{ color: "var(--bf-gold)" }}>★おすすめ</span>}</td>
                      <td className="bf-price whitespace-nowrap">{typeof pl.price === "number" ? yen(pl.price) : "店舗へ直接お問い合わせください"}</td>
                      <td className="whitespace-nowrap">{pl.sessionCount ? `${pl.sessionCount}回` : "—"}</td>
                      <td className="whitespace-nowrap">{pl.minutes ? `${pl.minutes}分` : "—"}</td>
                      <td className="whitespace-nowrap">{yen(pl.membershipFee)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          {plans.some((pl) => pl.note) && (
            <div className="mt-3 space-y-3">
              {plans.filter((pl) => pl.note).map((pl) => (
                <div key={`note-${pl.id}`} className="rounded-lg border p-4 text-sm leading-relaxed" style={{ borderColor: "var(--bf-line)", background: "var(--bf-primary-soft)" }}>
                  <p className="font-bold mb-1" style={{ color: "var(--bf-primary)" }}>プラン補足{plans.filter((x) => x.note).length > 1 ? `（${pl.name}）` : ""}</p>
                  <p className="whitespace-pre-line" style={{ color: "#334155" }}>{pl.note}</p>
                </div>
              ))}
            </div>
          )}
          <p className="text-xs mt-2" style={{ color: "var(--bf-muted)" }}>※料金は税込表示です。変更される場合がありますので、ご利用前に、公式サイトにて最新情報をご確認ください。</p>
          {s.affiliateLink && (
            <div className="text-center mt-4">
              <a href={s.affiliateLink} rel="sponsored nofollow" target="_blank" className="bf-cta-sub">料金の詳細を公式サイトで見る</a>
            </div>
          )}
        </section>
      )}

      {pilot && (
        <section className="mb-10">
          <h2 className="bf-h2">{brand?.name} {s.name}の口コミ・評判</h2>
          <div className="bf-card p-5 text-sm leading-relaxed">
            {fresh ? (
              <>
                <p className="mb-2">
                  Googleマップでの評価は<strong className="text-lg mx-1" style={{ color: "var(--bf-gold)" }}>★{fresh.rating.toFixed(1)}</strong>（口コミ{fresh.count.toLocaleString()}件）です。
                </p>
                <p className="text-xs mb-3" style={{ color: "var(--bf-muted)" }}>出典：Googleマップ（{fresh.fetchedAt.slice(0, 10).replace(/-/g, "/")} 時点・当サイトで毎月更新しています）</p>
                <a href={fresh.mapsUri} target="_blank" rel="nofollow noopener noreferrer" className="bf-cta-sub">Googleマップで口コミを読む</a>
              </>
            ) : (
              <>
                <p className="mb-3">この店舗の口コミ評価は、Googleマップの店舗ページでご確認いただけます（当サイトでは、取得から30日以内の評価だけを掲載しています）。</p>
                {placeRev?.mapsUri && <a href={placeRev.mapsUri} target="_blank" rel="nofollow noopener noreferrer" className="bf-cta-sub">Googleマップで口コミを読む</a>}
              </>
            )}
            {brandArticleHref && (
              <p className="mt-4">
                <Link href={brandArticleHref} className="hover:underline font-semibold" style={{ color: "var(--bf-primary)" }}>{brand?.name}全体の口コミ・評判（出典つき）を読む →</Link>
              </p>
            )}
          </div>
        </section>
      )}

      {pilot && cmpRows.length > 1 && (
        <section className="mb-10">
          <h2 className="bf-h2">近くのパーソナルジムとの料金比較</h2>
          <p className="text-sm leading-relaxed mb-3" style={{ color: "#334155" }}>
            {brand?.name} {s.name}と、近くにある当サイト掲載店の料金を比べた表です（当サイト掲載の料金プランから計算）。
          </p>
          <div className="bf-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="bf-table min-w-[560px]">
                <thead>
                  <tr>
                    <th>店舗</th>
                    <th className="whitespace-nowrap">最安プラン</th>
                    <th className="whitespace-nowrap">1回あたり最安</th>
                    <th className="whitespace-nowrap">入会金</th>
                  </tr>
                </thead>
                <tbody>
                  {cmpRows.map((r) => (
                    <tr key={r.path} style={r.self ? { background: "var(--bf-primary-soft)" } : undefined}>
                      <td className="font-bold min-w-[10em]">{r.self ? <>{r.label}<span className="ml-1 text-xs" style={{ color: "var(--bf-primary)" }}>（このページ）</span></> : <StoreLink href={r.path} className="hover:underline" style={{ color: "var(--bf-primary)" }}>{r.label}</StoreLink>}</td>
                      <td className="whitespace-nowrap">{r.minPrice != null ? <><span className="bf-price">{yen(r.minPrice)}</span><span className="block text-[11px]" style={{ color: "var(--bf-muted)" }}>{r.minLabel}</span></> : "要問い合わせ"}</td>
                      <td className="whitespace-nowrap">{r.perSession != null ? `約${yen(r.perSession)}` : "—"}</td>
                      <td className="whitespace-nowrap">{r.fee}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          {areaMed && (
            <p className="text-sm leading-relaxed mt-3" style={{ color: "#334155" }}>
              当サイトに掲載している{areaMed.area}の{areaMed.n}店では、1回あたり最安料金の中央値は約{areaMed.median.toLocaleString()}円です。
              {areaMed.selfRank != null ? `${brand?.name} ${s.name}は${areaMed.n}店中、安いほうから${areaMed.selfRank}番目です。` : ""}
            </p>
          )}
          <p className="text-xs mt-2" style={{ color: "var(--bf-muted)" }}>※1回あたりの料金は、各店の料金プランのうち回数の記載があるものについて、料金を回数で割った目安です（最も安いものを表示）。回数の記載がないプランは含みません。料金は変わる場合があるため、各店の公式サイトでご確認ください。</p>
        </section>
      )}

      <section className="mb-10">
        <h2 className="bf-h2">サービス・設備・特徴（該当項目）</h2>
        {(() => {
          const has = new Set(features.map((f) => f?.name).filter(Boolean));
          const rentals: Record<string, string> = {};
          for (const r of (Array.isArray(s.rentalItems) ? s.rentalItems : [])) {
            const nm = RENTAL_ITEM_MAP[r.itemId];
            if (nm) rentals[nm] = r.type;
          }
          return (
            <div className="bf-card p-5 space-y-6">
              {FEATURE_CATEGORIES.map((cat) => ({ ...cat, items: pilot ? cat.items.filter((it) => has.has(it)) : cat.items })).filter((cat) => cat.items.length > 0).map((cat) => (
                <div key={cat.en}>
                  <p className="text-center text-[10px] font-bold tracking-widest" style={{ color: "var(--bf-primary)" }}>{cat.en}</p>
                  <p className="text-center font-bold mb-3" style={{ color: "var(--bf-ink)" }}>{cat.ja}</p>
                  <div className="space-y-2">
                    {balancedRows(cat.items).map((row, ri) => (
                      <div key={ri} className="flex justify-center gap-2">
                        {row.map((it) => (
                          <span key={it} className="rounded px-3 py-1.5 text-xs font-semibold text-center" style={has.has(it) ? { background: "var(--bf-primary)", color: "#fff" } : { background: "#F1F5F9", color: "#B6C2D0" }}>{it.replace("無し", "なし")}</span>
                        ))}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
              {Object.keys(rentals).length > 0 && (
                <div>
                  <p className="text-center text-[10px] font-bold tracking-widest" style={{ color: "var(--bf-primary)" }}>Rental & Sales</p>
                  <p className="text-center font-bold mb-3" style={{ color: "var(--bf-ink)" }}>レンタル・販売</p>
                  <div className="space-y-2 max-w-md mx-auto">
                    {["ウェア", "シューズ", "タオル"].map((nm) => (
                      <div key={nm} className="flex items-center gap-2">
                        <span className="w-16 shrink-0 text-xs font-bold" style={{ color: "var(--bf-ink)" }}>{nm}</span>
                        <div className="flex gap-2 flex-1">
                          {RENTAL_TYPES.map((rt) => (
                            <span key={rt.key} className="flex-1 rounded px-2 py-1.5 text-center text-xs font-semibold" style={rentals[nm] === rt.key ? { background: "var(--bf-primary)", color: "#fff" } : { background: "#F1F5F9", color: "#B6C2D0" }}>{rt.label}</span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {pilot && has.size === 0 && <p className="text-center text-sm">この店舗のサービス・設備の掲載データはまだありません。公式サイトでご確認ください。</p>}
              <p className="text-center text-[11px]" style={{ color: "var(--bf-muted)" }}>{pilot ? "この店舗で該当するサービス・特徴だけを表示しています（当サイト掲載データ時点）。ご利用前に、公式サイトにて最新情報をご確認ください。" : "青色の項目は、この店舗で該当するサービス・特徴です（当サイト掲載データ時点）。ご利用前に、公式サイトにて最新情報をご確認ください。"}</p>
            </div>
          );
        })()}
      </section>

      <section className="mb-10">
        <h2 className="bf-h2">基本情報</h2>
        <div className="bf-card overflow-hidden">
          <table className="bf-table">
            <tbody>
              {([
                ["店舗名", `${brand?.name || ""} ${s.name}`, <IcoStore key="i" className="text-sm" />],
                ["住所", s.address, <IcoPin key="i" className="text-sm" />],
                ["アクセス", s.access, <IcoTrain key="i" className="text-sm" />],
                ["営業時間", s.openingHours, <IcoClock key="i" className="text-sm" />],
                ["電話番号", s.telephoneNumber, <IcoPhone key="i" className="text-sm" />],
                // アフィリエイトリンクの無い掲載店(相互リンクで無料掲載)は公式サイトへのリンクを出す(2026-10-27)
                // showOfficialUrl=true の店は A8 ボタンと別に店舗ページのリンクも出す(2026-11-29 TPG豊洲 店舗依頼・MediaXAI「Aですすめよう」)
                ["公式サイト", s.url && (!s.affiliateLink || (s as any).showOfficialUrl) ? <a href={s.url} target="_blank" rel="nofollow noopener noreferrer" className="hover:underline break-all" style={{ color: "var(--bf-primary)" }}>{s.url}</a> : null, <IcoStore key="i" className="text-sm" />],
              ] as [string, React.ReactNode, React.ReactNode][])
                .filter(([, v]) => v)
                .map(([k, v, ico]) => (
                  <tr key={k}>
                    <th className="w-32"><span className="flex items-center gap-1.5" style={{ color: "var(--bf-primary)" }}>{ico}<span style={{ color: "var(--bf-ink)" }}>{k}</span></span></th>
                    <td>{v}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </section>

      {s.affiliateLink && (
        <div className="rounded-2xl p-8 text-center mb-10 text-white" style={{ background: "linear-gradient(135deg, var(--bf-primary), var(--bf-primary-deep))" }}>
          <p className="font-extrabold text-lg mb-1">{brand?.name} {s.name}の無料カウンセリング・体験</p>
          <p className="text-sm opacity-80 mb-5">多くのパーソナルジムでは、無料カウンセリング・体験からお始めいただけます</p>
          <a href={s.affiliateLink} rel="sponsored nofollow" target="_blank" className="bf-cta">
            無料カウンセリング・体験の申込はこちら
          </a>
          <p className="text-[10px] mt-3 opacity-60">※広告リンクを含みます</p>
        </div>
      )}

      {faqs.length > 0 && (
        <section className="mb-10">
          <h2 className="bf-h2">{brand?.name} {s.name}のよくある質問</h2>
          <div className="space-y-3">
            {faqs.map((f) => (
              <div key={f.q} className="bf-card p-4 text-sm leading-relaxed">
                <p className="font-bold mb-1" style={{ color: "var(--bf-ink)" }}>Q. {f.q}</p>
                <p style={{ color: "#334155" }}>A. {f.a}</p>
              </div>
            ))}
          </div>
          <p className="text-xs mt-2" style={{ color: "var(--bf-muted)" }}>※回答は当サイトの掲載データにもとづきます。最新の情報は公式サイトでご確認ください。</p>
        </section>
      )}

      {nearby.filter((n) => !isStoreHidden(n.path)).length > 0 && (
        <section>
          <h2 className="bf-h2">近隣の店舗</h2>
          <ul className="grid sm:grid-cols-2 gap-2 text-sm">
            {nearby.filter((n) => !isStoreHidden(n.path)).map((n) => (
              <li key={n.path} className="bf-card bf-card-hover">
                <Link href={n.path} className="block px-4 py-3">
                  <span className="flex items-center justify-between font-semibold" style={{ color: "var(--bf-primary)" }}>
                    <span>{n.label}</span><IcoChevron className="text-xs shrink-0" />
                  </span>
                  <span className="block text-xs mt-0.5" style={{ color: "var(--bf-muted)" }}>{n.access}{n.km != null ? `　約${n.km}km` : ""}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {sameBrand.filter((n) => !isStoreHidden(n.path)).length > 0 && (
        <section className="mt-8">
          <h2 className="bf-h2">{brand?.name}の他の店舗</h2>
          <ul className="grid sm:grid-cols-2 gap-2 text-sm">
            {sameBrand.filter((n) => !isStoreHidden(n.path)).map((n) => (
              <li key={n.path} className="bf-card bf-card-hover">
                <Link href={n.path} className="flex items-center justify-between px-4 py-3 font-semibold" style={{ color: "var(--bf-primary)" }}>
                  <span>{brand?.name} {n.name}{n.city ? `（${n.city}）` : ""}</span><IcoChevron className="text-xs shrink-0" />
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {brandArticleHref && (
        <section className="mt-8">
          <Link href={brandArticleHref} className="bf-card bf-card-hover block p-5" style={{ borderTop: "4px solid var(--bf-primary)" }}>
            <p className="text-xs font-bold mb-1" style={{ color: "var(--bf-muted)" }}>ブランドガイド</p>
            <p className="font-extrabold" style={{ color: "var(--bf-primary)" }}>{brand?.name}の料金・口コミ・評判まとめを読む →</p>
          </Link>
        </section>
      )}
      </div>
    </article>
  );
}
