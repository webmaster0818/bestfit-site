import Link from "next/link";
import { isStoreHidden } from "@/lib/store-visibility";

// 店舗ページの新しいレイアウト（見本・2026-12-26）。照合済みの項目（data/store-v2.json）だけを表示する。
// 公式に記載の無い項目は欄ごと出さない。紹介文・キャッチコピーは店舗データ（MediaXAI の文章）をそのまま表示する。

export type StoreV2 = {
  checkedAt: string;
  sourceLabel: string;
  capture?: { src: string; width: number; height: number; siteLabel: string; pageUrl: string; takenAt: string };
  glance: {
    cheapest: { label: string; price: number; unit: string; condition: string };
    startCost?: { price: number; breakdown: string; condition: string };
    access?: string;
  };
  startup: { item: string; price: string; note: string }[];
  courses: { name: string; visits: string; hours: string; minutes: string; price: number; unit?: string }[];
  total3?: {
    rows: { course: string; visits: string; minutes: string; tax: string; joinFee: number; extra: { item: string; price: number }[]; base: number; baseLabel: string; total: number; perVisit: number | null; perVisitNote: string; feeTaxUnstated?: boolean; joinFeeLabel?: string }[];
    others: { course: string; total: number; perVisit?: number; note: string }[];
    conditional: string[];
    notes: string[];
  };
  compare?: {
    note: string | null;
    rows: { name: string; path?: string; taxNote?: string; km: number | null; course: string; total: number; perVisit: number | null; perVisitNote: string; visits: string; minutes: string; checkedAt: string; self: boolean; tilde: boolean; note?: string }[];
    extraNote?: string;
  };
  fit?: { good: string[]; bad: string[] };
  courseNotes: string[];
  rental?: string;
  payment?: string;
  address?: string;
  station?: string;
  hours?: string;
  closed?: string;
  openingHoursLd?: string;
  accessNote?: string;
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
  let headNo = 0;
  const no = () => String(++headNo).padStart(2, "0");
  return (
    <article style={{ color: ink }}>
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
          {v2.capture && (
            <figure className="-mx-4 sm:mx-0 mb-5">
              <img src={v2.capture.src} width={v2.capture.width} height={v2.capture.height} alt={`${v2.capture.siteLabel} 公式サイトの画面`}
                className="block w-full h-auto sm:rounded-lg" style={{ border: `1px solid ${line}` }} decoding="async" />
              <figcaption className="mx-4 sm:mx-0 mt-2 text-xs" style={{ color: sub }}>
                出典：<a href={v2.capture.pageUrl} target="_blank" rel="noopener" className="underline">{v2.capture.siteLabel}公式サイト</a>（{v2.capture.takenAt}時点）
              </figcaption>
            </figure>
          )}
          {lead && <p className="text-sm leading-7 whitespace-pre-line">{lead}</p>}
        </header>

        {/* 2. ひと目でわかる */}
        <section className="mb-10" aria-labelledby="glance">
          <h2 id="glance" className="sr-only">基本情報</h2>
          <div className="rounded-xl overflow-hidden" style={{ border: `1px solid ${line}` }}>
            <p className="px-4 py-2 text-xs font-bold" style={{ background: accentSoft, color: accent }}>基本情報</p>
            <dl className="grid sm:grid-cols-3">
              <div className="px-4 py-4" style={{ borderTop: `1px solid ${line}` }}>
                <dt className="text-xs mb-1" style={{ color: sub }}>最安プラン</dt>
                <dd>
                  <span className="block text-sm font-semibold">{v2.glance.cheapest.label}</span>
                  <span className="block text-xl font-extrabold">{yen(v2.glance.cheapest.price)}<span className="text-xs font-normal ml-1">{v2.glance.cheapest.unit}</span></span>
                  <span className="block text-xs mt-1" style={{ color: sub }}>{v2.glance.cheapest.condition}</span>
                </dd>
              </div>
              {v2.glance.startCost && (
                <div className="px-4 py-4 sm:border-l" style={{ borderTop: `1px solid ${line}`, borderColor: line }}>
                  <dt className="text-xs mb-1" style={{ color: sub }}>初期費用</dt>
                  <dd>
                    <span className="block text-xl font-extrabold">{yen(v2.glance.startCost.price)}</span>
                    <span className="block text-xs mt-1" style={{ color: sub }}>{v2.glance.startCost.breakdown}{v2.glance.startCost.condition ? `／${v2.glance.startCost.condition}` : ""}</span>
                  </dd>
                </div>
              )}
              {v2.glance.access && (
                <div className="px-4 py-4 sm:border-l" style={{ borderTop: `1px solid ${line}`, borderColor: line }}>
                  <dt className="text-xs mb-1" style={{ color: sub }}>アクセス</dt>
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
            <Head no={no()}>入会時の費用</Head>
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
            <Head no={no()}>料金プラン</Head>
            <div className="space-y-3">
              {v2.courses.map((c) => (
                <div key={c.name} className="rounded-lg px-4 py-3" style={{ border: `1px solid ${line}` }}>
                  <div className="flex flex-wrap items-baseline justify-between gap-2">
                    <p className="font-bold text-sm">{c.name}</p>
                    <p className="text-lg font-extrabold">{yen(c.price)}<span className="text-xs font-normal ml-1">{c.unit || "月額（税込）"}</span></p>
                  </div>
                  <p className="text-xs mt-1 leading-6" style={{ color: sub }}>
                    回数：{c.visits}／時間：{c.minutes}{c.hours ? `／利用時間：${c.hours}` : ""}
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


        {/* 3か月の総額と1回あたり（2026-12-27 見本） */}
        {v2.total3 && (
          <section className="mb-10">
            <Head no={no()}>3か月の総額</Head>
            <div className="space-y-4">
              {v2.total3.rows.map((r) => (
                <div key={r.course} className="rounded-xl overflow-hidden" style={{ border: `1px solid ${line}` }}>
                  <p className="px-4 py-2 text-sm font-bold" style={{ background: accentSoft, color: accent }}>{r.course}</p>
                  <div className="px-4 py-3">
                    <p className="text-xs mb-2" style={{ color: sub }}>回数：{r.visits}／時間：{r.minutes}／{r.tax === "税込" || r.tax === "税抜" ? r.tax : "税表記なし"}</p>
                    <dl className="text-sm">
                      <div className="flex justify-between py-1"><dt>{r.joinFeeLabel ?? "入会金（通常）"}</dt><dd>{yen(r.joinFee)}</dd></div>
                      {r.extra.map((x) => <div key={x.item} className="flex justify-between py-1"><dt>{x.item}</dt><dd>{yen(x.price)}</dd></div>)}
                      <div className="flex justify-between py-1"><dt>{r.baseLabel}</dt><dd>{yen(r.baseLabel.includes("× 3") ? r.base * 3 : r.base)}</dd></div>
                      <div className="flex justify-between py-2 mt-1 font-extrabold text-base" style={{ borderTop: `1px solid ${line}` }}><dt>3か月の総額</dt><dd>{yen(r.total)}</dd></div>
                      {r.perVisit != null && <div className="flex justify-between gap-3 py-1"><dt className="whitespace-nowrap">1回あたり</dt><dd className="font-bold text-right">{yen(r.perVisit)}{r.perVisitNote && <span className="text-xs font-normal ml-1" style={{ color: sub }}>（{r.perVisitNote}）</span>}</dd></div>}
                    </dl>
                  </div>
                </div>
              ))}
            </div>
            {v2.total3.others.length > 0 && (
              <div className="mt-4">
                <p className="text-xs font-bold mb-1" style={{ color: sub }}>その他のプランの3か月総額（入会金込み{v2.total3.rows[0]?.tax === "税込" && !v2.total3.rows[0]?.feeTaxUnstated ? "・税込" : ""}）</p>
                <ul className="text-sm">
                  {v2.total3.others.map((o) => (
                    <li key={o.course} className="flex flex-wrap justify-between gap-x-3 py-1.5" style={{ borderBottom: `1px dashed ${line}` }}>
                      <span>{o.course}</span>
                      <span className="font-bold">{yen(o.total)}{o.perVisit ? `（1回あたり${yen(o.perVisit)}）` : ""}</span>
                      {o.note && <span className="basis-full text-xs" style={{ color: sub }}>{o.note}</span>}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <ul className="mt-3 text-xs leading-6 list-disc pl-5" style={{ color: sub }}>
              <li>3か月総額＝入会金（通常料金）＋必須の諸費用＋月額×3か月。体験料・オプションは含みません。</li>
              {v2.total3.notes.map((n) => <li key={n}>{n}</li>)}
              {v2.total3.conditional.map((n) => <li key={n}>入会特典：{n}</li>)}
            </ul>
          </section>
        )}

        {/* 近くの店との比較（2026-12-27 見本） */}
        {v2.compare && v2.compare.rows.length > 1 && (
          <section className="mb-10">
            <Head no={no()}>近隣ジムとの料金比較</Head>
            {v2.compare.note && <p className="text-sm leading-7 mb-3 rounded-lg px-4 py-3" style={{ background: "#fff8e6" }}>{v2.compare.note}</p>}
            <div className="overflow-x-auto -mx-4 px-4">
              <table className="w-full text-xs md:text-sm border-collapse" style={{ minWidth: 570, tableLayout: "fixed" }}>
                <colgroup><col style={{ width: 112 }} /><col style={{ width: 88 }} /><col style={{ width: 66 }} /><col style={{ width: 84 }} /><col style={{ width: 62 }} /><col style={{ width: 58 }} /><col style={{ width: 100 }} /></colgroup>
                <thead>
                  <tr style={{ background: "#f6f7f9", color: sub }}>
                    {["店舗", "3か月総額", "月の回数", "1回あたり", "時間", "距離", "確認日"].map((h) => <th key={h} className="text-left font-semibold px-2 py-2 whitespace-nowrap" style={{ borderBottom: `1px solid ${line}` }}>{h}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {v2.compare.rows.map((r, i) => {
                    const odd = !/^月4回$|月4回相当|月4〜5回/.test(r.visits);
                    return (
                      <tr key={r.name + r.course + i} style={{ background: r.self ? accentSoft : undefined, borderBottom: `1px solid ${line}` }}>
                        <td className="px-2 py-2 align-top break-words">{r.path && !r.self && !isStoreHidden(r.path) ? <Link href={r.path} className="font-semibold underline" style={{ color: accent }}>{r.name}</Link> : <span className="font-semibold">{r.name}</span>}{r.self && <span className="ml-1 text-[10px] font-bold" style={{ color: accent }}>この店舗</span>}<span className="block text-[11px]" style={{ color: sub }}>{r.course}</span>{r.taxNote && <span className="block text-[10px] mt-0.5" style={{ color: "#b45309" }}>{r.taxNote}</span>}{r.note && <span className="block text-[10px] mt-0.5" style={{ color: "#b45309" }}>{r.note}</span>}</td>
                        <td className="px-2 py-2 align-top whitespace-nowrap font-bold">{yen(r.total)}{r.tilde ? "〜" : ""}</td>
                        <td className="px-2 py-2 align-top" style={odd ? { color: "#b45309", fontWeight: 700 } : undefined}>{r.visits}</td>
                        <td className="px-2 py-2 align-top">{r.perVisit == null ? "—" : `${yen(r.perVisit)}${r.tilde ? "〜" : ""}`}{r.perVisitNote && <span className="block text-[10px]" style={{ color: sub }}>{r.perVisitNote}</span>}</td>
                        <td className="px-2 py-2 align-top">{r.minutes}</td>
                        <td className="px-2 py-2 align-top whitespace-nowrap">{r.km == null ? "—" : `約${r.km.toFixed(1)}km`}</td>
                        <td className="px-2 py-2 align-top whitespace-nowrap">{jpDate(r.checkedAt)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <ul className="mt-3 text-xs leading-6 list-disc pl-5" style={{ color: sub }}>
              <li>掲載店舗：半径3km以内（直線距離）の他ブランド。近い順・1ブランド1店舗。広告掲載の有無は順番に関係ありません。</li>
              <li>各店とも月4回（または最も近い回数）のプランで計算。月4回以外は<span style={{ color: "#b45309", fontWeight: 700 }}>色付き</span>で表示しています。</li>
              <li>3か月総額＝入会金（通常料金）＋必須の諸費用＋3か月分の料金。1回あたり＝月額（コース料金）÷回数（入会金を除く）。{v2.compare.rows.some((r) => r.taxNote) ? "税表記のない店舗を除き税込。" : "すべて税込。"}</li>
              <li>公式サイトで料金・回数が確認できない店舗は掲載していません。</li>
              {v2.compare.extraNote && <li>{v2.compare.extraNote}</li>}
            </ul>
          </section>
        )}

        {/* 向いている人・向いていない人（2026-12-27 見本） */}
        {v2.fit && (v2.fit.good.length > 0 || v2.fit.bad.length > 0) && (
          <section className="mb-10">
            <Head no={no()}>おすすめな人・ほかも検討したい人</Head>
            <div className="grid sm:grid-cols-2 gap-3">
              <div className="rounded-lg px-4 py-3" style={{ border: `1px solid ${line}` }}>
                <p className="text-sm font-bold mb-2" style={{ color: accent }}>おすすめな人</p>
                <ul className="text-sm leading-7 list-disc pl-5">{v2.fit.good.map((g) => <li key={g}>{g}</li>)}</ul>
              </div>
              <div className="rounded-lg px-4 py-3" style={{ border: `1px solid ${line}` }}>
                <p className="text-sm font-bold mb-2" style={{ color: "#b45309" }}>ほかのジムも検討したい人</p>
                <ul className="text-sm leading-7 list-disc pl-5">{v2.fit.bad.map((g) => <li key={g}>{g}</li>)}</ul>
              </div>
            </div>
          </section>
        )}

        {/* 5. 持ち物と貸し出し */}
        {v2.rental && (
          <section className="mb-10">
            <Head no={no()}>レンタル・持ち物</Head>
            <p className="text-sm leading-7">{v2.rental}</p>
          </section>
        )}

        {/* 6. 支払い方法 */}
        {v2.payment && (
          <section className="mb-10">
            <Head no={no()}>支払い方法</Head>
            <p className="text-sm leading-7">{v2.payment}</p>
          </section>
        )}

        {/* 7. 行き方と営業時間 */}
        {(v2.address || v2.station || v2.hours) && (
          <section className="mb-10">
            <Head no={no()}>アクセス・営業時間</Head>
            <dl className="text-sm">
              {([["住所", v2.address], ["最寄り駅", v2.station], ["営業時間", v2.hours], ["定休日", v2.closed]] as [string, string | undefined][])
                .filter(([, v]) => v)
                .map(([k, v]) => (
                  <div key={k} className="grid grid-cols-[6.5em_1fr] gap-2 py-2" style={{ borderBottom: `1px solid ${line}` }}>
                    <dt className="font-semibold" style={{ color: sub }}>{k}</dt>
                    <dd>{v}</dd>
                  </div>
                ))}
            </dl>
            {v2.accessNote && <p className="text-xs mt-2" style={{ color: sub }}>{v2.accessNote}</p>}
          </section>
        )}

        {/* 8. 情報の確認日 */}
        <section className="mb-10">
          <p className="text-xs leading-6 rounded-lg px-4 py-3" style={{ background: "#f6f7f9", color: sub }}>
            情報確認日：{jpDate(v2.checkedAt)}（出典：{v2.sourceLabel}）<br />※料金・サービス内容は変更される場合があります。最新の情報は公式サイトでご確認ください。
          </p>
        </section>

        {affiliateLink && (
          <div className="rounded-xl px-5 py-6 text-center mb-10" style={{ background: accentSoft }}>
            <p className="font-bold mb-1">{title}の無料カウンセリング・体験</p>
            <AdButton href={affiliateLink} label="無料カウンセリング・体験の申込はこちら" primary />
          </div>
        )}

        {/* 9. 近くの店・同じブランドの店・ブランドの解説記事 */}
        {/* 近隣のパーソナルジム欄は出さない（距離・徒歩分数が照合済みでないため・tomomi-2 1586758937351299123）。近い店は比較表で足りる */}
        {false && nearby.length > 0 && (
          <section className="mb-8">
            <Head no={no()}>近隣のパーソナルジム</Head>
            <ul className="text-sm divide-y" style={{ borderColor: line }}>
              {nearby.map((n) => (
                <li key={n.path} className="py-2"><Link href={n.path} className="hover:underline font-semibold" style={{ color: accent }}>{n.label}</Link>{n.sub && <span className="ml-2 text-xs" style={{ color: sub }}>{n.sub}</span>}</li>
              ))}
            </ul>
          </section>
        )}
        {sameBrand.length > 0 && (
          <section className="mb-8">
            <Head no={no()}>{brandName}の他店舗</Head>
            <ul className="text-sm flex flex-wrap gap-2">
              {sameBrand.map((n) => (
                <li key={n.path}><Link href={n.path} className="inline-block rounded-full px-3 py-1 hover:underline" style={{ border: `1px solid ${line}`, color: accent }}>{n.label}</Link></li>
              ))}
            </ul>
          </section>
        )}
        {brandArticleHref && (
          <p className="text-sm">
            <Link href={brandArticleHref} className="font-bold hover:underline" style={{ color: accent }}>{brandName}の料金・特徴を詳しく見る →</Link>
          </p>
        )}
      </div>
    </article>
  );
}
