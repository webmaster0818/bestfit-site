#!/usr/bin/env python3
"""THE PERSONAL GYM（/gyms/tpg/*）の公式の値を書き写す（区分①やり直し）。
公式：the-personal-gym.com（robots.txt は /wp2/wp-admin/ のみ Disallow）。
・店舗ページ /studio/<店>/ の「店舗情報」（所在地・アクセス・営業時間）。定休日の記載はどの店舗ページにも無い → closed は None
  店名はページ冒頭の見出し（「THE PERSONAL GYM」の次の行）。料金ページ下の店舗一覧の店名と照合
・料金：料金ページ /price/ の「各種コースと料金・サービス」。コース名（ボディメイクコンサルコース／回数券／月額コース）のボタンを押すと開く表で、
  初期表示では閉じている（HTML は hidden）。ブラウザで描画してボタンを押し、開いた欄の画面の文字を <保存先>/pages/the-personal-gym_com_price_.txt に保存して読む
  （g1_tpg/tools/click_render.js）。各表の下に「※代表トレーナー・店長は料金が異なる店舗もございます。」
・1回約60分：店舗ページのよくある質問「1回あたり約60分です。」・料金表のサービス内容「トレーニング(約60分)」
・入会金・体験：店舗ページのよくある質問「現在、体験トレーニング・カウンセリング・入会金はすべて無料でご案内しております。」
・支払い方法：料金ページ「お支払い方法」の文と支払い手段の一覧
・レンタル：よくある質問「ウェア・タオルの貸し出しは各コースに含まれています。」。シューズは店ごとに表示が違う（下の rental を参照）
・麻布十番：/gyms/tpg/azabujuban を本店（/studio/azabujuban/）と別館 ANNEX（/studio/azabujuban-annex/・旧 PEACH GYM 麻布十番）の両方と比べて memo に書く
使い方：python3 scripts/verify/off1_tpg.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://the-personal-gym.com/"; PRICE = B + "price/"; LIST = B + "studio/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/tpg_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def num(x): return int(x.replace(",", "").replace("円", ""))
nf = lambda s: unicodedata.normalize("NFKC", s)

# 料金ページ（ボタンを押した後の画面の文字）
PT = open(os.path.join(SRC, "pages", fn(PRICE) + ".txt"), encoding="utf-8").read()
def panel(pid):
    a = PT.index(f"===== plan-trigger-{pid} を押した後の欄 ====="); b = PT.find("\n=====", PT.index("\n", a))
    return PT[a:b if b > 0 else None]
NOTE = "※代表トレーナー・店長は料金が異なる店舗もございます。"
MM = "料金ページのコース名のボタンを押すと開く表（初期表示は閉じている。ブラウザで押して画面の文字を書き写し）。表の下に「" + NOTE + "」。1回約60分（サービス内容「トレーニング(約60分)」）"
plans = []
pc = panel("consul"); assert NOTE in pc and "トレーニング\n(約60分)" in pc
for mo, c, p in re.findall(r"(\d+)ヶ月/(\d+)回\n\t([\d,]+円)", pc):
    plans.append({"label": f"ボディメイクコンサルコース {mo}ヶ月/{c}回 {p}（税込）", "count": int(c), "minutes": 60, "price": num(p), "src": PRICE, "memo": MM + "。食事指導・プロテイン等つき"})
pt = panel("ticket"); assert NOTE in pt
for c, p in re.findall(r"(\d+)回券\n\t([\d,]+円)", pt):
    plans.append({"label": f"回数券 {c}回券 {p}（税込）", "count": int(c), "minutes": 60, "price": num(p), "src": PRICE, "memo": MM})
pm = panel("monthly"); assert NOTE in pm
for c, p in re.findall(r"月額(\d+)回\n\t([\d,]+円)", pm):
    plans.append({"label": f"月額コース 月額{c}回 {p}（税込）", "count": int(c), "minutes": 60, "price": num(p), "src": PRICE, "memo": MM})
assert len(plans) == 11, len(plans)

PL = lines(PRICE); PS = " | ".join(PL)
m = re.search(r"\| お支払い方法 \| ([^|]+) \| ([^|]+) \| 多様なお支払い方法に対応 \| (.+?) \| 当社指定の信販会社利用で \| (最高60回払いまで選択可能です。)", PS); assert m
icons = [x.strip() for x in m.group(3).split(" | ")]
icons = ["クレジットカード" if x == "クレジット" else x for x in icons if x != "カード"]
PAY = {"text": f"{m.group(1)}{m.group(2)}（支払い手段の一覧：{'・'.join(icons)}。当社指定の信販会社利用で{m.group(4)}）", "src": PRICE,
       "kinds": ["クレジットカード", "現金", "銀行振込", "分割・ローン", "PayPay"] + [x for x in icons if x not in ("クレジットカード", "現金", "銀行振込", "PayPay")]}
# 店舗一覧（料金ページ下の一覧）
LNAMES = PL[PL.index("店舗一覧"):] if "店舗一覧" in PL else []

def after(L, lbl, start=0):
    i = L.index(lbl, start); return L[i + 1]

def info(u):
    L = lines(u); i = L.index("所在地")
    o = {"address": re.sub(r"^〒[\d\-−]+\s*", "", L[i + 1]).strip()}
    assert L[i + 2] == "アクセス"; o["access"] = L[i + 3]
    assert L[i + 4] == "営業時間"; o["hours"] = L[i + 5]
    h = [j for j, l in enumerate(L[:120]) if l == "THE PERSONAL GYM" and j > 20][0]; o["name"] = L[h + 1]
    return L, o

ANNEX = B + "studio/azabujuban-annex/"
def store(u, p, ours):
    L, o = info(u); s = " | ".join(L)
    o.update({"src": u, "price_src": PRICE, "trial_src": u, "closed": None})
    if o["name"] not in LNAMES: o["name_memo"] = "料金ページ下の店舗一覧に同じ店名が見つからない"
    FQ = "現在、体験トレーニング・カウンセリング・入会金はすべて無料でご案内しております。まずはお気軽に体験からお試しください。"
    assert FQ in L and "現在、入会金は無料でご案内しております。" in L and "1回あたり約60分です。" in L
    o["fee"] = {"text": "現在、入会金は無料でご案内しております。（店舗ページのよくある質問）", "prices": [0], "src": u}
    o["trial"] = {"text": "無料体験（カウンセリング約30分・体験トレーニング約40分）。「現在、体験トレーニング・カウンセリング・入会金はすべて無料でご案内しております。」"
                  + ("「カウンセリング・体験料金11,000円分が無料」" if "カウンセリング・体験料金11,000円分が無料" in L else ""), "prices": [0], "src": u}
    o["plans"] = plans
    o["plans_memo"] = "店舗ページ：「料金は店舗・時期によって異なる場合がございます。代表・店長は価格が異なります。」店舗ごとの料金表は無い"
    o["payment"] = dict(PAY)
    sp = [l for l in L if "どのような支払い方法がありますか" in l]
    if sp:
        qi = L.index(sp[0]); ans = L[qi + 2] if L[qi + 1] == "A" else L[qi + 1]
        o["payment"]["memo"] = f"店舗ページのよくある質問「{sp[0]}」：{ans}"
    # レンタル：設備アイコン（Webでお問い合わせ の後）と よくある質問
    a = L.index("Webでお問い合わせ"); b = next(j for j in range(a, len(L)) if L[j].startswith("THE PERSONAL GYM") and (L[j].endswith("の") or L[j].endswith("近くのザ パーソナルジム")) or L[j].endswith("近くのザ パーソナルジム"))
    fac = [x for x in L[a + 1:b] if x != "電話でお問い合わせ"]
    shoe_icon = any(fac[k] == "レンタル" and k + 1 < len(fac) and fac[k + 1] == "シューズ" for k in range(len(fac)))
    shoe_faq = [l for l in L if "シューズのレンタルをご用意" in l]
    bring = "動きやすい服装（運動着）と室内用シューズをお持ちください。レンタルウェアもご用意しておりますので、お仕事帰りでも手ぶらに近い形でお越しいただけます。"
    own_bring = [l for l in L if "室内シューズのみご持参" in l]
    assert "ウェア・タオルの貸し出しは各コースに含まれています。室内シューズなどを保管できる月額制の個人ロッカーは別途ご利用いただけます。" in L
    items = {"ウェア": "無料", "タオル": "無料"}
    rtext = "よくある質問「ウェア・タオルの貸し出しは各コースに含まれています。」。設備の表示：" + "・".join(fac)
    if shoe_icon or shoe_faq:
        items["シューズ"] = "あり"
        why = ("設備の表示に「レンタル シューズ」" if shoe_icon else "") + ("、" if shoe_icon and shoe_faq else "") + (f"店舗のよくある質問に「{shoe_faq[0][:60]}…」" if shoe_faq else "")
        o["rental_memo"] = f"公式の中でシューズのレンタルが食い違う：{why}／同じ店舗ページのよくある質問（体験当日の持ち物）は「{bring}」。どちらが正しいかは決めていない"
        o["hold"] = "公式の中でシューズのレンタルの有無が食い違う（店舗ページの設備表示・店舗のよくある質問と、体験の持ち物の案内）"
    if own_bring: rtext += "。店舗のよくある質問：「" + own_bring[0] + "」"
    o["rental"] = {"text": rtext, "items": items, "src": u}
    # 麻布十番：本店と別館の比較
    if p.endswith("/azabujuban"):
        La, oa = info(ANNEX)
        def ak(x):
            x = nf(x).replace("丁目", "-").replace("番", "-").replace("号", "")
            for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "-", f"{i}-")
            return re.sub(r"\s", "", re.search(r"区(.+?\d+(?:-\d+)*)", x).group(1))
        mh, ma = ak(ours["address"]) == ak(o["address"]), ak(ours["address"]) == ak(oa["address"])
        o["name_memo"] = (f"当サイトの /gyms/tpg/azabujuban は本店（{o['name']}・{u}）の情報。別館は「{oa['name']}」（{ANNEX}・旧 PEACH GYM 麻布十番。peach-gym.com/stores/azabujuban/ がこのページへ301転送）。"
                          f"当サイトの店名「{ours['name']}」は本店の店名と同じ")
        o["address_memo"] = (f"当サイトの住所「{ours['address']}」は本店の所在地「{o['address']}」と番地まで同じ（{'一致' if mh else '不一致'}）。別館の所在地は「{oa['address']}」で当サイトと違う（{'一致' if ma else '不一致'}）。"
                             f"アクセスも本店（麻布十番駅1番出口徒歩8分・白金高輪駅4番出口徒歩10分）と同じで、別館は「{oa['access']}」。"
                             f"営業時間は本店・別館とも「{o['hours']}」／「{oa['hours']}」で同じため、営業時間では区別できない")
        assert mh and not ma
        if "【ANNEX店 改装工事に伴う休館のお知らせ】" in La: o["address_memo"] += "。別館のページには「【ANNEX店 改装工事に伴う休館のお知らせ】」の記載あり（本店の値には関係しない）"
    return o

S = stores()
out = {"brand": "tpg", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(u, p, S[p])
# シューズのレンタルだけが公式の中で食い違う → BEYOND と同じく「シューズ:店舗に要確認」にそろえ、公開候補（tomomi-2 1585970217631227985 の BEYOND の決め方と同じ形）
for _o in out["stores"].values():
    if (_o.get("hold") or "").startswith("公式の中でシューズのレンタルの有無が食い違う"):
        _o["rental"]["memo"] = _o.pop("hold")
        _o["rental"]["items"]["シューズ"] = "店舗に要確認"
        _o["rental"]["fix"] = "レンタルを「ウェア:無料・タオル:無料・シューズ:店舗に要確認」にそろえる（シューズは店舗ページの設備表示と体験の持ち物の案内で食い違う）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/tpg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"][:50], "|", o["hours"], "|", o["rental"]["items"], "|", o.get("hold", ""), "|", o.get("name_memo", "")[:40])
