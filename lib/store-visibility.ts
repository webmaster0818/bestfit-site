// 店舗詳細ページの一時非公開（data/store-visibility.json）。fs を使わないのでクライアント部品からも読める
import vis from "@/data/store-visibility.json";

const SHOW = new Set<string>((vis as any).show || []);
const HIDE = new Set<string>((vis as any).hide || []);
const HIDE_ALL = Boolean((vis as any).hideAll);
const STORE_RE = /^\/gyms\/(?!list(?:\/|$)|listed(?:\/|$)|search(?:\/|$))[^/]+\/[^/?#]+\/?$/;

export function isStorePath(p: string | null | undefined): boolean {
  return typeof p === "string" && STORE_RE.test(p);
}

export function isStoreHidden(p: string | null | undefined): boolean {
  if (!isStorePath(p)) return false;
  const k = String(p).replace(/\/$/, "");
  if (HIDE_ALL) return !SHOW.has(k);
  return HIDE.has(k);
}

// 記事本文HTML内の、非公開店舗へのリンク <a href="/gyms/x/y">…</a> を文字だけに置き換える
export function unlinkHiddenStores(html: string): string {
  if (!HIDE_ALL && HIDE.size === 0) return html;
  return html.replace(/<a\b[^>]*\bhref="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g, (m, href, inner) => {
    const p = String(href).replace(/^https?:\/\/(?:www\.)?fit-best\.com/, "").split(/[?#]/)[0];
    return isStoreHidden(p) ? `<span>${inner}</span>` : m;
  });
}
