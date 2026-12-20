#!/usr/bin/env python3
"""2026-12-20 朝: BEYOND・GYM CUBE の旧料金を公式どおりに（12/19 宣言の既定案）。

BEYOND 公式 /price/（beyond-gym.com は 12/20 この機体から 403。Internet Archive 2026-12-16 保存版で確認）
  STANDARD 10 102,300円 / ACHIEVE 20 187,000円 / BEYOND 30 264,000円
  ライフプランニング16 290,400円 / ライフプランニング24 435,600円（税込）・入会金無料
  「北海道の店舗のみ一部料金形態が異なります」→ 北海道6店は触らない
  （北海道の料金表 /price/price-sapporo/ の最新保存版は 7/16 で CRASH COURSE 制。現行を確認できないため）。
GYM CUBE 公式 /price/ の画像 price/202606/price.webp（12/20 確認）
  月2回17,600円 / 月4回30,800円 / 月8回52,800円 / 月12回66,000円（各60分・税込）
  「短期集中2ヶ月プラン 176,000円」は公式に無い → 外す。
"""
import json, re, glob, collections

ROOT = '/Users/saburo.hasegawa/.openclaw/workspace/bestfit-site/'
NEW_BEYOND = {'STANDARD10': 102300, 'ACHIEVE20': 187000, 'BEYOND30': 264000,
              'ライフプランニング16/2ヶ月': 290400}
OLD_BEYOND = {'STANDARD10': 96800, 'ACHIEVE20': 176000, 'BEYOND30': 247500,
              'ライフプランニング16/2ヶ月': 281600}
cnt = collections.Counter()

# ---- stores.json（文字列置換で書式を保つ） ----
p = ROOT + 'data/stores.json'
raw = open(p, encoding='utf-8').read()
d = json.loads(raw)
hokkaido = set()
for k, v in d.items():
    if k.startswith('/gyms/beyond/') and str(v.get('_prefCode', '')).startswith('01'):
        hokkaido.add(k)

for k, v in d.items():
    if not k.startswith('/gyms/beyond/'):
        continue
    for pl in v.get('pricePlans', []):
        nm = pl.get('name')
        if nm not in OLD_BEYOND or pl.get('price') != OLD_BEYOND[nm]:
            continue
        if k in hokkaido:  # 北海道は料金体系が別・12/20 は公式を確認できず
            cnt['skip_hokkaido'] += 1
            continue
        pl['price'] = NEW_BEYOND[nm]
        v['updatedAt'] = '2026-12-20T00:00:00.000Z'
        cnt['beyond_plan'] += 1

# GYM CUBE: pricePlans を公式の月額4プランに
gc_new = [('月額2回プラン', 17600, '2'), ('月額4回プラン', 30800, '4'),
          ('月額8回プラン', 52800, '8'), ('月額12回プラン', 66000, '12')]
for k in ['/gyms/gymcube/gotanda', '/gyms/gymcube/omotesando', '/gyms/gymcube/roppongi']:
    plans = d[k]['pricePlans']
    base = plans[-1]
    new = []
    for i, (nm, pr, sc) in enumerate(gc_new):
        q = dict(base)
        q['id'] = '%s-gc%d' % (base['id'], i)
        q['name'] = nm; q['price'] = pr; q['sessionCount'] = sc; q['minutes'] = 60
        q['membershipFee'] = None
        q['note'] = '公式料金ページの料金表（2026年12月20日確認）'
        q['isRecommended'] = False
        new.append(q)
    d[k]['pricePlans'] = new
    d[k]['updatedAt'] = '2026-12-20T00:00:00.000Z'
    cnt['gymcube_store'] += 1
raw = json.dumps(d, ensure_ascii=False, indent=2)
open(p, 'w', encoding='utf-8').write(raw)

