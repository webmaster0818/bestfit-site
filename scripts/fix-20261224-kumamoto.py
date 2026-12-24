"""2026-12-24 熊本のおすすめ記事：掲載店の料金を公式で確認して是正し、1回あたりの比較表を追加する。1回だけ実行する。"""
import json, re, html
F = 'data/article-html/articles__pref__kumamoto.html'
G = 'data/article-gyms.json'
t = open(F, encoding='utf-8').read()
g = json.load(open(G, encoding='utf-8'))

# 店名 -> (listed の key, {行名: 新しい値})
S = {
 'RITA-STYLE 上通り店': ('rita-style-3', {
   '入会金': '43,780円（税込）※6ヶ月集中コースは無料になるキャンペーンあり（2026年12月31日まで）',
   '体験料金': '3,980円→当日入会で無料'}),
 '24/7Workout 熊本店': (None, {
   '入会金': '無料',
   'コース料金': '固定プラン（月8回）：65,120円（税込）／（月4回）：33,440円（税込）'}),
 'プリッツジム 熊本店': ('gym-755fd788', {
   'コース料金': '月4回：14,300円（税込）\n月6回：18,900円（税込）\n月8回：24,000円（税込）'}),
 'WELLPORT': ('wellport', {
   'コース料金': '都度払い：7,700円\n4回チケット：29,700円\n10回チケット：69,300円',
   '体験料金': '2,980円', '営業時間': '9:00～20:00（日・祝定休）', 'コース内容': '60分／1回・4回・10回'}),
 'ZenNu WELLNESS DESIGN': ('zennu-wellness-design', {
   '入会金': '要問い合わせ',
   'コース料金': 'PREMIUM 8（月8回・12か月契約）：月額64,800円～（税込）\nADVANCE 4（月4回・12か月契約）：月額37,800円～（税込）\n回数券（1回）：9,000円（税込）'}),
 'Arzu 小峯店': ('arzu', {
   '入会金': '22,000円オフのキャンペーンあり（冬のキャンペーン）',
   'コース料金': '回数券 10回：66,000円（税込）\n20回：126,000円（税込）\n40回：224,000円（税込）',
   'コース内容': '10回・20回・30回・40回の回数券'}),
 'レッドジム': ('gym-35794fd3', {
   'コース料金': '公式サイトに記載なし（要問い合わせ）', '体験料金': '公式サイトに記載なし（要問い合わせ）',
   'コース内容': '要問い合わせ'}),
 'WILL': ('will', {
   'コース料金': '月4回：34,000円（税込）\n月8回：64,800円（税込）\n※1年契約は月4回 32,400円、月8回 61,600円', 'コース内容': '50分／月2・4・8・12回'}),
 'private gym VISTA': ('private-gym-vista', {
   '入会金': '22,000円→当日入会で無料',
   'コース料金': '月4回：28,000円～（税込）\n月8回：48,000円～（税込）\n通い放題：99,000円',
   'コース内容': '月4回・月8回・通い放題'}),
 'LEAF 上鍛冶屋町店': ('leaf', {'営業時間': '10:00～22:00（月曜定休）'}),
 'コランダム': ('gym-8b4cd1ab', {
   '入会金': '無料', 'コース料金': '月4枚：25,200円\n月8枚：49,600円\n1枚のみ：6,650円', 'コース内容': '30分／月4枚または月8枚（月会費制）'}),
 'MY-GYM 九品寺店': ('my-gym', {
   'コース料金': '通い放題プラン：最初の3か月は月額19,800円、4か月目以降は月額33,000円（税込）\n月8回：31,680円（税込）',
   'コース内容': '30分／通い放題は1日1回まで', '熊本市内の他店舗': '水前寺店／出水はません店'}),
 'FIGHT CLUB 熊本下通店': ('fight-club-2', {
   'コース料金': '月6回・60分の特別料金（適用条件あり）：女性34,800円／男性40,800円（税込）\n通常料金：女性45,600円／男性55,800円（税込）',
   '体験料金': '2,200円→入会で無料（2名以上の体験は1名5,500円）'}),
}
def rows(b, name, d):
    for k, v in d.items():
        r = re.compile(r'(>' + re.escape(k) + r'</th><td[^>]*>)(.*?)(</td>)', re.S)
        assert len(r.findall(b)) == 1, (name, k, len(r.findall(b)))
        b = r.sub(lambda m: m.group(1) + html.escape(v, quote=False) + m.group(3), b)
    return b
# 紹介文のうち、現在の公式サイトと食い違う記述だけを直す
TEXT = {
 'プリッツジム 熊本店': [('1回2,800円という圧倒的な低価格が嬉しい、', '1回3,000円から通える、'), ('九品寺交差点駅、水道町駅から徒歩10分', '水道町駅から徒歩約10分')],
}
def apply(b, name):
    b = rows(b, name, S[name][1])
    for a, c in TEXT.get(name, []):
        assert b.count(a) == 1, (name, a, b.count(a)); b = b.replace(a, c)
    return b

H = [(m.start(), html.unescape(re.sub('<[^>]+>', '', m.group(0)))) for m in re.finditer(r'<h3[^>]*>.*?</h3>', t, re.S)]
done = []
for i in range(len(H) - 1, -1, -1):
    n = re.search(r'】(.+?) / パーソナルジム', H[i][1])
    if not n or n.group(1) not in S: continue
    s = H[i][0]; e = H[i + 1][0]
    t = t[:s] + apply(t[s:e], n.group(1)) + t[e:]; done.append(n.group(1))
