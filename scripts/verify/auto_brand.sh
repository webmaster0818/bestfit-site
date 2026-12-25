#!/bin/bash
# 使い方: auto_brand.sh <brand> <公式トップURL> <作業フォルダ>
# robots.txt 確認（AIエージェント/全体の不許可があれば中止）→ 内部リンク収集 → 店舗割当 → 本文照合
b="$1"; top="$2"; out="$3"; lst="$4"; cd "$(dirname "$0")/../.."
host=$(echo "$top" | sed -E 's#(https?://[^/]+).*#\1#')
rb=$(curl -s -m 15 -A 'Mozilla/5.0' "$host/robots.txt")
if echo "$rb" | awk 'BEGIN{IGNORECASE=1} /^user-agent:/{ua=tolower($0)} /^disallow:[ \t]*\/[ \t]*$/{ if (ua ~ /(\*|claude|anthropic)/) {print "BLOCK"; exit} }' | grep -q BLOCK; then echo "$b ROBOTS_BLOCK"; exit 2; fi
bash scripts/verify/discover.sh "$top" "$out" $lst >/dev/null
[ -n "$lst" ] && echo "$lst" >> "$out/cands.txt"; echo "$top" >> "$out/cands.txt"; sort -u "$out/cands.txt" -o "$out/cands.txt"
export PREFER="$lst"
grep -iE 'price|plan|menu|course|ryokin|fee|system' "$out/cands.txt" | head -3 > "$out/extra.txt"
python3 scripts/verify/make_cfg.py "$b" "$out" "$out/cands.txt" $(cat "$out/extra.txt")
