import type { Metadata } from "next";
import Link from "next/link";
import StoreLink from "@/components/StoreLink";
import { isStoreHidden } from "@/lib/store-visibility";
import { listPaths, metaFor, resolveListPage, brands, refineLinks, listCanonicalMap, storeReviews, listSameAsParent, LIST_PAGE_UPDATED, taxonomies as taxonomiesForList } from "@/lib/data";
import { IcoSprite } from "@/components/Ico";
import PageHero from "@/components/PageHero";
import DistanceSort from "@/components/DistanceSort";
import { planPriceLabel } from "@/lib/data";

// data/place-reviews.json の評点・件数は Places API で 2026-07-08 に取得(02d673b)。再取得したらここも更新
const PLACE_REVIEWS_FETCHED = "2026年7月8日";
const LIST_PAGE_UPDATED_JA = LIST_PAGE_UPDATED.replace(/^(\d+)-0?(\d+)-0?(\d+)$/, "$1年$2月$3日");
// sitemap に載せる一覧(掲載5件以上)のうち、条件を1つ外した一覧と並ぶ店舗がまったく同じものは noindex,follow(MediaXAI 12/7 承認 A)
const LIST_INDEX_MIN = 5;
// 「同じ市のほかの区」のリンク先にする区の一覧の最小件数（sitemap に載る条件 app/sitemap.ts SITEMAP_MIN_LIST_STORES と同じ）
const WARD_LINK_MIN = 5;

export const dynamicParams = false;

export function generateStaticParams() {
  return listPaths()
    .filter((p) => p !== "/gyms/list")
    .map((p) => ({ segs: p.replace("/gyms/list/", "").split("/") }));
}

function pagePath(segs: string[]) {
  return `/gyms/list/${segs.join("/")}`;
}

export async function generateMetadata({ params }: { params: Promise<{ segs: string[] }> }): Promise<Metadata> {
  const { segs } = await params;
  const p = pagePath(segs);
  const m = metaFor(p);
  const { labels, stores: hits } = resolveListPage(segs);
  // 地域ラベルは最深のもの（ward/city）が上位（県名）を内包するため最深のみ採用
  const area = labels.ward || labels.city || labels.pref || "";
  const cond = [labels.feature, labels.tag].filter(Boolean).join("・");
  const label = [area, cond].filter(Boolean).join("・");
  if (label && hits.length > 0) {
    const head = cond && area ? `${area}の${cond}パーソナルジム` : cond ? `${cond}のパーソナルジム` : `${area}のパーソナルジム`;
    const canonUrl = listCanonicalMap()[p] ? `https://fit-best.com${listCanonicalMap()[p]}` : p;
    const title = `${head}${hits.length >= 2 ? `おすすめ${hits.length}選` : ""}｜料金比較・口コミ｜BEST-FIT`;
    const desc = `${label}で探せるパーソナルジム${hits.length}件を、料金プラン・アクセス・こだわり条件で比較できます。最安プランや無料カウンセリングの有無もあわせてご確認いただけます。`;
    const same = hits.length >= LIST_INDEX_MIN && listSameAsParent(segs);
    return { title: { absolute: title }, description: desc, alternates: { canonical: canonUrl }, ...(same ? { robots: { index: false, follow: true } } : {}) };
  }
  // 閉店の除外で掲載0件になった一覧は、中身が無いので検索に出さない(2026-10-15)
  if (hits.length === 0) return { title: { absolute: m?.title || `${label}の検索結果｜BEST-FIT` }, description: m?.desc || undefined, alternates: { canonical: p }, robots: { index: false, follow: true } };
  if (!m) return {};
  const canonUrl2 = listCanonicalMap()[p] ? `https://fit-best.com${listCanonicalMap()[p]}` : p;
  return { title: { absolute: m.title }, description: m.desc, alternates: { canonical: canonUrl2 } };
}