# ---- search-index.json（mp = 最安値） ----
d2 = json.loads(raw)
for sp in [ROOT + 'data/search-index.json', ROOT + 'public/data/search-index.json']:
    try:
        t = open(sp, encoding='utf-8').read()
    except FileNotFoundError:
        continue
    def fix_mp(m):
        path = m.group(1)
        if path in d2 and (path.startswith('/gyms/beyond/') or path.startswith('/gyms/gymcube/')):
            mp = min(pl['price'] for pl in d2[path]['pricePlans'] if pl.get('price'))
            cnt['mp_' + sp.split('/')[-3]] += 1
            return m.group(0)[:m.start(2) - m.start(0)] + str(mp)
        return m.group(0)
    t2 = re.sub(r'\{"p":"(/gyms/[^"]+)"[^{}]*?"mp":(\d+)', fix_mp, t)
    json.loads(t2)
    open(sp, 'w', encoding='utf-8').write(t2)

# ---- 記事（BEYOND 固有の表記だけ） ----
pairs = [('ライフプランニング16：281,600円', 'ライフプランニング16：290,400円'),
         ('ライフプランニングコース16：281,600円', 'ライフプランニングコース16：290,400円')]
for f in glob.glob(ROOT + 'data/article-html/*.html') + [ROOT + 'data/article-gyms.json']:
    t = open(f, encoding='utf-8').read(); o = t
    for a, b in pairs:
        t = t.replace(a, b)
    if t != o:
        cnt['article_file'] += 1
        cnt['article_repl'] += sum(o.count(a) for a, _ in pairs)
        open(f, 'w', encoding='utf-8').write(t)
print(dict(cnt), 'hokkaido:', sorted(hokkaido))

# ---- LIFEMAKE 本巣・各務原鵜沼：週1回継続プラン 39,400→39,600円 ----
# 公式 personalkoba2019.com/price/ 60分コース 月4回 39,600円（2026-12-20 確認・全店共通の料金ページ）
p = ROOT + 'data/stores.json'
d = json.load(open(p, encoding='utf-8'))
for k in ['/gyms/lifemake/motosu', '/gyms/lifemake/unumakakamigahara']:
    for pl in d[k]['pricePlans']:
        if pl['name'] == '週1回継続プラン' and pl['price'] == 39400:
            pl['price'] = 39600
            d[k]['updatedAt'] = '2026-12-20T00:00:00.000Z'
            cnt['lifemake'] += 1
open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2))
for sp in [ROOT + 'data/search-index.json', ROOT + 'public/data/search-index.json']:
    t = open(sp, encoding='utf-8').read()
    for k in ['/gyms/lifemake/motosu', '/gyms/lifemake/unumakakamigahara']:
        mp = min(pl['price'] for pl in d[k]['pricePlans'] if pl.get('price'))
        t = re.sub(r'(\{"p":"%s"[^{}]*?"mp":)\d+' % re.escape(k), lambda m: m.group(1) + str(mp), t)
    open(sp, 'w', encoding='utf-8').write(t)
print('lifemake', cnt['lifemake'])

# ---- concierge-stores.json の per（1回あたりの最安）を同期 ----
cp = ROOT + 'data/concierge-stores.json'
craw = open(cp, encoding='utf-8').read()
c = json.loads(craw)
ind = 1
assert json.dumps(c, ensure_ascii=False, indent=1) == craw
d = json.load(open(ROOT + 'data/stores.json', encoding='utf-8'))
for e in c:
    pth = e.get('path', '')
    if not (pth.startswith('/gyms/beyond/') or pth.startswith('/gyms/gymcube/') or pth in ('/gyms/lifemake/motosu', '/gyms/lifemake/unumakakamigahara')):
        continue
    if pth.startswith('/gyms/beyond/') and pth in hokkaido:
        continue
    v = d.get(pth)
    if not v or e.get('per') is None:
        continue
    pers = [pl['price'] / int(pl['sessionCount']) for pl in v['pricePlans']
            if pl.get('price') and str(pl.get('sessionCount') or '').isdigit() and int(pl['sessionCount']) > 0]
    if pers and round(min(pers)) != e['per']:
        e['per'] = round(min(pers)); cnt['concierge_per'] += 1
out = json.dumps(c, ensure_ascii=False, indent=ind) if ind else json.dumps(c, ensure_ascii=False)
open(cp, 'w', encoding='utf-8').write(out + ('\n' if craw.endswith('\n') else ''))
print('concierge_per', cnt['concierge_per'], 'indent', ind)
