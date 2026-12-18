# 12/18 朝: RESET 掲載ジム欄2件・LIMIT 3店を公式（12/18 確認）に是正
import json,re
TD='ui-w-[70%]">'
def fix_reset(b, key):
    b=b.replace('入会金</th><td class="ui-border ui-border-[#D9D9D9] ui-whitespace-pre-line md:ui-px-6 ui-px-6 ui-py-2 ui-text-[14px] ui-leading-[1.4] ui-tracking-[0.08em] '+TD+'5,000円',
                '入会金</th><td class="ui-border ui-border-[#D9D9D9] ui-whitespace-pre-line md:ui-px-6 ui-px-6 ui-py-2 ui-text-[14px] ui-leading-[1.4] ui-tracking-[0.08em] '+TD+'無料（入会・登録料。公式 2026年12月18日確認）')
    b=b.replace('月会費コース（月4回）：15,600円','月会費コース（月4回）：17,600円（税込）')
    b=b.replace('減量プログラムコース：59,800円','減量プログラムコース：60,500円（税込）')
    b=b.replace('1回3,900円','1回4,000円（税込4,400円）')
    return b
ag=json.load(open('data/article-gyms.json'))
raw_ag=open('data/article-gyms.json').read()
pages={'reset':'data/article-html/articles__station__ebisu.html','reset-2':'data/article-html/articles__station__azabu-juban.html'}
for k,p in pages.items():
    old=ag['listed'][k]['block']; new=fix_reset(old,k)
    assert old!=new
    ag['listed'][k]['block']=new
    h=open(p).read()
    # station HTML: replace inside the RESET section only
    i=h.find('RESET'); j=h.find('利用者の口コミ', i)
    seg=h[i:j]; seg2=fix_reset(seg,k)
    print(k, p, seg!=seg2)
    open(p,'w').write(h[:i]+seg2+h[j:])
out=json.dumps(ag,ensure_ascii=False,separators=(',',':')) if '\n' not in raw_ag.strip() else json.dumps(ag,ensure_ascii=False,indent=2)
if raw_ag.endswith('\n'): out+='\n'
open('data/article-gyms.json','w').write(out)
# LIMIT stores
d=json.load(open('data/stores.json')); raw=open('data/stores.json').read()
for k in ['/gyms/limit/musako','/gyms/limit/fuchu','/gyms/limit/meguro']:
    s=d[k]
    for pl in s['pricePlans']:
        assert pl['membershipFee']==55000
        pl['membershipFee']=16500
        pl['note']=pl['note'].replace('毎日のLINE食事指導が付けられます。（10,780円/月）','オンライン食事指導（アプリで毎日の食事を管理）が付けられます。（16,500円/月・税込）')
    s['updatedAt']='2026-12-18T00:00:00.000Z'
d['/gyms/limit/meguro']['address']=d['/gyms/limit/meguro']['address'].replace('グリーンビュー白金301','グリーンビュー白金701')
out=json.dumps(d,ensure_ascii=False,indent=2)+('\n' if raw.endswith('\n') else '')
open('data/stores.json','w').write(out)
# 注: 初回は station HTML の区間が目次の RESET から始まり置換されなかった → 価格の直前の見出しから区間を取り直して適用（同日・手で実行）
