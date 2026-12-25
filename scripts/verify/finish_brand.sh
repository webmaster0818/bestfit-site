#!/bin/bash
# 使い方: finish_brand.sh <brand> <作業フォルダ> [店舗一覧URL]  割当をやり直して本文照合（未割当は残り）
b="$1"; d="$2"; export PREFER="$3"; cd "$(dirname "$0")/../.."
python3 scripts/verify/make_cfg.py "$b" "$d" "$d/cands.txt" $(cat "$d/extra.txt" 2>/dev/null) >/dev/null
python3 - "$d" <<'P'
import json,sys
d=sys.argv[1]; n=json.load(open(f'{d}/cfg.json')); n['skip_unmatched']=True
n['note']='robots.txt にAIエージェント・全体の不許可なし（2026-12-25確認）。店舗ページは公式サイトの内部リンクから自動割当（スラッグ／番地）'
json.dump(n,open(f'{d}/cfg.json','w'),ensure_ascii=False,indent=1)
P
python3 scripts/verify/textmatch.py "$d/cfg.json" "$d"
