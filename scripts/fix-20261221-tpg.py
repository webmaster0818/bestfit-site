# 12:00成長 2026-12-21：THE PERSONAL GYM ブランド記事。1回あたり金額の誤り（税抜額を税込と表示）を是正し、公式「お客様の声」120件の内訳を追加
# 出典：公式 the-personal-gym.com/price/・トップFAQ・/review/ 1〜10ページ・/studio/（いずれも 2026-12-21）
import json
P = 'data/article-html/articles__brand__the-personal-gym.html'
s = open(P, encoding='utf-8').read()
for a, b in (
    ('17,600円（8,000円/1回）', '17,600円（8,800円/1回）'),
    ('33,000円（7,500円/1回）', '33,000円（8,250円/1回）'),
    ('47,850円（7,250円/1回）', '47,850円（7,975円/1回）'),
    ('61,600円（7,000円/1回）', '61,600円（7,700円/1回）'),
    ('https://the-personal-gym.com/price/（2026年11月20日確認）', 'https://the-personal-gym.com/price/（2026年12月21日確認）'),
):
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)
open(P, 'w', encoding='utf-8').write(s)

P = 'data/brand-supplements.json'
d = json.load(open(P, encoding='utf-8'))
t = json.loads(json.dumps(d['the-personal-gym'], ensure_ascii=False).replace('2026年12月11日', '2026年12月21日'))
t['sections'].append({
    'title': '公式「お客様の声」120件のコース内訳(当サイト集計)',
    'items': [
        '公式サイトの「お客様の声」は242ページ・約2,900件あります。このうち新しい順に<strong>120件(34店舗分)</strong>を、投稿に書かれた利用コースで分類しました',
        '<strong>ボディメイクコンサルコース(食事指導付き)が61件</strong>、<strong>回数券が33件</strong>、<strong>月額コースが12件</strong>、コースの記載なしが14件です。約半数が食事指導付きのコースを利用しています',
        'ボディメイクコンサルコース61件の期間は、3ヶ月が25件、6ヶ月が25件、12ヶ月が6件、2ヶ月が5件です。料金の比較では最短の2ヶ月だけでなく、<strong>3ヶ月408,000円・6ヶ月720,000円</strong>の総額も確認しておくと、実際の利用に近い見積もりになります',
        '公式サイトに掲載された声のため、不満の内容は含まれにくい点にご注意ください。低評価の内容は、本文のGoogleマップの口コミ分析とあわせてご確認ください(出典：THE PERSONAL GYM公式「お客様の声」1〜10ページ・2026年12月21日確認)',
    ],
})
t['faqs'] += [
    {'q': 'THE PERSONAL GYMの料金は高いですか？', 'a': '1回あたりで比べると、月額コースは7,700円(月8回)〜8,800円(月2回)、回数券は7,150円(40回券)〜8,800円(10回券)、食事指導付きのボディメイクコンサルコースは15,000円(6ヶ月48回)〜17,600円(2ヶ月16回)です(税込・2026年12月21日公式確認をもとに当サイト算出)。食事指導の有無で1回あたりの金額が約2倍変わるため、必要なサービスから選ぶと費用を抑えやすくなります。'},
    {'q': 'THE PERSONAL GYMは何店舗ありますか？', 'a': '公式サイトの店舗一覧に掲載されているのは63店舗です(2026年12月21日確認)。東京都を中心に、仙台・金沢・名古屋・大阪・広島・福岡・沖縄などにもあります。'},
]
d['the-personal-gym'] = t
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

P = 'data/brand-price.json'
raw = open(P, encoding='utf-8').read()
b = json.loads(raw)['the-personal-gym']
i = raw.index('"the-personal-gym"'); j = raw.index('2026年12月11日 公式確認', i)
assert j - i < 500
raw = raw[:j] + '2026年12月21日 公式確認' + raw[j + len('2026年12月11日 公式確認'):]
open(P, 'w', encoding='utf-8').write(raw)

P = 'data/article-lastmod.json'
raw = open(P, encoding='utf-8').read(); a = '"/articles/brand/the-personal-gym": "2026-12-11"'
assert raw.count(a) == 1
open(P, 'w', encoding='utf-8').write(raw.replace(a, a.replace('12-11', '12-21')))
