# 0:00受け皿強化 2026-12-20：G-Prime・Lino U・RACINE・more fit の店舗ページを公式（2026-12-20確認）に合わせる
import json, re
D = '2026年12月20日確認'
d = json.load(open('data/stores.json'))

# --- G-Prime 札幌 ---
s = d['/gyms/gprime/sapporo']
SRC_PLAN = f'公式プランページ（g-prime.jp/plan・{D}）'
SRC_BLOG = f'公式ブログ「当ジムのプラン紹介」（g-prime.jp/2825・{D}）'
s['openingHours'] = '平日 9:00〜22:00\n土日祝 9:00〜19:00\n定休日：不定休'
s['access'] = '中島公園駅（南北線）から徒歩4分\n豊水すすきの駅（東豊線）から徒歩5分\nすすきの駅（南北線）から徒歩7分'
s['trialPlan1TrainingTime'] = '15'
s['trialDiscountInfo'] = f'無料カウンセリングと約15分の体験トレーニングは無料です。60分の体験トレーニング（1回限り）は5,500円（税込）です（{SRC_PLAN}）。'
s['trialPlanSupplement'] = '30分のカウンセリング＋約15分の体験トレーニング（無料）を受けることができます。60分の体験トレーニングを希望する場合は5,500円（税込・1回限り）です。'
plans = s['pricePlans']
for p in plans:
    if p['name'] == '回数券プラン' and p['price'] == 50600:
        p['name'] = '継続用回数券 8回（コース修了者向け）'
        p['note'] = ('コース修了後の継続用の回数券です（Getfit の店舗ページ〔2026年11月25日更新〕では「上記プラン終了の方限定」の継続プランとして掲載）。'
                     f'公式サイトに金額の記載はありません。新規の方の回数券は公式で8回72,200円〜です（{SRC_BLOG}）。')
    elif p['membershipFee'] == 38500:
        p['note'] = (p.get('note') or '') + ('' if not p.get('note') else '\n') + f'回数は「16回＋1回」など公式の表記どおり。料金は{SRC_PLAN}と一致。'
new = [
    ('サブスク月額プラン ライト（月4回）', 30000, '4', 60, 30, '月額30,000円〜（60分・75分・90分から選択。時間により料金が変わります）。未消化1回分まで翌月に繰り越し可。プラン変更・解約は前月20日までに連絡が必要です。'),
    ('サブスク月額プラン スタンダード（月6回）', 43500, '6', 60, 30, '月額43,500円〜（60分・75分・90分から選択）。未消化1回分まで翌月に繰り越し可。'),
    ('サブスク月額プラン プレミアム（月8回）', 56000, '8', 60, 30, '月額56,000円〜（60分・75分・90分から選択）。未消化1回分まで翌月に繰り越し可。'),
    ('回数券プラン 8回', 72200, '8', 60, 180, '8回72,200円〜（5％OFF・有効期限6ヶ月・60分・75分・90分から選択）。1回の都度払いは9,500円〜、16回136,800円〜（有効期限9ヶ月）、32回258,400円〜（有効期限12ヶ月）。'),
]
for i, (nm, pr, sc, mi, dy, nt) in enumerate(new):
    if any(p['name'] == nm for p in plans):
        continue
    plans.append({"id": f"gp1220plan{i}", "name": nm, "membershipFee": None, "price": pr, "sessionCount": sc,
                  "numberOfTimes": None, "minutes": mi, "days": dy, "note": nt + f'入会金の要否は公式に記載がありません（{SRC_BLOG}）。', "isRecommended": False})

# --- Lino U 江坂 ---
s = d['/gyms/linou/esaka']
SRC = f'公式サイト（linou.jp・{D}）'
s['access'] = '江坂駅（大阪メトロ御堂筋線）8番出口から徒歩3分'
s['trialPlan1Price'] = '3300'
s['trialDiscountInfo'] = f'体験トレーニングは通常3,300円、当日入会の方は0円です。入会金も通常33,000円が0円になります（公式トップの「今月末までのキャンペーン」・{SRC}）。'
s['trialPlanSupplement'] = '無料カウンセリングではジムの案内・システムの説明と体組成計の測定を行い、プログラムを提案します。体験トレーニングは通常3,300円（当日入会の方は0円）です。'
for p in s['pricePlans']:
    if '公式サイトにコース料金の記載はありません' not in (p.get('note') or ''):
        p['note'] = (p.get('note') or '') + f'\n※公式サイトにコース料金の記載はありません（公式の表示は「1回あたり9,000円〜」・入会金は通常33,000円でキャンペーン中0円。{SRC}）。'

