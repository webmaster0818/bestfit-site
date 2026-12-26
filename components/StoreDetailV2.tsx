import Link from "next/link";

// 店舗ページの新しいレイアウト（見本・2026-12-26）。照合済みの項目（data/store-v2.json）だけを表示する。
// 公式に記載の無い項目は欄ごと出さない。紹介文・キャッチコピーは店舗データ（MediaXAI の文章）をそのまま表示する。

export type StoreV2 = {
  checkedAt: string;
  sourceLabel: string;
  glance: {
    cheapest: { label: string; price: number; unit: string; condition: string };
    startCost?: { price: number; breakdown: string; condition: string };
    access?: string;
  };
  startup: { item: string; price: string; note: string }[];
  courses: { name: string; visits: string; hours: string; minutes: string; price: number }[];
  courseNotes: string[];
  rental?: string;
  payment?: string;
  address?: string;
  station?: string;
  hours?: string;
  closed?: string;
  openingHoursLd?: string;
};

type LinkItem = { path: string; label: string; sub?: string };

const ink = "#1f2a37";
const sub = "#5b6776";
const line = "#dfe4ea";
const accent = "#0f766e";
const accentSoft = "#ecf7f5";

function jpDate(iso: string) {
  const [y, m, d] = iso.split("-").map(Number);
  return `${y}年${m}月${d}日`;
}

function Head({ no, children }: { no: string; children: React.ReactNode }) {
  return (
    <h2 className="flex items-baseline gap-3 text-lg md:text-xl font-bold mb-4 pb-2" style={{ color: ink, borderBottom: `1px solid ${line}` }}>
      <span className="text-xs font-mono tracking-wider" style={{ color: accent }}>{no}</span>
      <span>{children}</span>
    </h2>
  );
}

function AdButton({ href, cvTag, label, primary }: { href: string; cvTag?: string | null; label: string; primary?: boolean }) {
  return (
    <div className="my-6 text-center">
      {cvTag ? <span aria-hidden="true" dangerouslySetInnerHTML={{ __html: String(cvTag).replace(/<img(?![^>]*\salt=)/g, '<img alt=""') }} /> : null}
      <a href={href} rel="sponsored nofollow" target="_blank" className={primary ? "bf-cta w-full sm:w-auto" : "bf-cta-sub"}>{label}</a>
      <p className="text-[10px] mt-2" style={{ color: sub }}>※広告リンクを含みます</p>
    </div>
  );
}