assert len(done) == len(S), set(S) - set(done)
for name, (k, d) in S.items():
    if k and k in g['listed']:
        assert g['listed'][k]['name'] == name, (k, name); g['listed'][k]['block'] = apply(g['listed'][k]['block'], name); print('listed', k)
    else: print('listed なし', name)

# 1回あたりの比較（公式の金額を回数で割る）
P = [('プリッツジム 熊本店', '月8回（女性専用・最大3名）', 24000, 8, 50), ('Arzu 小峯店', '10回券（女性専用）', 66000, 10, None),
 ('LAMUA 水前寺・大江店', '月8回（セミパーソナル・女性限定）', 19800, 8, 30), ('LAMUA 水前寺・大江店', '月8回（マンツーマン）', 31680, 8, 30),
 ('MY-GYM 九品寺店', '月8回', 31680, 8, 30), ('NaGu', '8回', 44000, 8, 60), ('エクサライズ 東京塚町店', '8回コース', 44800, 8, 60),
 ('FIGHT CLUB 熊本下通店', '月6回（女性・特別料金）', 34800, 6, 60), ('FIGHT CLUB 熊本下通店', '月6回（男性・特別料金）', 40800, 6, 60),
 ('VISTA', '月8回', 48000, 8, None), ('T-Lab', '45分コース8回', 48000, 8, 45), ('コランダム', '月8枚（女性専用）', 49600, 8, 30),
 ('WELLPORT', '10回チケット', 69300, 10, 60), ('LEAF 上鍛冶屋町店', '集中コース16回', 123200, 16, 60), ('WILL', '月8回', 64800, 8, 50),
 ('ZenNu WELLNESS DESIGN', '月8回（12か月契約・セルフ利用込み）', 64800, 8, None), ('24/7Workout 熊本店', '固定プラン月8回', 65120, 8, 50),
 ('JOY BODY', '2ヶ月コース16回', 150000, 16, 70), ('LuX', 'ダイエットコース16回', 184800, 16, 50),
 ('RITA-STYLE 上通り店', '2ヶ月集中コース16回', 215600, 16, 60), ('BEYOND 熊本店', 'ライフプランニング16', 290400, 16, 50), ('RIZAP 熊本店', '全16回・2か月', 327800, 16, 50)]
def yen(x): return f'{int(x + 0.5):,}円'
P.sort(key=lambda r: r[2] / r[3])
body = ''.join('<tr>' + ''.join(f'<td class="best-fit-table-cell">{c}</td>' for c in
   (n, pl, f'{y:,}円', yen(y / k), f'{m}分' if m else '記載なし', yen(y / k / m * 60) if m else '－')) + '</tr>' for n, pl, y, k, m in P)
head = ''.join(f'<th class="best-fit-table-header">{x}</th>' for x in ('ジム', 'プラン', '料金', '1回あたり', '1回の時間', '60分換算'))
tbl = '<div data-orizm-block-type="RowHeaderTable"><div style="overflow-x:auto;width:100%;min-width:0"><table style="width:100%;min-width:720px"><tbody><tr>' + head + '</tr>' + body + '</tbody></table></div></div>'
def p(s): return '<div data-orizm-block-type="Text"><div class="ui-text-[14px] ui-leading-[1.8] ui-tracking-[0.08em] ui-text-[#333333] ui-whitespace-pre-line [overflow-wrap:anywhere]"><p style="text-align: left">' + s + '</p></div></div>'
hid = 'パーソナルジムを熊本で安い料金で選ぶなら'
i = t.index(f'<h2 id="{hid}"'); e = t.index('</h2></div>', i) + len('</h2></div>')
lead = p('当サイトで掲載店の料金を回数で割って比べたところ、1回あたりの金額が最も低いのは<strong>LAMUA 水前寺・大江店のセミパーソナル（30分・2,475円）</strong>、次いで<strong>プリッツジム 熊本店のセミパーソナル（50分・3,000円）</strong>でした。1回の時間が違うため、60分あたりに換算するとプリッツジムが3,600円で最も低くなります。マンツーマンで60分換算が低いのは、NaGu（5,500円）、エクサライズ（5,600円）、FIGHT CLUBの女性向け特別料金（5,800円）の順です。')
note = p('※料金は、各ジムの公式サイトで2026年12月24日に確認した金額をもとに当サイトで計算しました（BEYONDは2026年12月19日に確認）。入会金と体験料は含みません。食事指導の有無など、料金に含まれる内容はジムによって異なります。FIGHT CLUBの特別料金には適用条件があります。レッドジムは、公式サイトに料金の記載がないため表に含めていません。')
t = t[:e] + lead + tbl + note + t[e:]

def one(a, b):
    global t
    assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
one('更新日：<time dateTime="2026-07-07">2026.07.07</time>', '更新日：<time dateTime="2026-12-24">2026.12.24</time>')
one('※2026年1月現在の情報に基づいて作成しています。', '※料金・体験・営業時間は、2026年12月24日に各ジムの公式サイトで確認しました（公式サイトに記載がない項目と、BEYOND・レッドジムの情報を除きます）。')
open(F, 'w', encoding='utf-8').write(t)
open(G, 'w', encoding='utf-8').write(json.dumps(g, ensure_ascii=False, separators=(',', ':')))
L = open('data/article-lastmod.json', encoding='utf-8').read(); a = '"/articles/pref/kumamoto": "2026-12-20"'; assert L.count(a) == 1
open('data/article-lastmod.json', 'w', encoding='utf-8').write(L.replace(a, a.replace('12-20', '12-24')))
for r in P: print(r[0], r[1], yen(r[2] / r[3]), yen(r[2] / r[3] / r[4] * 60) if r[4] else '-')
