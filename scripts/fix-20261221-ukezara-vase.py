# 0:00受け皿強化 2026-12-21：VASE 藤沢店の店舗ページを公式（2026-12-21確認）に合わせる
# 出典：公式藤沢店ページ personal-gym-vase.com/fujisawa・公式トップ personal-gym-vase.com/（料金表・注意事項・FAQ）
import json
D = '2026年12月21日確認'
SRC = f'公式サイト（personal-gym-vase.com/fujisawa・{D}）'
P = 'data/stores.json'
d = json.load(open(P))
s = d['/gyms/vase/fujisawa']

s['openingHours'] = '8:00〜22:00\n定休日：年中無休（年末年始を除く）'
s['access'] = 'JR藤沢駅（東海道線）南口から徒歩1分\n藤沢駅（江ノ島電鉄）から徒歩2分'
s['trialPlan1Price'] = '0'
s['trialPlan1TrainingTime'] = '40'
s['trialDiscountInfo'] = f'体験トレーニング・カウンセリングは無料です。体験当日に入会すると、通常20,000円（税込）の入会金が無料になります（{SRC}）。'
s['trialPlanSupplement'] = '体組成計で体脂肪率・筋肉量を測り、カウンセリングのあと40分程度の体験トレーニングを行います。ウェアとシューズは無料で借りられます。'

fixed = {'回数券5回': 45000, '回数券10回': 85000, '回数券15回': 120000}
for p in s['pricePlans']:
    n = p['name']
    if n in fixed:
        p['price'] = fixed[n]
        p['days'] = 180
    if n == '月額4回':
        p['note'] = ('月額制（月4回32,000円・月6回45,000円・月8回56,000円、いずれも税込・1回60分）は最低契約期間3ヶ月です。'
                     '有効期限は1ヶ月で、使わなかった回は翌月に繰り越せません。月額制の支払いは原則クレジットカードです。'
                     f'予約のキャンセル・変更は前日の営業終了時間までで、当日のキャンセル・変更は1回分の消化になります（{SRC}）。')
    if n == '回数券5回':
        p['note'] = ('回数券は5回45,000円（1回9,000円）・10回85,000円（1回8,500円）・15回120,000円（1回8,000円）、いずれも税込で、有効期限は6ヶ月です。'
                     f'入会金は20,000円（税込・体験当日の入会で無料）。シューズ・タオルの貸出と食事サポートは全プランに含まれます（{SRC}）。')

json.dump(d, open(P, 'w'), ensure_ascii=False, indent=2)
print('ok')
