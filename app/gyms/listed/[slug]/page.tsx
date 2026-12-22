import type { Metadata } from "next";
import Link from "next/link";
import PageHero from "@/components/PageHero";
import { articleGyms, urlMeta, brandArticleForGymName } from "@/lib/data";
import listedOfficial from "@/data/listed-official.json";

// エリア記事に掲載されているが店舗DBに詳細ページが無いジムの詳細ページ。
// 本文は現行サイトのエリア記事に掲載されている紹介ブロックをそのまま使用(記事原文由来・創作なし)。
export const dynamicParams = false;

export function generateStaticParams() {
  return Object.keys(articleGyms().listed).map((slug) => ({ slug }));
}

const stripEmptyBoxes = (html: string) => {
  const pat = /<div class="[^"]*" data-orizm-block-id="[^"]+" data-orizm-block-type="Box"><div class="[^"]*">\s*(?:<div data-orizm-slot-id="children">\s*<\/div>)?\s*<\/div><\/div>/g;
  let prev = "";
  let cur = html;
  while (cur !== prev) { prev = cur; cur = cur.replace(pat, ""); }
  return cur;
};

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const prm = await params;
  const g = articleGyms().listed[prm.slug];
  if (!g) return {};
  return {
    title: `${g.name}の料金・特徴・アクセス｜パーソナルジム紹介 | BEST-FIT`,
    description: `${g.name}（${g.access || "パーソナルジム"}）の特徴・料金・コース内容をご紹介します。BEST-FIT編集部のエリア特集記事に掲載しているパーソナルジムです。`,
    alternates: { canonical: `/gyms/listed/${prm.slug}` },
  };
}

export default async function ListedGymPage({ params }: { params: Promise<{ slug: string }> }) {
  const prm = await params;
  const g = articleGyms().listed[prm.slug];
  if (!g) return null;
  const um = urlMeta() as Record<string, { title?: string }>;
  const brandArticle = brandArticleForGymName(g.name);
  const articleLinks = g.articles.map((p) => ({
    href: p,
    label: (um[p]?.title || p).split("｜")[0],
  }));
  // 同じ特集記事に載っている他のジム(記事の掲載順)。記事からの1本だけだと実質孤立になるため相互に結ぶ(2026-10-15)
  // 記事内の自分の位置から後ろ向きに循環して最大12件(どのジムも誰かから張られるように)
  const self = `/gyms/listed/${prm.slug}`;
  const seen = new Set<string>([self]);
  const siblings: { href: string; name: string }[] = [];
  for (const a of g.articles) {
    const all = (articleGyms().perArticle[a] || []).filter((x) => x.href.startsWith("/gyms/listed/") && articleGyms().listed[x.href.split("/").pop()!]);
    const at = all.findIndex((x) => x.href === self);
    for (let i = 1; i < all.length; i++) {
      const x = all[(Math.max(at, 0) + i) % all.length];
      if (seen.has(x.href)) continue;
      seen.add(x.href);
      siblings.push({ href: x.href, name: x.name });
    }
  }
  const articleLd = {
    "@context": "https://schema.org",
    "@type": "Article",
    headline: `${g.name}の料金・特徴・アクセス`,
    mainEntityOfPage: { "@type": "WebPage", "@id": `https://fit-best.com/gyms/listed/${prm.slug}` },
    author: { "@type": "Organization", name: "BEST-FIT編集部", url: "https://fit-best.com" },
    publisher: { "@id": "https://fit-best.com/#organization" },
    inLanguage: "ja",
  };
  return (
    <article>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(articleLd) }} />
      <PageHero eyebrow="GYM PICKUP" title={g.name} />
      <div className="max-w-4xl mx-auto px-4">
        {g.access && (
          <p className="text-sm mt-6 mb-2" style={{ color: "var(--bf-muted)" }}>アクセス: {g.access}</p>
        )}
        <div className="article-body" dangerouslySetInnerHTML={{ __html: stripEmptyBoxes(g.block).replace(/<img(?![^>]*\salt=)/g, '<img alt=""') }} />
        {brandArticle && (
          <section className="mt-10 mb-6">
            <h2 className="bf-h2 mb-3">{brandArticle.name}の口コミ・評判と料金</h2>
            <p className="text-sm">
              <Link href={brandArticle.href} className="hover:underline" style={{ color: "var(--bf-primary)" }}>{brandArticle.name}の口コミ・評判・料金・解約方法をまとめた記事を見る →</Link>
            </p>
          </section>
        )}
        <section className="mt-10 mb-6">
          <h2 className="bf-h2 mb-3">このジムが掲載されている特集記事</h2>
          <ul className="space-y-2 text-sm">
            {articleLinks.map((l) => (
              <li key={l.href}>
                <Link href={l.href} className="hover:underline" style={{ color: "var(--bf-primary)" }}>{l.label}</Link>
              </li>
            ))}
          </ul>
        </section>
        {siblings.length > 0 && (
          <section className="mt-8 mb-6">
            <h2 className="bf-h2 mb-3">同じ特集記事に掲載しているジム</h2>
            <ul className="flex flex-wrap gap-2">
              {siblings.slice(0, 12).map((x) => (
                <li key={x.href}>
                  <Link href={x.href} className="bf-chip-link">{x.name}</Link>
                </li>
              ))}
            </ul>
          </section>
        )}
        {(() => {
          const o = (listedOfficial as Record<string, { label: string; url: string } | string>)[prm.slug];
          return o && typeof o === "object" ? (
            <p className="text-sm mt-8 mb-4">
              <a href={o.url} target="_blank" rel="noopener noreferrer" className="hover:underline" style={{ color: "var(--bf-primary)" }}>{o.label} →</a>
            </p>
          ) : null;
        })()}
        <p className="text-[11px] mb-12" style={{ color: "var(--bf-muted)" }}>
          ※本ページの紹介内容は、BEST-FIT編集部のエリア特集記事に掲載している情報にもとづきます。料金・営業時間等は変更される場合があるため、ご利用前に、公式サイトにて最新情報をご確認ください。
        </p>
      </div>
    </article>
  );
}
