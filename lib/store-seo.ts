// ジム詳細ページの検索対策（試験導入・2026-12-15 MediaXAI 承認 fit-best ch msg 1582239649315823617）
// 対象：data/store-seo-pilot.json の paths（表示の多い20店）。4週後に順位を比べてから全店へ広げるか判断する。
// - 口コミ欄：Google の評点・件数は data/place-ratings-fresh.json（Places API・月1回取得）のみ使う。
//   Google の規約上、取得から30日を過ぎた値は出さない（古い data/place-reviews.json の★は使わない）。
// - title：取得から30日以内の評点がある店だけ「口コミ・評判」を入れる（本文に無いものを title で約束しない）。
// - 近隣比較・相場・FAQ：当サイトの店舗DB（stores.json）からの計算のみ。推測で埋めない。
import fs from "fs";
import path from "path";
import { stores, brands, planPriceLabel } from "@/lib/data";

const DATA = path.join(process.cwd(), "data");
const FRESH_DAYS = 30;

type Pilot = { since: string; paths: string[]; aliases: Record<string, string> };
let _pilot: Pilot | null = null;
function pilot(): Pilot {
  if (_pilot) return _pilot;
  try {
    _pilot = JSON.parse(fs.readFileSync(path.join(DATA, "store-seo-pilot.json"), "utf-8"));
  } catch {
    _pilot = { since: "", paths: [], aliases: {} };
  }
  return _pilot as Pilot;
}

export function isSeoPilot(p: string): boolean {
  return pilot().paths.includes(p);
}

export function brandAlias(brandSlug: string): string | null {
  return pilot().aliases[brandSlug.toLowerCase()] || null;
}

export type FreshRating = { rating: number; count: number; mapsUri: string; fetchedAt: string };
let _fresh: Record<string, FreshRating> | null = null;
export function freshRating(p: string, now: Date = new Date()): FreshRating | null {
  if (!_fresh) {
    try {
      _fresh = JSON.parse(fs.readFileSync(path.join(DATA, "place-ratings-fresh.json"), "utf-8")).stores || {};
    } catch {
      _fresh = {};
    }
  }
  const r = (_fresh as Record<string, FreshRating>)[p];
  if (!r || typeof r.rating !== "number" || typeof r.count !== "number" || !r.fetchedAt) return null;
  const age = (now.getTime() - new Date(r.fetchedAt).getTime()) / 86400000;
  return age >= 0 && age <= FRESH_DAYS ? r : null;
}

export function storeDisplayName(brandName: string, brandSlug: string, storeName: string): string {
  const alias = brandAlias(brandSlug);
  const b = alias && !brandName.includes(alias) ? `${brandName}（${alias}）` : brandName;
  return `${b} ${storeName}`.trim();
}

// 料金プランのうち、料金が数値のもので最安
export function cheapestPlan(st: any): any | null {
  const plans: any[] = Array.isArray(st?.pricePlans) ? st.pricePlans : [];
  return plans.filter((pl) => typeof pl.price === "number" && pl.price > 0).sort((a, b) => a.price - b.price)[0] || null;
}

// 1回あたりの料金：回数のあるプランのうち最も安い単価（月額プランは回数があるものだけ）
export function minPerSession(st: any): number | null {
  const plans: any[] = Array.isArray(st?.pricePlans) ? st.pricePlans : [];
  const vals = plans
    .map((pl) => {
      const n = Number(String(pl.sessionCount ?? pl.numberOfTimes ?? "").replace(/[^0-9]/g, ""));
      return typeof pl.price === "number" && pl.price > 0 && n > 0 ? Math.round(pl.price / n) : null;
    })
    .filter((v): v is number => v != null);
  return vals.length ? Math.min(...vals) : null;
}

export function membershipFeeRange(st: any): { min: number; max: number } | null {
  const plans: any[] = Array.isArray(st?.pricePlans) ? st.pricePlans : [];
  const f = plans.map((pl) => pl.membershipFee).filter((v) => typeof v === "number");
  return f.length ? { min: Math.min(...f), max: Math.max(...f) } : null;
}

export type CompareRow = { path: string; label: string; self: boolean; minLabel: string; minPrice: number | null; perSession: number | null; fee: string };
export function compareRows(p: string, nearbyPaths: string[]): CompareRow[] {
  const all = stores() as Record<string, any>;
  const bs = Object.values(brands());
  return [p, ...nearbyPaths].map((sp) => {
    const st = all[sp];
    const b = bs.find((x) => x.brandId === st?.brandId);
    const cp = cheapestPlan(st);
    const fr = membershipFeeRange(st);
    return {
      path: sp,
      label: `${b?.name || ""} ${st?.name || ""}`.trim(),
      self: sp === p,
      minLabel: cp ? planPriceLabel(cp) : "",
      minPrice: cp ? cp.price : null,
      perSession: minPerSession(st),
      fee: fr ? (fr.min === fr.max ? (fr.min === 0 ? "0円" : `${fr.min.toLocaleString()}円`) : `${fr.min.toLocaleString()}〜${fr.max.toLocaleString()}円`) : "—",
    };
  });
}

