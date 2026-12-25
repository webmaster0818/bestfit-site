// 店舗詳細ページへのリンク。非公開（data/store-visibility.json）の店舗はリンクにせず中身だけ出す（dropWhenHidden なら何も出さない）
import Link from "next/link";
import type { ReactNode, CSSProperties } from "react";
import { isStoreHidden } from "@/lib/store-visibility";

type Props = { href: string; className?: string; style?: CSSProperties; children?: ReactNode; dropWhenHidden?: boolean; as?: "div" | "span"; [k: string]: any };

export default function StoreLink({ href, className, style, children, dropWhenHidden, as = "span", ...rest }: Props) {
  if (isStoreHidden(href)) {
    if (dropWhenHidden) return null;
    const Tag = as as any;
    const { prefetch, ...attrs } = rest as any;
    return <Tag className={className} style={style} {...attrs}>{children}</Tag>;
  }
  return <Link href={href} className={className} style={style} {...rest}>{children}</Link>;
}
