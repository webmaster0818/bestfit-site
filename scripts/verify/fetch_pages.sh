#!/bin/bash
# 使い方: fetch_pages.sh <設定JSON> <保存先フォルダ>  （stores の URL と extra を1秒間隔で取得。取得済みは飛ばす）
cfg="$1"; out="$2"; mkdir -p "$out/pages"
python3 -c "import json,sys;c=json.load(open(sys.argv[1]));[print(u) for u in sorted(set([u for u in c['stores'].values() if u]+c.get('extra',[])))]" "$cfg" | while read u; do
  n=$(python3 -c "import re,sys;print(re.sub(r'[^A-Za-z0-9_-]','_',re.sub(r'^https?://','',sys.argv[1])))" "$u")
  [ -s "$out/pages/$n.html" ] || { curl -s -L -m 25 -A 'Mozilla/5.0' -o "$out/pages/$n.html" -w "%{http_code} $u\n" "$u"; sleep 1; }
done