// 同じ区（区が無ければ市）に掲載している店舗の「1回あたり最安料金」の中央値。3店未満なら出さない
export function areaPerSessionMedian(p: string): { area: string; median: number; n: number; selfRank: number | null } | null {
  const all = stores() as Record<string, any>;
  const me = all[p];
  if (!me) return null;
  const useWard = !!me._wardCode;
  const area = useWard ? `${me._cityName || ""}${me._wardName || ""}` : me._cityName || "";
  const peers = Object.entries(all).filter(([, st]) => (useWard ? st._wardCode === me._wardCode && st._cityCode === me._cityCode : st._cityCode === me._cityCode));
  const vals = peers.map(([sp, st]) => ({ sp, v: minPerSession(st) })).filter((x) => x.v != null) as { sp: string; v: number }[];
  if (vals.length < 3 || !area) return null;
  const sorted = vals.map((x) => x.v).sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  const median = sorted.length % 2 ? sorted[mid] : Math.round((sorted[mid - 1] + sorted[mid]) / 2);
  const mine = minPerSession(me);
  const selfRank = mine == null ? null : sorted.filter((v) => v < mine).length + 1;
  return { area, median, n: sorted.length, selfRank };
}

export type Faq = { q: string; a: string };
export function storeFaq(name: string, st: any): Faq[] {
  const out: Faq[] = [];
  const has = new Set((Array.isArray(st.features) ? st.features : []).map((f: any) => f?.name).filter(Boolean));
  const fr = membershipFeeRange(st);
  if (fr) {
    out.push({
      q: `${name}の入会金はいくらですか？`,
      a: fr.max === 0
        ? "当サイトに掲載している料金プランでは、いずれも入会金は0円です。"
        : fr.min === fr.max
          ? `当サイトに掲載している料金プランでは、入会金は${fr.min.toLocaleString()}円です。`
          : `当サイトに掲載している料金プランでは、入会金はプランにより${fr.min.toLocaleString()}円〜${fr.max.toLocaleString()}円です。`,
    });
  }
  const cp = cheapestPlan(st);
  if (cp) {
    const ps = minPerSession(st);
    out.push({
      q: `${name}でいちばん安い料金プランはどれですか？`,
      a: `当サイトに掲載しているプランでは「${cp.name}」の${cp.price.toLocaleString()}円（${planPriceLabel(cp)}）が最も安くなっています。${ps ? `回数のあるプランで計算した1回あたりの最安料金は約${ps.toLocaleString()}円です。` : ""}`,
    });
  }
  const tp = String(st.trialPlan1Price ?? "").replace(/[^0-9]/g, "");
  const tt = String(st.trialPlan1TrainingTime ?? "").replace(/[^0-9]/g, "");
  if (tp !== "") {
    out.push({
      q: `${name}に体験はありますか？`,
      a: `当サイトの掲載データでは、体験は${Number(tp) === 0 ? "無料" : `${Number(tp).toLocaleString()}円`}${tt && Number(tt) > 0 ? `（トレーニング${tt}分）` : ""}です。内容や料金は時期により変わるため、申込前に公式サイトでご確認ください。`,
    });
  }
  if (st.openingHours) out.push({ q: `${name}の営業時間は？`, a: `${st.openingHours}です（当サイト掲載データ時点）。` });
  if (st.access) out.push({ q: `${name}の最寄り駅・アクセスは？`, a: st.address ? `${st.access}です。住所は「${st.address}」です。` : `${st.access}です。` });
  if (has.has("駐車場")) out.push({ q: `${name}に駐車場はありますか？`, a: "当サイトの掲載データでは、駐車場ありの店舗です。台数や料金は店舗にご確認ください。" });
  if (has.has("女性トレーナー在籍")) out.push({ q: `${name}に女性トレーナーはいますか？`, a: "当サイトの掲載データでは、女性トレーナーが在籍している店舗です。指名の可否は店舗にご確認ください。" });
  const pays: string[] = (Array.isArray(st.paymentMethods) ? st.paymentMethods : []).map((x: any) => x?.paymentMethod?.name).filter(Boolean);
  if (pays.length) out.push({ q: `${name}の支払い方法は？`, a: `当サイトの掲載データでは、${pays.join("・")}に対応しています。` });
  return out;
}
