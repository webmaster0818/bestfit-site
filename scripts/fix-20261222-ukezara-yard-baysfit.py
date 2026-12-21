# 0:00受け皿強化 2026-12-22：YARD の受け皿記事と Secret Bay's FIT 横浜みなとみらい店を公式（2026-12-22確認）に合わせる
# 出典：yard-yp.com の /menu/ /terms/（2026年9月4日更新版）/admission-guide/ /information/ /studio/kitasenju/・exp-ds.com の / /menu/ /faq/ /trial/ /features/
import json, re
D = '2026年12月22日'

def sub(t, a, b):
    assert t.count(a) == 1, (a[:60], t.count(a))
    return t.replace(a, b)

# ---------- YARD ----------
P = 'data/article-html/articles__brand__yard.html'
t = open(P).read()
n = t.count('2026年12月11日')
t = t.replace('2026年12月11日', D)
TERMS = '<a href="https://yard-yp.com/terms/" target="_blank" rel="nofollow noopener">YARD公式 ご利用規約</a>'
t = sub(t, '<li><strong>退会・休会は前月5日までに来店して手続き</strong>（電話・メール不可）。休会は最長3か月です</li>',
 '<li><strong>月会費コースの契約継続期間は原則6か月以上</strong>（ペア割・乗り換え割などのキャンペーンで契約した場合は8か月以上）と規約に定められています</li>'
 '<li><strong>退会・休会は前月5日までに来店して手続き</strong>（電話・メール不可）。休会は月1,100円で最長3か月です</li>')
t = sub(t, '体験料は公式内で「0円」と「3,300円」の2通りの表示があります</li></ul></div></div>',
 '体験料は通常3,300円で、12月28日までのキャンペーンでは0円と案内されています</li></ul></div></div>')
t = sub(t, '料金ページに税込・税抜の表記はありません。公式トップには「ペア割＆乗り換えキャンペーン」の案内がありますが、条件と期間は申し込み前に公式サイトでご確認ください。</p>',
 '料金ページの表には税込・税抜の表記がありませんが、公式のキャンペーン画像には「料金は全て税込表示です」と記載されています。</p>')
t = sub(t, 'キャンペーンが適用される場合は金額が変わります。</p>',
 'キャンペーンが適用される場合は金額が変わります。</p>\n'
 '<h3>契約継続期間（原則6か月）まで通った場合の総額（当サイト計算）</h3>\n'
 '<table><thead><tr><th>コース</th><th>通常（6か月）</th><th>12月限定キャンペーン（6か月）</th><th>ペア割・乗り換え（8か月）</th></tr></thead><tbody>'
 '<tr><td>月4回コース</td><td>69,080円</td><td>64,240円</td><td>58,080円</td></tr>'
 '<tr><td>月8回コース</td><td>94,160円</td><td>87,230円</td><td>83,160円</td></tr>'
 '<tr><td>MASTERコース</td><td>121,880円</td><td>112,640円</td><td>110,880円</td></tr></tbody></table>\n'
 '<p>通常は「入会金・登録料11,000円＋月会費6か月分」、12月限定キャンペーンは初月会費を半額、ペア割・乗り換えは入会金・登録料と最初の2か月分の月会費を0円として、8か月目までの月会費を足し上げています。途中でコースを変更しない場合の目安で、レンタルなどの費用は含みません。</p>\n'
 f'<h3>実施中のキャンペーン（{D}確認）</h3>\n'
 '<table><thead><tr><th>キャンペーン</th><th>内容</th><th>主な条件</th></tr></thead><tbody>'
 '<tr><td>12月限定キャンペーン</td><td>体験料0円、初月会費が半額（最大9,240円の割引）</td><td>12月1日〜12月28日。体験当日の入会、6か月の継続、各スタジオ先着30名</td></tr>'
 '<tr><td>ペア割キャンペーン</td><td>入会金・登録料・初月会費・2か月目会費・体験料が0円（最大47,960円の割引）</td><td>2名以上で同時に体験し、全員が当日に月会員で入会。8か月の継続、各店毎月先着5組、併用不可</td></tr>'
 '<tr><td>乗り換えキャンペーン</td><td>入会金・登録料・初月会費・2か月目会費・体験料が0円（最大47,960円の割引）</td><td>月会費制の習い事に通っている方が対象（在籍元の会員証の画像を提示）。体験当日の入会と当月スタート、8か月の継続、各店毎月先着5名、併用不可</td></tr></tbody></table>\n'
 f'<p>出典：<a href="https://yard-yp.com/studio/kitasenju/" target="_blank" rel="nofollow noopener">YARD公式 北千住スタジオ</a>・<a href="https://yard-yp.com/menu/" target="_blank" rel="nofollow noopener">料金</a>のキャンペーン画像、{TERMS}（{D}確認）。契約継続期間内に解約するとキャンペーン特典は適用されず、無料になった入会金・登録料・月会費などを支払う必要があると規約に記載されています。ペア割・乗り換えなどの場合、期間中は利用回数の少ないコースへの変更もできません。</p>')
