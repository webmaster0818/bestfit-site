#!/usr/bin/env python3
"""2026-12-21 16:00 遅れ挽回: 掲載ジムの料金を公式（12/21確認）に合わせる。
対象: SPACE GYM 全掲載店・マッスルジム富山・SENDAI PERSONAL GYM ROOTS・PopFit宇都宮・4SQUARE仙台萩野町。
記事HTML（エリア記事）と article-gyms.json の listed ブロックの両方を同じ規則で直す。引数 --write で書き込む。"""
import json, re, sys, glob
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = "2026年12月21日"
SPACE = {
 "入会金": f"22,000円（税込）→体験当日の入会で半額11,000円（都度払いコースは対象外）",
 "コース料金": f"月額定額制 月8回コース：70,400円（税込・キャンペーン価格。通常74,800円・最低契約期間4ヶ月）\n月4回コース：35,200円（税込・キャンペーン価格。通常37,400円・最低契約期間6ヶ月）\n※{D}に公式の店舗ページで確認",
 "体験料金": "3,300円（税込）→当日入会で無料",
 "営業時間": "9:00〜23:00（年中無休）",
 "コース内容": "55分／8回／1ヶ月",
}
CFG = {
 "SPACE GYM": SPACE,
 "マッスルジム 富山": {
  "入会金": "11,000円（別途、事務手数料3,300円）",
  "コース料金": f"パーソナルコース 月8回：33,600円（月4回19,000円・月12回48,000円）\n※{D}に公式の料金ページで確認。公式の表記は「税別価格」です",
 },
 "SENDAI PERSONAL GYM ROOTS": {
  "入会金": "12,000円→無料体験当日の入会で2,000円（税込）",
  "コース料金": f"パーソナルトレーニング（50分 8回）：35,200円（税込）\n（50分 4回）：18,800円（税込）\n6か月継続プラン 月8回：最初の2か月 月18,000円、3か月目以降 月35,200円（税込）\n※{D}に公式の料金ページで確認",
 },
 "PopFit": {
  "コース料金": f"パワフルプラン（通い放題）：月25,800円（税込）\nポッププラン（月4回）：月15,600円（税込）\n8回数券：28,800円（税込・有効期限4ヶ月）\n※{D}に公式サイトの料金表で確認",
  "コース内容": "1回45分／通い放題・月4回・回数券（8回・12回）",
  "営業時間": "8:00～22:00（予約・手続きの最終受付19:00）",
 },
 "4SQUARE": {
  "入会金": "11,000円→キャンペーン適用時は無料（別途、セキュリティ登録料5,500円もキャンペーン適用時は無料）",
  "コース料金": f"パーソナル1回：3,850円（税込）\nパーソナル5回パック：18,000円（税込・有効期限3ヶ月）\nパーソナル10回+1回パック：38,500円（税込・有効期限6ヶ月）\n月額 パーソナル4（月4回・24時間ジム利用込み）：19,800円（税込）\n月額 レギュラー（24時間ジムのみ）：6,600円（税込）\n※{D}に公式の店舗ページで確認",
 },
}
TEXT = [
 ("価格は、1時間6,500円というリーズナブルな設定。人気のペアトレーニングは、1時間4,000円でマンツーマンに匹敵する質の高い指導を受けることができます。",
  f"価格は、月額定額制・16回チケットとも1回8,800円（税込・キャンペーン価格。{D}に公式の店舗ページで確認）。人気のペアトレーニングは、1回6,050円〜4,950円（税込）でマンツーマンに匹敵する質の高い指導を受けることができます。"),
 ("https://www.4square.jp/branch/hagino\"", "https://www.4square.jp/branch/hagino/2027\""),
 (">https://www.4square.jp/branch/hagino<", ">https://www.4square.jp/branch/hagino/2027<"),
]
def fix(seg, conf, name):
    log = []
    for a, b in TEXT:
        n = seg.count(a)
        if n: seg = seg.replace(a, b); log.append(f"text×{n}:{a[:14]}")
    if conf is SPACE:
        for a, b in ((r"1時間6,500円[〜～]?", "1回8,800円（税込・月額定額制のキャンペーン価格）"), (r"1時間4,000円[〜～]?", "1回4,950円〜6,050円（税込）")):
            seg, n = re.subn(a, b, seg)
            if n: log.append(f"本文×{n}:{a}")
    for lab, new in conf.items():
        m = re.search(r'(>' + lab + r'</th><td[^>]*>)(.*?)(</td>)', seg, re.S)
        if not m: raise SystemExit(f"{name}: {lab} なし")
        seg = seg[:m.start(2)] + new + seg[m.end(2):]; log.append(f"{lab}[{m.group(2)[:50]!r}]")
    print("  ", name, "/".join(log)); return seg
W = "--write" in sys.argv
def key(s):
    for k in CFG:
        if re.search(r'】' + re.escape(k), s): return k
files = []
for p in sorted(glob.glob(str(ROOT / "data/article-html/articles__*.html"))):
    h = open(p, encoding="utf-8").read()
    if "__brand__" in p: continue
    hs = [m.start() for m in re.finditer(r'<h3', h)] + [len(h)]
    out = h[:hs[0]]; ch = False
    for a, b in zip(hs, hs[1:]):
        s = h[a:b]; m = re.match(r'<h3[^>]*id="([^"]*)"', s); k = m and "パーソナルジム" in m.group(1) and key(m.group(1))
        if k and "料金／コース内容／形式" in s:
            s = fix(s, CFG[k], Path(p).stem + " " + m.group(1)[:50]); ch = True
        elif k: print("!! 表なし", p, m.group(1))
        out += s
    if ch:
        files.append(Path(p).name)
        if W: open(p, "w", encoding="utf-8").write(out)
jp = ROOT / "data/article-gyms.json"; d = json.loads(jp.read_text())
for slug, v in d["listed"].items():
    k = next((k for k in CFG if v["name"].startswith(k)), None)
    if k: v["block"] = fix(v["block"], CFG[k], "listed/" + slug + " " + v["name"]); 
if W: jp.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
print(len(files), files)
