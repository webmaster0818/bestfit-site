#!/bin/bash
# 使い方: discover.sh <トップURL> <保存先> [追加でたどる一覧ページURL...]
# トップと一覧ページから同一ホストの内部リンクを集め <保存先>/cands.txt に書く（ブログ・画像・管理画面などは除く）
top="$1"; out="$2"; shift 2; mkdir -p "$out"; host=$(echo "$top" | sed -E 's#(https?://[^/]+).*#\1#')
: > "$out/links.txt"
for u in "$top" "$@"; do
  curl -s -L -m 25 -A 'Mozilla/5.0' "$u" | grep -oE 'href="[^"#?]*"' | sed 's/href="//;s/"$//' | sed -E "s#^/#$host/#" | grep "^$host/" >> "$out/links.txt"; sleep 1
done
grep -viE 'wp-|/feed|\.(css|js|png|jpe?g|svg|webp|ico|pdf|gif|xml)$|blog|column|news|/category/|/tag/|/author/|/page/[0-9]|privacy|policy|contact|recruit|company|tokusho|law|sitemap|/en/|faq|voice|media|archives|/202[0-9]/|xmlrpc|campaign' "$out/links.txt" | sed -E 's#/$##' | sort -u | sed 's#$#/#' | head -150 > "$out/cands.txt"
echo "$host $(wc -l < "$out/cands.txt") candidates"
