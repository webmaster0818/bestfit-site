#!/usr/bin/env python3
"""NEXTBODY（/gyms/nextbody/*）の公式の値を書き写す（区分③やり直し）。
公式：nextbody-gym.com。店舗ページ /hiroshima-namiki（広島並木通り本店）・/hiroshimalect/（広島LECT店）・/hatsukaichi-youme（ゆめタウン廿日市店）の「店舗情報・アクセス」、
/price/（コース・料金・支払い）。
・2週間トライアル 4回29,800円、シェイプアップ 16回174,240円／24回255,552円／32回332,992円、ペア（2人分）16/24/32回（いずれも税込・55分）
・サブスク（月4回・月8回）は1回あたりの金額のみ（月額の総額の記載なし）→ price は None
・入会金・年会費0円。無料体験0円（約60分）。支払い：クレジットカード・お振込み・分割払い（2〜36回）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://nextbody-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("nextbody-gym_com_price_.html")
num = lambda x: int(x.replace(",", ""))
PL = []
m = re.search(r"2週間トライアル \| コース \| 55分 × 週2回（全4回）.*?\| 4回 \| 2週間 \| .*? \| ([\d,]+)円 \| 1回あたり ([\d,]+)円", pr)
PL.append({"label": f"2週間トライアルコース 55分×週2回（全4回）{m.group(1)}円（税込）1回あたり{m.group(2)}円", "count": 4, "minutes": 55, "price": num(m.group(1))})
sh = pr[pr.find("シェイプアップ | コース | 55分 × 週2回 ＋ 毎日"):pr.find("※継続は+8回から")]
for c, per, inc, ex in re.findall(r"\| (\d+)回 \| (\dヶ月) \| [^|]+ \| ([\d,]+)円 \| 税抜 ([\d,]+)円", sh):
    PL.append({"label": f"ダイエット シェイプアップコース {c}回（{per}目安）{inc}円（税込・税抜{ex}円）55分", "count": int(c), "minutes": 55, "price": num(inc)})
for c, inc, ex in re.findall(r"月(\d)回プラン｜1回あたり \| ([\d,]+)円 \| 税抜 ([\d,]+)円", pr):
    PL.append({"label": f"習慣化 月額制サブスクコース 月{c}回プラン 1回あたり{inc}円（税込・税抜{ex}円）55分", "count": int(c), "minutes": 55, "price": None, "memo": "公式は1回あたりの金額のみで月額の記載なし"})
pa = pr[pr.find("ペア | シェイプアップ | コース"):pr.find("※2名様が同時に")]
for c, per, inc, ex, one in re.findall(r"\| (\d+)回 \| (\dヶ月) \| [^|]+ \| ([\d,]+)円 \| 税抜 ([\d,]+)円 \| お一人あたり ([\d,]+)円", pa):
    PL.append({"label": f"2名でペア シェイプアップコース {c}回（{per}目安）2人分{inc}円（税込・税抜{ex}円・お一人あたり{one}円）55分", "count": int(c), "minutes": 55, "price": num(inc), "memo": "2名様が同時にトレーニングを受けるコース。料金は2人分の合計"})
assert len(PL) == 1 + 3 + 2 + 3, PL
assert "入会金・年会費は0円" in pr and "無料体験 | 0 | 円 | 所要時間 約60分" in pr
assert "クレジットカード・お振込み・分割払いに対応。分割は毎月5日の引き落としで、申込みの翌々月から始まります。" in pr
assert "ウェア・お水・トレーニング後のプロテインも無料です。" in pr
out = {"brand": "nextbody", "list_url": B, "common": {
    "price_src": B + "price/", "plans": PL,
    "fee": {"text": "入会金・年会費は0円", "prices": [0]},
    "trial": {"text": "無料体験 0円（所要時間 約60分・計測・カウンセリング・体験トレーニング）", "prices": [0], "src": B + "price/"}, "trial_src": B + "price/",
    "payment": {"text": "クレジットカード・お振込み・分割払い（2〜36回）に対応。分割は毎月5日の引き落としで、申込みの翌々月から始まります", "kinds": ["クレジットカード", "銀行振込", "分割・ローン"], "src": B + "price/"},
    "payment_src": B + "price/",
    "rental": {"text": "ウェア・お水・トレーニング後のプロテインも無料", "items": {"ウェア": "無料"}, "src": B + "price/"},
    "campaign_memo": "ページ下部に「2週間トライアル キャンペーン実施中」の表示があるが、キャンペーンの内容・金額・期限の記載なし（キャンペーンとしては採らない）"},
    "stores": {}}
MAP = {"/gyms/nextbody/hiroshima": "nextbody-gym_com_hiroshima-namiki.html", "/gyms/nextbody/hiroshimalect": "nextbody-gym_com_hiroshimalect_.html", "/gyms/nextbody/hatsukaichi": "nextbody-gym_com_hatsukaichi-youme.html"}
URL = {"/gyms/nextbody/hiroshima": B + "hiroshima-namiki", "/gyms/nextbody/hiroshimalect": B + "hiroshimalect/", "/gyms/nextbody/hatsukaichi": B + "hatsukaichi-youme"}
for p, n in MAP.items():
    s = rd(n)
    m = re.search(r"の店舗情報 \| 店舗名 \| NEXTBODY \| ?(.+?) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| (?:定休日 \| (.+?) \| )?電話 \| [\d\-]+ \| 最寄り \| (.+?) \| 駐車場", s)
    if not m: m = re.search(r"の店舗情報 \| 店舗名 \| NEXTBODY (.+?) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| (?:定休日 \| (.+?) \| )?電話 \| [\d\-]+ \| 最寄り \| (.+?) \| 駐車場", s)
    nm, ad, hr, cl, ac = m.groups()
    nm = nm.replace(" | ", ""); ad = ad.replace(" | ", " ")
    ac = re.sub(r"、 \| LECT \| への", "、LECTへの", ac); ac = re.sub(r"、 \| ", "、", ac).replace(" | LECT | ", "LECT").replace(" | ", "／")
    o = {"src": URL[p], "name": nm, "address": ad, "hours": hr, "closed": cl, "access": ac}
    if p.endswith("/hiroshima"):
        o["name_memo"] = "当サイトの「広島店」の住所（三川町5-15 山崎ビル2階）は公式の「広島並木通り本店」"
        o["access_memo"] = "公式の最寄り欄は「広島PARCOから徒歩2分（約150m）／八丁堀・紙屋町の電停からも歩いてお越しいただけます」で、駅からの分数の記載なし"
        o["rental"] = {"text": "ウェア・お水・プロテイン無料（/price/）。店舗FAQ：ウェアやタオルをご用意していて、シューズもお預かりできるので、手ぶらでお越しいただけます", "items": {"ウェア": "無料", "タオル": "あり"}, "src": URL[p]}
        assert "ウェアやタオルをご用意していて、シューズもお預かりできる" in s
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/nextbody.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["count"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
