#!/usr/bin/env python3
"""NEXT GYM TOKYO（/gyms/nextgymtokyo/*）の公式の値を書き写す（区分③やり直し）。
公式：www.next-gym.com。店舗別ページは無く、トップ・各ページ下部の ACCESS（住所・駅）、/company/（店舗紹介：営業時間・定休日）、
/course/（料金・支払い）、/faq/・/flow/（支払い）、/14167/（12月の体験キャンペーン）。
・料金表の3段（40分／60分／90分トレーニング）の見出しは画像で、分数は画像の alt から（文字では「初心者におすすめ」等の見出しのみ）
・料金表の金額は「税抜単価×回数＋入会金20,000円＝○円（税込○円）」の形で入会金込み。price は税込の総額（入会金込み）
・体験：通常4,400円（税込）の30分体験 → 12月限定500円。同じページの概要欄は「特別価格 0円（税込）」と書いており食い違う
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.next-gym.com/"
def rd(k): return " | ".join(text(open(os.path.join(SRC, "pages", f"www_next-gym_com_{k}.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd(""); co = rd("course_"); cp = rd("14167_"); fq = rd("faq_"); fl = rd("flow_"); cm = rd("company_")
raw = open(os.path.join(SRC, "pages", "www_next-gym_com_course_.html"), encoding="utf-8").read()
alts = re.findall(r'<img src="[^"]+/course/p_ttl[^"]+" alt="(\d+)分トレーニング"', raw)
assert alts == ["40", "60", "90"], alts
num = lambda x: int(x.replace(",", ""))
seg = co[co.find("初心者におすすめ"):co.find("【お支払い方法】")]
tiers = re.split(r" \| (?=1番人気！大幅減量向け|脂肪燃焼メニュー・ストレッチを追加したい方におすすめ)", seg)
assert len(tiers) == 3
PL = []
for mins, t in zip(alts, tiers):
    head = t.split(" | ")[0]
    for c, per, unit, half, fee, ex, inc in re.findall(r"(\d+) \| 回 \| （(\d〜\dヶ月目安)） \| ([\d,]+) \| 円 \| ×\d+ \| 回 \| ＋ \| (?:(※入会金半額) \| )?入会金([\d,]+) \| 円 \| ＝ \| ([\d,]+) \| 円 \| （税込([\d,]+) \| 円 \| ）", t.replace("８", "8")):
        PL.append({"label": f"{mins}分トレーニング（{head}）{c}回（{per}）{unit}円×{c}回＋{half + ' ' if half else ''}入会金{fee}円＝{ex}円（税込{inc}円）", "count": int(c), "minutes": int(mins), "price": num(inc),
                   "memo": "金額は入会金込みの税込総額。分数は料金表の見出し画像の alt"})
assert len(PL) == 9, PL
PL.append({"label": "ファスティングコース(7日間) 28,600円(税込)〜（パーソナルトレーニング+食事管理+ファスティング）", "count": None, "minutes": None, "price": 28600})
mo = rd("3321_")
for nm, tr, pr_ in (("【50分コース】2ヶ月16回", "40分間", "61,600"), ("【人気No.1】70分コース 2ヶ月16回", "60分間", "96,800")):
    assert f"{nm} |" in mo and f"・コース料金：{pr_}円（税込）" in mo and f"{tr}" in mo
    PL.append({"label": f"ダイエットモニター {nm} コース料金{pr_}円（税込・通常価格より50％OFF・入会金を除く）", "count": 16, "minutes": None, "price": num(pr_),
               "memo": f"/3321/（2026.6.30 掲載のモニター募集）。本文に「{tr}」のトレーニングとある。毎月各店舗1名の募集（/course/）。合計には入会金22,000円・食事サポート等が別途"})
assert "・入会金：22,000円（税込）" in mo and "¥4,400-(税込)　※当日入会で体験料【0円】！" in mo
assert "【お支払い方法】 | クレジットカード | 振り込み（最大3回まで分割可能です） | 当社指定の信販会社でのパーソナルトレーニングローン（最大10回まで分割可能です）" in co
assert "銀行振込・クレジットカードとなっております。" in fq
assert "レンタルウェア＆タオル" in co
assert "通常4,400円（税込）の | 30分体験トレーニング | が | 12月限定で… | 【500円】" in cp and "🌸期間 | 2026年12月28日まで" in cp and "【特別価格 0円（税込）】" in cp
out = {"brand": "nextgymtokyo", "list_url": B + "company/", "common": {
    "price_src": B + "course/", "plans": PL,
    "fee": {"text": "入会金22,000円（税込）（/3321/）。料金表の計算式では入会金20,000円（税抜）、24回は※入会金半額10,000円。他社比較表は「入会金 0〜22,000円」", "prices": [22000],
            "memo": "比較表の0円の条件は記載なし（ストレッチコースは「入会金無料」）"},
    "trial": {"text": "30分体験トレーニング 通常4,400円（税込）。※当日入会で体験料0円（/3321/）。【2026年12月限定】500円（各店舗先着10名様・2026年12月28日まで。同じページの概要欄は「特別価格 0円（税込）」）", "prices": [4400, 0, 500], "src": B + "14167/",
              "memo": "12月キャンペーンページの本文は500円、概要欄は0円で公式の中で食い違う"},
    "trial_src": B + "14167/",
    "payment": {"text": "クレジットカード／振り込み（最大3回まで分割可能）／当社指定の信販会社でのパーソナルトレーニングローン（最大10回まで分割可能）", "kinds": ["クレジットカード", "銀行振込", "分割・ローン"], "src": B + "course/"},
    "payment_src": B + "course/",
    "rental": {"text": "必要なものは全て揃っております：レンタルウェア＆タオル（料金の記載なし）", "items": {"ウェア": "あり", "タオル": "あり"}, "src": B + "course/"},
    "campaign": {"text": "【2026年12月限定】体験料500円キャンペーン（通常4,400円の30分体験・各店舗先着10名様）", "src": B + "14167/", "until": "2026年12月28日まで"}},
    "stores": {}}
acc = top[top.find("| ACCESS |"):]
MAP = {"/gyms/nextgymtokyo/meguro": ("目黒・白金台店", "目黒"), "/gyms/nextgymtokyo/komagome": ("駒込・巣鴨店", "駒込"), "/gyms/nextgymtokyo/yoyogi": ("代々木・新宿店", "代々木")}
for p, (nm, k) in MAP.items():
    m = re.search(re.escape(nm) + r" \| 〒[\d\-]+ \| (.+?) \| (.+?) \| (?=\S+店 \| 〒|トップ)", acc)
    ad, ac = m.groups()
    ac = ac.replace("） | 東口から", "）東口から").replace(" | ", "／")
    c = re.search(re.escape(k) + r" \| ・\S+店 \| 営業時間 \| (.+?)[ 　]+(定休日なし) \| 最寄り駅 \| (\S+) \| 住所 \| 〒[\d\-]+[ 　](.+?) \|", cm)
    o = {"src": B + "company/", "name": nm, "address": ad, "access": ac, "hours": c.group(1), "closed": "なし",
         "hours_memo": f"/company/ の表記「{c.group(1)}　{c.group(2)}」。各ページ下部も「営業時間　8:00〜22:30（最終受付21:30）」",
         "address_memo": f"トップの ACCESS「{ad}」、/company/「{c.group(4)}」"}
    if k != "代々木":
        o["name_mismatch"] = True
        o["name_memo"] = f"公式の店名は「{nm}」（トップの ACCESS・/company/）。12月キャンペーンページの対象店舗欄のみ「目黒店」" if k == "目黒" else f"公式の店名は「{nm}」（トップの ACCESS・/company/）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/nextgymtokyo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["count"], q["minutes"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