export default function StoreDetailV2({
  brandName, storeName, catchcopy, lead, v2, affiliateLink, affiliateLinkCvTag, crumbs, nearby, sameBrand, brandArticleHref,
}: {
  brandName: string; storeName: string; catchcopy?: string | null; lead?: string | null; v2: StoreV2;
  affiliateLink?: string | null; affiliateLinkCvTag?: string | null;
  crumbs: LinkItem[]; nearby: LinkItem[]; sameBrand: LinkItem[]; brandArticleHref: string | null;
}) {
  const yen = (n: number) => `${n.toLocaleString()}円`;
  const title = `${brandName} ${storeName}`.trim();
  return (
    <article style={{ color: ink, background: "#fff" }}>
      <div className="max-w-3xl mx-auto px-4 pt-6 md:pt-10 pb-12">
        <nav className="text-xs mb-6" style={{ color: sub }} aria-label="パンくずリスト">
          {crumbs.map((c, i) => (
            <span key={c.path}>
              {i > 0 && <span className="mx-1">/</span>}
              {i < crumbs.length - 1 ? <Link href={c.path} className="hover:underline">{c.label}</Link> : <span>{c.label}</span>}
            </span>
          ))}
        </nav>

        {/* 1. 店名・キャッチコピー・紹介文（店舗データの文章のまま） */}
        <header className="mb-8">
          <p className="text-xs font-semibold mb-2" style={{ color: accent }}>パーソナルジム｜{brandName}</p>
          <h1 className="text-2xl md:text-3xl font-extrabold leading-snug mb-3">{title}</h1>
          {catchcopy && <p className="text-base font-semibold mb-4" style={{ color: sub }}>{catchcopy}</p>}
          {lead && <p className="text-sm leading-7 whitespace-pre-line">{lead}</p>}
        </header>

        {/* 2. ひと目でわかる */}
        <section className="mb-10" aria-labelledby="glance">
          <h2 id="glance" className="sr-only">ひと目でわかる</h2>
          <div className="rounded-xl overflow-hidden" style={{ border: `1px solid ${line}` }}>
            <p className="px-4 py-2 text-xs font-bold" style={{ background: accentSoft, color: accent }}>ひと目でわかる</p>
            <dl className="grid sm:grid-cols-3">
              <div className="px-4 py-4" style={{ borderTop: `1px solid ${line}` }}>
                <dt className="text-xs mb-1" style={{ color: sub }}>いちばん安いコース</dt>
                <dd>
                  <span className="block text-sm font-semibold">{v2.glance.cheapest.label}</span>
                  <span className="block text-xl font-extrabold">{yen(v2.glance.cheapest.price)}<span className="text-xs font-normal ml-1">{v2.glance.cheapest.unit}</span></span>
                  <span className="block text-xs mt-1" style={{ color: sub }}>{v2.glance.cheapest.condition}</span>
                </dd>
              </div>
              {v2.glance.startCost && (
                <div className="px-4 py-4 sm:border-l" style={{ borderTop: `1px solid ${line}`, borderColor: line }}>
                  <dt className="text-xs mb-1" style={{ color: sub }}>はじめにかかるお金</dt>
                  <dd>
                    <span className="block text-xl font-extrabold">{yen(v2.glance.startCost.price)}</span>
                    <span className="block text-xs mt-1" style={{ color: sub }}>{v2.glance.startCost.breakdown}（当サイトで合計）。{v2.glance.startCost.condition}</span>
                  </dd>
                </div>
              )}
              {v2.glance.access && (
                <div className="px-4 py-4 sm:border-l" style={{ borderTop: `1px solid ${line}`, borderColor: line }}>
                  <dt className="text-xs mb-1" style={{ color: sub }}>最寄り駅から</dt>
                  <dd className="text-base font-bold">{v2.glance.access}</dd>
                </div>
              )}
            </dl>
          </div>
          {affiliateLink && <AdButton href={affiliateLink} cvTag={affiliateLinkCvTag} label="無料カウンセリングを申し込む" primary />}
        </section>

        {/* 3. はじめにかかるお金 */}
        {v2.startup.length > 0 && (
          <section className="mb-10">
            <Head no="01">はじめにかかるお金</Head>
            <ul className="space-y-3">
              {v2.startup.map((s) => (
                <li key={s.item} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 pb-3" style={{ borderBottom: `1px dashed ${line}` }}>
                  <span className="text-sm font-semibold">{s.item}</span>
                  <span className="text-base font-bold">{s.price}</span>
                  {s.note && <span className="basis-full text-xs leading-6" style={{ color: sub }}>{s.note}</span>}
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* 4. 通うときの料金 */}
        {v2.courses.length > 0 && (
          <section className="mb-10">
            <Head no="02">通うときの料金</Head>
            <div className="space-y-3">
              {v2.courses.map((c) => (
                <div key={c.name} className="rounded-lg px-4 py-3" style={{ border: `1px solid ${line}` }}>
                  <div className="flex flex-wrap items-baseline justify-between gap-2">
                    <p className="font-bold text-sm">{c.name}</p>
                    <p className="text-lg font-extrabold">{yen(c.price)}<span className="text-xs font-normal ml-1">月額（税込）</span></p>
                  </div>
                  <p className="text-xs mt-1 leading-6" style={{ color: sub }}>
                    通える回数：{c.visits}／1回の時間：{c.minutes}{c.hours ? `／利用できる時間：${c.hours}` : ""}
                  </p>
                </div>
              ))}
            </div>
            {v2.courseNotes.length > 0 && (
              <ul className="mt-3 text-xs leading-6 list-disc pl-5" style={{ color: sub }}>
                {v2.courseNotes.map((n) => <li key={n}>{n}</li>)}
              </ul>
            )}
            {affiliateLink && <AdButton href={affiliateLink} label="料金の詳細を公式サイトで見る" />}
          </section>
        )}

        {/* 5. 持ち物と貸し出し */}
        {v2.rental && (
          <section className="mb-10">
            <Head no="03">持ち物と貸し出し</Head>
            <p className="text-sm leading-7">{v2.rental}</p>
          </section>
        )}

        {/* 6. 支払い方法 */}
        {v2.payment && (
          <section className="mb-10">
            <Head no="04">支払い方法</Head>
            <p className="text-sm leading-7">{v2.payment}</p>
          </section>
        )}

        {/* 7. 行き方と営業時間 */}
        {(v2.address || v2.station || v2.hours) && (
          <section className="mb-10">
            <Head no="05">行き方と営業時間</Head>
            <dl className="text-sm">
              {([["住所", v2.address], ["最寄り駅", v2.station], ["営業時間", v2.hours], ["休み", v2.closed]] as [string, string | undefined][])
                .filter(([, v]) => v)
                .map(([k, v]) => (
                  <div key={k} className="grid grid-cols-[6.5em_1fr] gap-2 py-2" style={{ borderBottom: `1px solid ${line}` }}>
                    <dt className="font-semibold" style={{ color: sub }}>{k}</dt>
                    <dd>{v}</dd>
                  </div>
                ))}
            </dl>
          </section>
        )}

        {/* 8. 情報の確認日 */}
        <section className="mb-10">
          <p className="text-xs leading-6 rounded-lg px-4 py-3" style={{ background: "#f6f7f9", color: sub }}>
            {jpDate(v2.checkedAt)}に公式サイトの内容を確認しました（出典：{v2.sourceLabel}）。料金や内容は変わる場合があります。お申し込みの前に、公式サイトで最新の情報をご確認ください。
          </p>
        </section>

        {affiliateLink && (
          <div className="rounded-xl px-5 py-6 text-center mb-10" style={{ background: accentSoft }}>
            <p className="font-bold mb-1">{title}の無料カウンセリング・体験</p>
            <AdButton href={affiliateLink} label="無料カウンセリング・体験の申込はこちら" primary />
          </div>
        )}

        {/* 9. 近くの店・同じブランドの店・ブランドの解説記事 */}
        {nearby.length > 0 && (
          <section className="mb-8">
            <Head no="06">近くのパーソナルジム</Head>
            <ul className="text-sm divide-y" style={{ borderColor: line }}>
              {nearby.map((n) => (
                <li key={n.path} className="py-2"><Link href={n.path} className="hover:underline font-semibold" style={{ color: accent }}>{n.label}</Link>{n.sub && <span className="ml-2 text-xs" style={{ color: sub }}>{n.sub}</span>}</li>
              ))}
            </ul>
          </section>
        )}
        {sameBrand.length > 0 && (
          <section className="mb-8">
            <Head no="07">{brandName}のほかの店舗</Head>
            <ul className="text-sm flex flex-wrap gap-2">
              {sameBrand.map((n) => (
                <li key={n.path}><Link href={n.path} className="inline-block rounded-full px-3 py-1 hover:underline" style={{ border: `1px solid ${line}`, color: accent }}>{n.label}</Link></li>
              ))}
            </ul>
          </section>
        )}
        {brandArticleHref && (
          <p className="text-sm">
            <Link href={brandArticleHref} className="font-bold hover:underline" style={{ color: accent }}>{brandName}の料金・特徴の解説記事を読む →</Link>
          </p>
        )}
      </div>
    </article>
  );
}