t = sub(t, '20代女性4件・30代女性', '20代女性3件・30代女性')
t = sub(t, '<li>件数と評点を当サイトで確認できる第三者の口コミ集計は見つからなかったため、★や傾向の要約は掲載していません</li>',
 '<li>公式のスタジオページには「Google口コミ数2,500件突破・Google口コミ4.9（自社調べ）」と表示されています。全スタジオの合計とみられますが、集計の時点と対象は記載がなく、当サイトでは件数と評点を確認できていません</li>'
 '<li>第三者の紹介記事では、Googleマップの口コミとして、良い点に「講師やスタッフが親切」「レッスンの種類が多い」、気になる点に「平日の夜に参加できる時間帯が少ない」「早めに予約しないと満席になる」「初めてには指導の難易度が高いと感じた」が引用されています（<a href="https://pilatesguy.blog/yard/" target="_blank" rel="nofollow noopener">ピラティスと僕</a>・2026年12月16日の記事）。引用された一部の声であり、全体の傾向を示すものではありません</li>')
t = sub(t, '<li>体験料は、料金ページでは「無料で1回体験（0円）」、入会案内ページでは「体験チケット3,300円（購入から3か月有効）」と、公式内で表示が異なります</li>',
 '<li>体験料は、料金ページでは「無料で1回体験（0円）」、入会案内ページでは「体験チケット3,300円（購入から3か月有効）」と表示が異なります。12月のキャンペーン画像では、特典の適用は「体験当日入会時のみ」とされているため、当日に入会しない場合の体験料は予約の際にご確認ください</li>'
 '<li>予約のキャンセルはレッスン開始の1時間前まで（エアフローヨガと一部の担当講師のレッスンは24時間前まで）です。期限を過ぎると1回分の消化になります</li>'
 '<li>まとめて予約できる本数は月4回コースが4本、月8回コースが8本、MASTERコースが30本までです。1日に受けられるのは月4回・8回コースが2本、MASTERコースが3本までです</li>')
t = sub(t, '<h2>YARDの退会・休会・コース変更</h2>\n<ul>',
 '<h2>YARDの退会・休会・コース変更</h2>\n<ul><li><strong>契約継続期間</strong>：月会費コースは原則6か月以上、ペア割・乗り換え割・紹介割・新店舗OPENキャンペーンで契約した場合は原則8か月以上です</li>')
t = sub(t, '<li><strong>休会</strong>：最長3か月まで申請でき、', '<li><strong>休会</strong>：病気・怪我・出張などやむを得ない場合に、月1,100円（税込）で最長3か月まで申請できます。休会中も追加レッスンチケット（1回2,420円）で受講できます。')
t = sub(t, '<li><strong>返金</strong>：公式のよくある質問・料金ページに返金の規定の記載は見当たりませんでした。詳細は利用規約で確認するよう特定商取引法に基づく表記に記載されています</li></ul>',
 '<li><strong>返金</strong>：月会費・入会金・登録料・各種チケットは、支払い後は参加の有無や回数にかかわらず払い戻しできないと規約に記載されています</li>'
 '<li><strong>チケット会員への変更</strong>：月会費のペースで通うのが難しくなった場合は、チケットを購入してチケット会員に変更できます。この場合、入会金・登録料は再度かかりません（一度退会して再入会する場合は必要です）</li>'
 '<li><strong>妊娠した場合</strong>：マタニティレッスンのみの参加になります。支払い済みの月会費は、出産後の復帰時に充当できます</li></ul>\n'
 '<p>受付方法は、2027年1月4日から会員証に代わってQRコードを使ったチェックインに変わります（<a href="https://yard-yp.com/information/" target="_blank" rel="nofollow noopener">公式のお知らせ</a>・2026年11月30日公開）。</p>')
t = sub(t, '<p>出典：<a href="https://yard-yp.com/faq/"', f'<p>出典：{TERMS}（2026年9月4日更新版）・<a href="https://yard-yp.com/faq/"')
t = sub(t, '<br>・スタジオのない地域（関東の4都県と熊本以外）にお住まいの方', '<br>・スタジオのない地域（関東の4都県と熊本以外）にお住まいの方<br>・6か月未満の短い期間だけ通いたい方（YARDではドロップインの回数券が候補になります）')
# スマホ幅：4列の表は横スクロールにする
open(P, 'w').write(t)

P = 'data/brand-supplements.json'
raw = open(P).read(); d = json.loads(raw)
def find(o):
    if isinstance(o, dict):
        if 'yard' in o: return o['yard']
        for v in o.values():
            r = find(v)
            if r: return r
y = find(d); y['surveyedAt'] = D
for f in y['faqs']:
    if f['q'].startswith('YARD（ヤード）の口コミ'):
        f['a'] = f['a'].replace('2026年12月11日', D)
    if f['q'] == '体験レッスンは無料ですか？':
        f['a'] = '通常の体験チケットは3,300円（購入から3か月有効）です。2026年12月1日〜12月28日のキャンペーンでは体験料0円と案内されており、キャンペーン画像には「体験当日入会時のみ特典適用」「6か月の継続条件」と記載されています。料金ページでは条件の記載なしに「0円」と表示されているため、当日に入会しない場合の金額は予約の際にご確認ください。'
    if f['q'].startswith('YARDの料金'):
        f['a'] = f['a'].replace('（料金ページに税込・税抜の表記はありません）', '')
    if f['q'].startswith('退会・休会'):
        f['a'] = f['a'].replace('休会は最長3か月で、', '休会は月1,100円で最長3か月まで申請でき、')