# --- RACINE 四条烏丸 ---
s = d['/gyms/racine/shijokarasuma']
SRC = f'公式料金ページ（beautywellness-racine.com/price/・{D}）'
s['openingHours'] = '8:00〜22:00（平日・土日祝も営業）\n定休日：不定休（年末年始など）'
s['access'] = '烏丸駅（阪急京都線）・四条駅（地下鉄烏丸線）22番出口から徒歩約3分'
s['trialPlan1TrainingTime'] = '20'
s['trialPlan1CounselingTime'] = '70'
s['trialPlan2CounselingTime'] = '75'
s['trialDiscountInfo'] = f'期間限定キャンペーンで体験トレーニング5,500円（税込）が0円です（{SRC}）。'
s['trialPlanSupplement'] = '体験トレーニング：カウンセリング70分＋トレーニング20分（計90分・ウェアとシューズの貸出あり）。カウンセリングのみの場合は75分です。'
s['minPlanLabel'] = '最安プラン（月2回通い放題・月額）'
CP = f'期間限定キャンペーン：入会金無料、条件（当日入会・60歳以上・トレーニングのみ・医療従事者・12〜17時の利用・トレーナー指名なし）に1つ該当するごとにトレーニング料金5％OFF（最大25％OFF）。振込払いでトレーニング＋1回。初めて入会する方は初回トレーニングから10日以内の全額返金保証あり（条件あり）。{SRC}'
for p in s['pricePlans']:
    n = p['name']
    if n.startswith('スタンダードプラン'):
        if n.startswith('スタンダードプラン8回'):
            p['days'] = 60
            extra = '最大割引時の総額は82,500円（入会金無料・25％OFF）。'
        elif n.startswith('スタンダードプラン20回'):
            extra = '最大割引時の総額は196,625円。'
        else:
            extra = '最大割引時の総額は330,000円。'
        if 'キャンペーン' not in (p.get('note') or ''):
            p['note'] = (p.get('note') or '') + '\n・有効期間は8回2ヵ月／20回5ヵ月／32回8ヵ月。' + extra + '\n' + CP
    elif n == '月2回通い放題プラン':
        p['note'] = p['note'].replace('30日間全額返金保証', '10日間全額返金保証')
        if '初月' not in p['note']:
            p['note'] += f'\n・月額19,800円（初月は入会金込み39,050円の表示。入会金19,250円はキャンペーンでOFF）。{SRC}'
    elif n == '生活習慣改善30日プログラム':
        if '10日間' not in (p.get('note') or ''):
            p['note'] += f'\n・10日間全額返金保証の対象外です。初月料金は入会金込み68,750円の表示（入会金19,250円はキャンペーンでOFF）。{SRC}'
    elif n == '延長4回コース':
        if '公式' not in (p.get('note') or ''):
            p['note'] += f'\n※延長コースは継続の方向け。公式料金ページに金額の記載はありません（{SRC}）。'

# --- more fit 練馬 ---
s = d['/gyms/morefit/nerima']
SRC = f'公式料金ページ（morefit.jp/nerima/price/・{D}）'
s['openingHours'] = '平日 9:00〜22:30（最終受付21:00）\n土日祝 10:00〜21:30（最終受付20:00）\n※機材メンテナンス等により休館となる場合があります'
s['access'] = '練馬駅北口（西武池袋線）から徒歩2分\n練馬駅北口（都営大江戸線）から徒歩2分'
s['minPlanLabel'] = '最安プラン（コース修了後の継続4回）'
for p in s['pricePlans']:
    n = p['name']
    if n.startswith('レギュラー'):
        if 'キャンペーン中0円' not in (p.get('note') or ''):
            mon = {'レギュラー12回': '2ヶ月12回コース 月額82,500円', 'レギュラー16回': '2ヶ月16回コース＋リバウンド防止4回 月額108,240円', 'レギュラー20回': '2ヶ月20回コース＋リバウンド防止4回 月額133,100円'}[n]
            p['note'] = (p.get('note') or '') + f'\n・公式の表示は「{mon}」（税込・2ヶ月分の総額を掲載）。入会金35,000円＋税（38,500円）はキャンペーン中0円です。{SRC}'
    elif n.startswith('メンテナンス'):
        if '継続' not in (p.get('note') or ''):
            p['note'] = (p.get('note') or '') + f'コース修了後の継続プランです（Getfit の店舗ページ〔2026年11月25日更新〕では「上記プラン終了の方限定」として掲載）。公式料金ページに金額の記載はありません（{D}）。'

open('data/stores.json', 'w').write(json.dumps(d, ensure_ascii=False, indent=2))

# search-index の最安値（mp）を合わせる（G-Prime：月額30,000円）
for f in ['data/search-index.json', 'public/data/search-index.json']:
    t = open(f).read()
    t2, n = re.subn(r'("p":"/gyms/gprime/sapporo"[^{}]*?"mp":)50600', r'\g<1>30000', t)
    print(f, n)
    open(f, 'w').write(t2)