export default async function ListPage({ params }: { params: Promise<{ segs: string[] }> }) {
  const { segs } = await params;
  const p = pagePath(segs);
  const m = metaFor(p);
  const { labels, stores: hits } = resolveListPage(segs);
  const parts = [labels.pref, labels.city, labels.ward, labels.feature, labels.tag].filter(Boolean) as string[];
  // 「千葉県」+「千葉県千葉市」のような包含重複を除去
  const deduped = parts.filter((x, i) => !parts.some((y, j) => j > i && y.includes(x)));
  const labelText = deduped.join("・");
  const brandMap = Object.values(brands());
  const reviews = storeReviews();

  const breadcrumbLd = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      { "@type": "ListItem", position: 1, name: "ホーム", item: "https://fit-best.com" },
      { "@type": "ListItem", position: 2, name: "ジムを探す", item: "https://fit-best.com/gyms/list" },
      { "@type": "ListItem", position: 3, name: labelText, item: `https://fit-best.com${p}` },
    ],
  };

  // S3: ItemList schema(一覧のリッチリザルト機会)
  const itemListLd = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: `${labelText}のパーソナルジム一覧`,
    numberOfItems: hits.length,
    itemListElement: hits.map(([path, s]: [string, any], i: number) => {
      const b = brandMap.find((x) => x.brandId === s.brandId);
      return {
        "@type": "ListItem",
        position: i + 1,
        name: `${b?.name || ""} ${s.name}`.trim(),
        ...(isStoreHidden(path) ? {} : { url: `https://fit-best.com${path}` }),
      };
    }),
  };

  return (
    <div>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbLd) }} />
      {hits.length > 0 && <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(itemListLd) }} />}
      <PageHero
        eyebrow="PERSONAL GYM SEARCH"
        title={`「${labelText}」のパーソナルジム検索結果`}
        subtitle={`${hits.length}件のパーソナルジムが見つかりました`}
      />
      <div className="max-w-4xl mx-auto px-4 py-8">
      <nav className="text-xs text-gray-500 mb-5">
        <Link href="/" className="hover:underline">ホーム</Link> ›{" "}
        <Link href="/gyms/list" className="hover:underline">ジムを探す</Link> › {labelText}
      </nav>

      {hits.length >= 2 && (() => {
        // 掲載データの要約(2026-12-07・MediaXAI 承認 A)。下のカードと同じ判定式で数えるだけで、作文はしない
        const per: number[] = [];
        let freeJoin = 0, trial = 0, early = 0, late = 0;
        const brandIds = new Set<string>();
        const rated: { name: string; rating: number; count: number }[] = [];
        for (const [path, s] of hits) {
          brandIds.add(String(s.brandId));
          const plans = (Array.isArray(s.pricePlans) ? s.pricePlans : []).filter((pl: any) => typeof pl.price === "number" && pl.price > 0);
          const pers = plans
            .map((pl: any) => { const sc = pl.sessionCount ? Number(String(pl.sessionCount).replace(/[^0-9]/g, "")) : 0; return sc > 0 ? Math.round(pl.price / sc) : 0; })
            .filter((n: number) => n > 0);
          if (pers.length) per.push(Math.min(...pers));
          const fees = plans.map((pl: any) => pl.membershipFee).filter((n: any) => typeof n === "number");
          if (fees.length > 0 && Math.min(...fees) === 0) freeJoin++;
          const fn = (Array.isArray(s.features) ? s.features : []).map((f: any) => f?.name);
          if (fn.includes("トライアルプラン")) trial++;
          const times = [...String(s.openingHours || "").matchAll(/(\d{1,2}):\d{2}/g)].map((m) => Number(m[1]));
          if (times.length && Math.min(...times) <= 7) early++;
          if (times.length && Math.max(...times) >= 22) late++;
          const rev = reviews[path];
          if (rev?.rating != null) {
            const b = brandMap.find((x) => x.brandId === s.brandId);
            rated.push({ name: `${b?.name || ""} ${s.name}`.trim(), rating: rev.rating, count: rev.count ?? 0 });
          }
        }
        per.sort((a, b) => a - b);
        const med = (a: number[]) => (a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2);
        const ratings = rated.map((r) => r.rating).sort((a, b) => a - b);
        const top = rated.filter((r) => r.count >= 10).sort((a, b) => b.rating - a.rating || b.count - a.count)[0];
        return (
          <section className="bf-card p-4 mb-6" aria-label="掲載データの要約">
            <h2 className="text-sm font-extrabold mb-2" style={{ color: "var(--bf-ink)" }}>{`${labelText}のパーソナルジム ${hits.length}件の掲載データ`}</h2>
            <ul className="text-sm space-y-1" style={{ color: "var(--bf-ink)" }}>
              <li>{`・掲載：${hits.length}件（${brandIds.size}ブランド）`}</li>
              {per.length > 0 && <li>{`・1回あたりの料金（回数のあるプランを載せている${per.length}件）：最安 ${per[0].toLocaleString()}円〜、中央値 ${Math.round(med(per)).toLocaleString()}円`}</li>}
              <li>{`・入会金無料のプランあり：${freeJoin}件／トライアルプランあり：${trial}件`}</li>
              <li>{`・朝7時台までに開店：${early}件／22時以降まで営業：${late}件`}</li>
              {ratings.length > 0 && (
                <li>{`・Googleマップ評点（${ratings.length}件・${PLACE_REVIEWS_FETCHED}取得）：中央値 ${med(ratings).toFixed(1)}${top ? `、最高 ${top.name} ${top.rating.toFixed(1)}（口コミ${top.count}件）` : ""}`}</li>
              )}
            </ul>
            <p className="text-[11px] mt-2" style={{ color: "var(--bf-muted)" }}>{`各店舗の掲載データ（料金プラン・営業時間・こだわり条件）から数えた値です。評点の「最高」は口コミ10件以上の店舗から選んでいます。最新の料金・営業時間は各ジムの公式サイトでご確認ください。ページ更新日：${LIST_PAGE_UPDATED_JA}`}</p>
          </section>
        );
      })()}

      {(() => {
        const refs = refineLinks(segs);
        if (!refs.length) return null;
        const areas = refs.filter((r) => r.kind !== "feature");
        const feats = refs.filter((r) => r.kind === "feature");
        return (
          <div className="bf-card p-4 mb-8">
            {areas.length > 0 && (
              <div className="mb-3">
                <p className="text-xs font-extrabold mb-2" style={{ color: "var(--bf-ink)" }}>エリアでさらに絞り込む</p>
                <div className="flex flex-wrap gap-1.5">
                  {areas.map((r) => (
                    <Link key={r.href} href={r.href} className="bf-chip-link">{r.label}</Link>
                  ))}
                </div>
              </div>
            )}
            {feats.length > 0 && (
              <div>
                <p className="text-xs font-extrabold mb-2" style={{ color: "var(--bf-ink)" }}>条件でさらに絞り込む</p>
                <div className="flex flex-wrap gap-1.5">
                  {feats.map((r) => (
                    <Link key={r.href} href={r.href} className="bf-chip-link">{r.label}</Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        );
      })()}

      {(() => {
        // 2026-12-31 公開前チェック [14]（tomomi-2 fit-best 1587987963932057612・1587994622242586736）：
        // 区の一覧 →「同じ市のほかの区」。出せる区が無い区の一覧と、市の一覧 →「同じ都道府県のほかの市区町村」。1ページに両方は出さない。
        // リンク先は sitemap に載る一覧だけ（掲載5件以上・親と同じ中身でない・canonical を寄せていない＝app/sitemap.ts と同じ条件）。
        // チップの文字は見出しに出す県名・市名を省く（既存の「エリアでさらに絞り込む」は変えない）
        const isWard = !!labels.ward && segs.length === 3 && segs[2].startsWith("ward-");
        const isCity = !labels.ward && !!labels.city && segs.length === 2 && segs[1].startsWith("city-");
        if (!isWard && !isCity) return null;
        const tax = taxonomiesForList();
        const eligible = (q: string, ps: string[]) => resolveListPage(ps).stores.length >= WARD_LINK_MIN && !listSameAsParent(ps) && !listCanonicalMap()[q];
        const strip = (label: string, head: string) => (head && label.startsWith(head) && label.length > head.length ? label.slice(head.length) : label);
        const all = listPaths().filter((q) => q !== p).map((q) => ({ q, ps: q.replace("/gyms/list/", "").split("/") }));
        let heading = "";
        let sibs: { href: string; label: string }[] = [];
        if (isWard) {
          sibs = all
            .filter(({ ps }) => ps.length === 3 && ps[0] === segs[0] && ps[1] === segs[1] && ps[2].startsWith("ward-"))
            .filter(({ q, ps }) => eligible(q, ps))
            .map(({ q, ps }) => ({ href: q, label: strip(tax.ward[ps[2].slice(5)] || "", labels.city || "") }));
          heading = `同じ市のほかの区（${labels.city || ""}）`;
        }
        if (!sibs.length) {
          sibs = all
            .filter(({ ps }) => ps.length === 2 && ps[0] === segs[0] && ps[1].startsWith("city-") && ps[1] !== segs[1])
            .filter(({ q, ps }) => eligible(q, ps))
            .map(({ q, ps }) => ({ href: q, label: strip(tax.city[ps[1].slice(5)] || "", labels.pref || "") }));
          heading = `同じ都道府県のほかの市区町村（${labels.pref || ""}）`;
        }
        sibs = sibs.filter((x) => x.label).sort((a, b) => a.label.localeCompare(b.label, "ja"));
        if (!sibs.length) return null;
        return (
          <div className="bf-card p-4 mb-8">
            <p className="text-xs font-extrabold mb-2" style={{ color: "var(--bf-ink)" }}>{heading}</p>
            <div className="flex flex-wrap gap-1.5">
              {sibs.map((r) => (
                <Link key={r.href} href={r.href} className="bf-chip-link">{r.label}</Link>
              ))}
            </div>
          </div>
        );
      })()}

      {/* 一覧カード用アイコンのSVGスプライト(形状は components/Ico.tsx と同一)。各カードは<use>で参照 */}
      {hits.length > 0 && <IcoSprite />}
      {hits.length >= 2 && <DistanceSort containerId="gym-list" />}
      <div className="space-y-4" id="gym-list">
        {hits.map(([path, s]) => {
          const b = brandMap.find((x) => x.brandId === s.brandId);
          const rev = reviews[path];
          const plans = (Array.isArray(s.pricePlans) ? s.pricePlans : []).filter((pl: any) => typeof pl.price === "number" && pl.price > 0);
          const minPlan = [...plans].sort((a: any, c: any) => a.price - c.price)[0];
          // 1回あたり最安(回数のあるプラン)
          const perList = plans
            .map((pl: any) => { const sc = pl.sessionCount ? Number(String(pl.sessionCount).replace(/[^0-9]/g, "")) : 0; return sc > 0 ? { per: Math.round(pl.price / sc), sc } : null; })
            .filter(Boolean) as { per: number; sc: number }[];
          const minPer = perList.sort((a, b) => a.per - b.per)[0];
          // 入会金(0=無料)
          const joinFees = plans.map((pl: any) => pl.membershipFee).filter((n: any) => typeof n === "number");
          const freeJoin = joinFees.length > 0 && Math.min(...joinFees) === 0;
          // 営業時間から早朝/夜間判定
          const oh: string = s.openingHours || "";
          const times = [...oh.matchAll(/(\d{1,2}):\d{2}/g)].map((m) => Number(m[1]));
          const opensEarly = times.length > 0 && Math.min(...times) <= 7;
          const closesLate = times.length > 0 && Math.max(...times) >= 22;
          const feats: any[] = Array.isArray(s.features) ? s.features : [];
          const featNames = feats.map((f: any) => f?.name).filter(Boolean) as string[];
          const hasTrial = featNames.includes("トライアルプラン");
          // 絞り込み中の条件(feature/tag)にマッチするか→先頭に✓表示
          const activeCond = [labels.feature, labels.tag].filter(Boolean) as string[];
          const sortedFeats = [...featNames].sort((a, b) => (activeCond.includes(b) ? 1 : 0) - (activeCond.includes(a) ? 1 : 0));
          return (
            <StoreLink as="div" key={path} href={path} className="bf-card bf-card-hover group glc" data-lat={rev?.lat ?? undefined} data-lng={rev?.lng ?? undefined}>
              {/* 軽量化(2026-11-08): class/styleはglobals.cssの.glc-*に集約・アイコンはSVGスプライト参照(表示内容・見た目は不変) */}
              <div className="glc-top">
                <div className="min-w-0">
                  <h2 className="glc-name">
                    {`${b?.name || ""} ${s.name}`}
                  </h2>
                  {rev?.rating != null && (
                    <p className="glc-rv">
                      <span className="glc-rvl">Googleマップ</span>
                      <span>{"★".repeat(Math.round(rev.rating))}<span className="glc-off">{"★".repeat(5 - Math.round(rev.rating))}</span></span>
                      <span className="glc-rvn">{rev.rating.toFixed(1)}</span>
                      <span className="glc-mu">{`（${rev.count != null ? `${rev.count}件・` : ""}${PLACE_REVIEWS_FETCHED}取得）`}</span>
                    </p>
                  )}
                  {s.catchcopy && <p className="glc-cc">{s.catchcopy}</p>}
                </div>
                {minPlan && (
                  <div className="glc-pr">
                    {minPer ? (
                      <>
                        <p className="glc-prl">{`1回あたり（${minPer.sc}回換算）`}</p>
                        <p className="bf-price glc-prv">{minPer.per.toLocaleString()}<span className="glc-u">円〜</span></p>
                      </>
                    ) : (
                      <>
                        <p className="glc-prl">{`最安プラン（${planPriceLabel(minPlan)}）`}</p>
                        <p className="bf-price glc-prv">{minPlan.price.toLocaleString()}<span className="glc-u">円〜</span></p>
                      </>
                    )}
                  </div>
                )}
              </div>
              {/* 訴求バッジ */}
              {(freeJoin || hasTrial || closesLate || opensEarly) && (
                <div className="glc-bdg">
                  {freeJoin && <span className="glc-b1">入会金無料</span>}
                  {hasTrial && <span className="glc-b2">無料体験あり</span>}
                  {closesLate && <span className="glc-b3">夜間OK</span>}
                  {opensEarly && <span className="glc-b3">早朝OK</span>}
                </div>
              )}
              <div className="glc-info">
                {s.access && <p className="glc-row"><svg className="glc-ic" aria-hidden><use href="#bfi-train" /></svg><span>{s.access}<span data-dist className="glc-dist" /></span></p>}
                {s.openingHours && <p className="glc-row"><svg className="glc-ic" aria-hidden><use href="#bfi-clock" /></svg><span>{s.openingHours.split("\n")[0]}</span></p>}
                {s.address && <p className="glc-row"><svg className="glc-ic" aria-hidden><use href="#bfi-pin" /></svg><span className="line-clamp-1">{s.address}</span></p>}
              </div>
              {sortedFeats.length > 0 && (
                <div className="glc-chips">
                  {sortedFeats.slice(0, 4).map((name) => (
                    <span key={name} className={activeCond.includes(name) ? "bf-chip glc-on" : "bf-chip"}>
                      {activeCond.includes(name) ? `✓ ${name}` : name}
                    </span>
                  ))}
                </div>
              )}
              <span className="glc-arr"><svg className="glc-i" aria-hidden><use href="#bfi-chev" /></svg></span>
            </StoreLink>
          );
        })}
        {hits.length === 0 && (
          <p className="text-sm text-gray-500">条件に一致するジムが見つかりませんでした。</p>
        )}
      </div>
      </div>
    </div>
  );
}