y['faqs'].insert(2, {'q': '最低でも何か月通う必要がありますか？', 'a': f'公式のご利用規約（2026年9月4日更新版・{D}確認）では、月会費コースの契約継続期間は原則6か月以上、ペア割・乗り換え割などのキャンペーンで契約した場合は原則8か月以上とされています。期間内に解約すると、無料になった入会金・登録料・月会費などを支払う必要があります。短い期間だけ通いたい場合は、1回4,070円・4回14,960円・10回33,000円のドロップインの回数券があります。'})
y['faqs'].insert(3, {'q': '途中でやめた場合、月会費は返金されますか？', 'a': 'ご利用規約では、月会費・入会金・登録料・各種チケットは、支払い後は参加の有無や回数にかかわらず払い戻しできないと記載されています。通うペースを落としたい場合は、チケット会員への変更（チケットの購入が条件）も案内されています。'})
ind = 2 if raw.startswith('{\n  "') else (1 if raw.startswith('{\n "') else None)
open(P, 'w').write(json.dumps(d, ensure_ascii=False, indent=ind) + ('\n' if raw.endswith('\n') else ''))

for P, a, b in [('data/article-lastmod.json', '"/articles/brand/yard": "2026-12-11"', '"/articles/brand/yard": "2026-12-22"'),
                ('app/articles/[type]/[slug]/page.tsx', '"/articles/brand/yard": "2026-12-11"', '"/articles/brand/yard": "2026-12-22"')]:
    x = open(P).read(); open(P, 'w').write(sub(x, a, b))

# ---------- Secret Bay's FIT 横浜みなとみらい店 ----------
P = 'data/stores.json'
d = json.load(open(P)); K = '/gyms/baysfit/yokohama'; s = d[K]
SRC = f'公式サイト（exp-ds.com・{D}確認）'
s['openingHours'] = '7:00〜23:00（最終受付21:30）\n定休日：不定休'
s['trialPlan1Price'] = '5000'
s['trialPlanSupplement'] = '体験トレーニングは5,000円（税込）で、当日に入会すると5,000円がキャッシュバックされます。カウンセリングだけの利用は無料です。所要時間は約1時間です。'
s['minPlanLabel'] = '最安プラン（トライアウト4回・入会時限定）'
F = 'hSvoqkFkXCCDRqDt'  # 「入会金不要」：公式の入会金は30,000円のため外す
s['features'] = [f for f in s['features'] if f['id'] != F]
s['tags'] = [x for x in s['tags'] if x['key'] != '003']
s['_tagKeys'] = [x for x in s['_tagKeys'] if x != '003']
note = {
 'トレーニングコース': f'・1回あたり10,313円（当サイト計算）。有効期限は6ヶ月です。\n・入会金は30,000円です。カウンセリングは無料、体験トレーニングは5,000円（税込）で、当日に入会すると5,000円がキャッシュバックされます。\n・クレジットカード・PayPayのほか、分割払いにも対応しています。{SRC}',
 'コンディショニングコース': f'・1回あたり12,375円（当サイト計算）。ペアストレッチは単体でも利用でき、30分4,000円・60分8,000円・90分11,000円（税込）、10回セットは30分35,000円〜です。{SRC}',
 'ボディメイクコース': f'・1回あたり12,813円（当サイト計算）。食事の報告に対してトレーナーが助言し、糖質制限などの極端な指導は行わないと案内されています。{SRC}',
}
for p in s['pricePlans']:
    assert p['name'] in note
    p['note'] = p['note'] + '\n' + note[p['name']]
base = dict(s['pricePlans'][0])
base.update(id='baysfit-tryout-20261222', name='トライアウトコース（入会時限定）', price=44000, sessionCount='4', days=None,
            note=f'・入会時だけ選べる4回のコースです。1回あたり11,000円（当サイト計算）で、別に入会金30,000円がかかります。{SRC}')
s['pricePlans'].insert(0, base)
open(P, 'w').write(json.dumps(d, ensure_ascii=False, indent=2))
for f in ['data/search-index.json', 'public/data/search-index.json']:
    x = open(f).read()
    m = re.search(r'\{"p":\s*"/gyms/baysfit/yokohama".*?"mp":\s*165000', x, re.S); assert m
    o = m.group(0); nn = o.replace('165000', '44000'); nn2 = re.sub(r'"' + F + r'",\s*', '', nn); assert nn2 != nn
    open(f, 'w').write(x.replace(o, nn2))

# ---------- 横浜の記事の比較表（当サイト作成の表のみ。掲載ジム欄は触らない） ----------
P = 'data/article-html/articles__city__yokohama.html'
x = open(P).read()
open(P, 'w').write(sub(x, '>30,000円→0円</td>', '>30,000円</td>'))
print('ok', n)
