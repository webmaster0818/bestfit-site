#!/bin/bash
# 使い方: redisc.sh <brand> <作業フォルダ>  一覧ページらしい候補（studio/store/shop/location/access/gym/tenpo/salon）からもリンクを集め直して再割当
b="$1"; d="$2"; top=$(head -1 "$d/cands.txt" | sed -E 's#(https?://[^/]+/).*#\1#')
lists=$(grep -iE '/(studios?|stores?|shops?|shop-list|locations?|access|gym|tenpo|salon|clubs?)/?$' "$d/cands.txt" | head -5)
cp "$d/cands.txt" "$d/cands.prev"
bash "$(dirname "$0")/discover.sh" "$top" "$d" $lists >/dev/null
sort -u "$d/cands.prev" "$d/cands.txt" -o "$d/cands.txt"
ex=$(python3 -c "import json;print(' '.join(json.load(open('$d/cfg.json')).get('extra',[])))")
cp "$d/cfg.json" "$d/cfg.bak"
python3 "$(dirname "$0")/make_cfg.py" "$b" "$d" "$d/cands.txt" $ex
python3 - "$d" <<'P'
import json,sys
d=sys.argv[1]; o=json.load(open(f'{d}/cfg.bak')); n=json.load(open(f'{d}/cfg.json'))
for k in ('note','memo'):
    if k in o: n[k]=o[k]
n['skip_unmatched']=True
n['note']=n.get('note') or 'robots.txt にAIエージェント・全体の不許可なし（2026-12-25確認）。店舗ページは公式サイトの内部リンクから自動割当（スラッグ／番地）'
json.dump(n,open(f'{d}/cfg.json','w'),ensure_ascii=False,indent=1)
P
