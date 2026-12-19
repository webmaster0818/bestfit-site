# BRラボ 8店：公式 br-lb.com/store/* (2026-12-19確認) に合わせる
import json,re
SRC='公式店舗ページ（br-lb.com・2026年12月19日確認）'
slug_map={'kawaguchi':'kawaguchi','kawaguchinishi':'kawaguchi-nishiguchi','minamiurawa':'minami-urawa','kitaurawa':'kita-urawa',
 'higashikawaguchi':'higashi-kawaguchi','minamikoshigaya':'minami-koshigaya_shinkoshigaya','soka':'soka','asakadai':'asakadai'}
H_STD="平日 10:00〜22:00\n土 9:00〜21:00\n日 9:00〜20:00\n祝日は公式店舗ページでご確認ください\n定休日なし"
H_7AM="平日 7:00〜22:00\n土 9:00〜21:00\n日 9:00〜20:00\n祝日の翌日が休日の場合は9:00〜21:00\n定休日なし"
hours={'kawaguchinishi':H_7AM,'minamikoshigaya':H_7AM}
access={'kawaguchi':'JR京浜東北線 川口駅（東口）から徒歩1分','kawaguchinishi':'JR京浜東北線 川口駅（西口）から徒歩5分',
 'minamiurawa':'JR南浦和駅（東口）から徒歩1分','kitaurawa':'JR北浦和駅（東口）から徒歩1分','higashikawaguchi':'JR武蔵野線 東川口駅（北口）から徒歩3分',
 'minamikoshigaya':'JR南越谷駅・東武線 新越谷駅から徒歩3分','soka':'草加駅（東口）から徒歩2分','asakadai':'朝霞台駅から徒歩1分'}
addr={'higashikawaguchi':'埼玉県川口市東川口1-3-2 秋元ビル3F','kitaurawa':'埼玉県さいたま市浦和区北浦和3-5-16 戸崎ビル3F・4F','minamiurawa':'埼玉県さいたま市南区南浦和2-44-7 BEIS南浦和3F','kawaguchi':'埼玉県川口市栄町3-8-2 ヤナトリビル5階'}
lower_only={'soka','asakadai'}
def plans(slug):
    def n(rng): return (f"公式の表示は「{rng}」（税込・下限を掲載）。" if slug not in lower_only else "公式の表示は下限のみ（税込・「〜」表記）。")+f"入会金33,000円は最大100％の割引あり（適用条件あり）。{SRC}"
    P=[('30分コース 4回',8800,'4',30,'8,800円〜33,000円'),('60分コース 4回',38500,'4',60,'38,500円〜49,500円'),
       ('60分コース 8回',71500,'8',60,'71,500円〜99,000円'),('60分コース 通い放題',88000,None,60,'88,000円〜123,750円')]
    return [{"id":f"brl1219{slug[:6]}{i}","name":nm,"membershipFee":33000,"price":pr,"sessionCount":sc,"numberOfTimes":None,"minutes":mi,"days":None,"note":n(r),"isRecommended":False} for i,(nm,pr,sc,mi,r) in enumerate(P)]
d=json.load(open('data/stores.json'))
for slug in slug_map:
    s=d['/gyms/brlabo/'+slug]
    s['pricePlans']=plans(slug)
    s['trialDiscountInfo']=f"初回体験（カウンセリング＋体験トレーニング約30分）は無料です（{SRC}）。"
    s['openingHours']=hours.get(slug,H_STD)
    s['access']=access[slug]
    if slug in addr: s['address']=addr[slug]
    s['url']=f"https://br-lb.com/store/{slug_map[slug]}/"
open('data/stores.json','w').write(json.dumps(d,ensure_ascii=False,indent=2))
for f in ['data/search-index.json','public/data/search-index.json']:
    t=open(f).read()
    n0=t.count('"b": "BRラボ"')
    t2=re.sub(r'("b": "BRラボ"[^{}]*?"mp": )187500',r'\g<1>8800',t)
    print(f,n0,t2.count('"mp": 8800')-t.count('"mp": 8800')); open(f,'w').write(t2)
OLD='33,000円→11,000円（税込） ※キャンペーン'; NEW='33,000円（税込） ※最大100％の割引あり（適用条件あり・公式店舗ページ 2026年12月19日確認）'
for f in ['data/article-html/articles__city__soka.html']:
    t=open(f).read(); a=t.find('BR Lab 草加店',6000); a=t.rfind('<h3 ',0,a); b=t.find('<h3 ',a+10)
    seg=t[a:b]; assert seg.count(OLD)==1; open(f,'w').write(t[:a]+seg.replace(OLD,NEW)+t[b:]); print(f,'ok')
g=json.load(open('data/article-gyms.json'))
def walk(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='br-lab' and isinstance(v,dict): 
                for kk in v:
                    if isinstance(v[kk],str) and OLD in v[kk]: v[kk]=v[kk].replace(OLD,NEW); print('article-gyms br-lab',kk)
            else: walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(g)

open('data/article-gyms.json','w').write(json.dumps(g,ensure_ascii=False,separators=(',',':')))
