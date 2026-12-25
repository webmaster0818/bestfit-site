#!/usr/bin/env python3
"""ビーコンセプト（/gyms/bconcept/* と /gyms/bconcpt/*）の公式の値を書き写す（区分①やり直し）。
公式：b-concept.tokyo（robots.txt は /wp/wp-admin/ 等のみ Disallow）。bconcpt は同じブランドの綴り違い slug（人形町店1店）。
・店舗ページ /clublist/<店>/ の「店舗情報」（ADDRESS＝〒・住所・アクセス、OPEN-CLOSE＝曜日ごとの時間）。定休日の記載なし → closed は None
・料金：コース・料金ページ /course/（Method 01〜03）と、店舗ページの「PLAN 料金プラン」（全19店で同じ文字）の2か所。
  2か所で時間・回数・支払い方法が食い違う（下記）。どちらかに決めず、両方を memo に書いて hold
  - 太ももダイエットプログラム：/course/ は「75分 2ヶ月コース（ 16回 ）」→（矢印の画像）「75分2ヵ月コース（18回）」179,685円（税込）入会金0円。
    店舗ページは「月額 89,842円(税込)×2ヶ月 / 18回 トレーニング」、内容「1回60分×16回のトレーニング」、お支払い総合計179,685円、比較表は 18回・60分・179,685円
  - トライアルプラン：/course/ は「75分のトレーニングコース（4回）」月額44,000円。店舗ページは「44,000円(税込)× 4回 トレーニング」、内容「1回60分×16回のトレーニング」
  - リバウンド防止付プログラム（Method 02）は /course/ だけ
  - 支払い方法：/course/ は 一括払い 銀行振込み／クレジットカード（VISA、MASTER、JCB、AMEX）、分割払い。店舗ページは「クレジットカードまたは現金払い、銀行振込」
  - ウェア：/course/ と店舗ページの設備欄は「ウェア」無料レンタル。よくある質問・店舗ページの説明は「ウエア上下は、最初にご持参いただいたものを当ジムでお預かり」
・大宮店：公式の店舗一覧（全ページのメニュー）に「大宮店【新規会員様募集停止中】」→ notice
使い方：python3 scripts/verify/off1_bconcept.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://b-concept.tokyo/"; COURSE = B + "course/"; FAQ = B + "faq/"; FLOW = B + "flow/"; LIST = B + "clublist/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).replace("\xa0", " ").split("\n")  # &nbsp; は空白として読む
def num(x): return int(x.replace(",", "").replace("円", ""))
def has(t, *ss):
    for s in ss: assert s in t, s

CL = lines(COURSE); CS = " | ".join(CL)
has(CS, "Method 01 | 太ももダイエットプログラム | 下半身を中心としたトレーニングで、体重・体脂肪も落としたい方向け | コース内容 | 75分 2ヶ月コース（ 16回 ） | 75分2ヵ月コース（18回） | 入会金 | 0円 | 料 金 | 179,685円（税込）",
    "Method 02 | リバウンド防止付プログラム", "コース内容 | 75分 2ヶ月コース（ 16回 ）＋アフターフォロー 6か月（全22回） | 入会金 | 入会金：40,700円（税込） | 22,000円 | （税込） | 料 金 | 221,760円（税込）",
    "Method 03 | トライアルプラン", "コース内容 | 75分のトレーニングコース（4回） | 入会金 | 入会金：38,500円（税込） | 今ならカウンセリング当日入会で | 0円 | 料 金 | 月額44,000円（税込）",
    "■ 一括払い | 銀行振込み | （※振込手数料はお客様負担でお願い致します。） | クレジットカード | （ VISA、MASTER、JCB、AMEX ） | ■ 分割払い | お支払い回数はご相談ください。",
    "ビーコンセプトでは、トレーニングウェア・タオル・ソックスなど、必要なものはすべてご用意しており、無料でレンタルできます。",
    "今だけの３つのキャンペーン実施中！ | 入会金 | 割引 | キャンペーン | 産後ママ | 応援 | キャンペーン | 乗り換え | 割引 | キャンペーン")
FL = lines(FAQ)
WEAR_FAQ = "ウエア上下は、最初にご持参いただいたものを当ジムでお預かり致します。毎回きれいに洗濯した状態で保管致しますので、ご安心くださいませ。"
has(" | ".join(FL), WEAR_FAQ, "またソックス・シューズ・タオルは一式無料レンタル致しますので、基本的には毎回手ぶらでご来店いただけます。")
FW = lines(FLOW); has(" | ".join(FW), "無料カウンセリング・体験レッスンのご予約", "まずはお問い合わせフォームから無料カウンセリング・体験レッスンをお申し込みください。")

STORE_PLAN = None
def plan_seg(L):
    a = L.index("PLAN"); b = L.index("小規模完全個室"); return L[a:b]

M1 = ("/course/ は「75分 2ヶ月コース（ 16回 ）」→（矢印の画像）「75分2ヵ月コース（18回）」179,685円（税込）。"
      "店舗ページの料金プランは「月額 89,842円(税込)×2ヶ月 / 18回 トレーニング」・内容「1回60分×16回のトレーニング」・お支払い総合計179,685円(税込)、比較表は「18回・60分・179,685円」。"
      "時間（75分／60分）と回数（16回／18回）が公式の中で食い違うため count・minutes は入れていない")
M3 = ("/course/ は「75分のトレーニングコース（4回）」月額44,000円（税込）。店舗ページは「44,000円(税込)× 4回 トレーニング」・内容「1回60分×16回のトレーニング」。"
      "時間（75分／60分）と回数（4回／内容欄の16回）が公式の中で食い違うため count・minutes は入れていない")
PLANS = [
    {"label": "太ももダイエットプログラム 75分 2ヶ月コース（16回→18回） 179,685円（税込）", "count": None, "minutes": None, "price": 179685, "src": COURSE, "memo": M1},
    {"label": "リバウンド防止付プログラム 75分 2ヶ月コース（16回）＋アフターフォロー6か月（全22回） 221,760円（税込）", "count": 22, "minutes": 75, "price": 221760, "src": COURSE, "memo": "/course/ だけに記載（店舗ページの料金プランには無い）"},
    {"label": "トライアルプラン 75分のトレーニングコース（4回） 月額44,000円（税込）", "count": None, "minutes": None, "price": 44000, "src": COURSE, "memo": M3},
]
FEE = {"text": "入会金：太ももダイエットプログラム 0円／リバウンド防止付プログラム 40,700円（税込）→22,000円（税込）／トライアルプラン 38,500円（税込）、今ならカウンセリング当日入会で0円（/course/）",
       "prices": [0, 40700, 22000, 38500], "src": COURSE, "memo": "プランごとに違う。店舗ページは 太もも「入会金 無料！」、トライアル「38,500円(税込)→無料！※カウンセリング当日入会時」"}
TRIAL = {"text": "無料カウンセリング・体験レッスン（お申込みの流れ「まずはお問い合わせフォームから無料カウンセリング・体験レッスンをお申し込みください。」）", "prices": [0], "src": FLOW,
         "memo": "体験レッスン単独の料金の記載はない（「無料カウンセリング・体験レッスン」の表記）"}
CAMP = {"text": "２ヶ月短期集中プログラム 今だけの３つのキャンペーン実施中！入会金割引キャンペーン・産後ママ応援キャンペーン・乗り換え割引キャンペーン（内容・期限の記載なし。トライアルプランは「※トリプルキャンペーンの適用は不可」）", "src": COURSE, "until": None}

def store(u):
    L = lines(u); s = " | ".join(L); o = {"src": u, "price_src": COURSE, "trial_src": FLOW}
    global STORE_PLAN
    sp = plan_seg(L)
    if STORE_PLAN is None: STORE_PLAN = sp
    assert sp == STORE_PLAN, u
    SP = " | ".join(sp)
    has(SP, "太ももダイエットプログラム", "月　額 | 89,842円 | (税込)×2ヶ月 / | 18回 | トレーニング", "・1回60分×16回のトレーニング", "お支払い総合計 / 179,685円(税込)",
        "トライアルプラン", "44,000円 | (税込)× | 4回 | トレーニング", "お支払いは一括払いまたは毎月の分割払いでお選びいただき、クレジットカードまたは現金払い、銀行振込にて承ります。")
    nm = L[L.index("店舗情報") - 1]; o["name"] = re.sub(r"^ビーコンセプト", "", nm)
    i = L.index("ADDRESS"); t = L.index("TEL", i)
    blk = L[i + 1:t]; assert blk[0].startswith("〒")
    acc_i = len(blk) - 1
    o["address"] = " ".join(blk[1:acc_i]); o["access"] = blk[acc_i]
    oc = L.index("OPEN-CLOSE", i); days = L[oc + 1:oc + 8]; hrs = L[oc + 8:oc + 15]
    assert days == list("月火水木金土日"), u
    o["hours"] = "／".join(f"{d} {h}" for d, h in zip(days, hrs)); o["closed"] = None
    if blk[0] == "〒160-0023" and "武蔵野市" in o["address"]:
        o["address_memo"] = "店舗ページの郵便番号は「〒160-0023」（新宿区西新宿の番号）で、住所の武蔵野市吉祥寺南町と合わない。番地は当サイトと同じ"
    o["plans"] = PLANS; o["fee"] = FEE; o["trial"] = TRIAL; o["campaign"] = CAMP
    o["payment"] = {"text": "/course/：一括払い 銀行振込み（振込手数料はお客様負担）・クレジットカード（VISA、MASTER、JCB、AMEX）、分割払い（お支払い回数はご相談ください）。"
                            "店舗ページ：「お支払いは一括払いまたは毎月の分割払いでお選びいただき、クレジットカードまたは現金払い、銀行振込にて承ります。」",
                    "kinds": ["銀行振込", "クレジットカード", "分割・ローン", "現金"], "src": COURSE,
                    "memo": "公式の中で食い違う：現金払いは店舗ページだけにあり、/course/ の「お支払い方法」には無い"}
    o["rental"] = {"text": "ソックス・シューズ・タオルは一式無料レンタル（よくある質問）。/course/ と店舗ページの設備欄にはウェアも無料と表示されているが、よくある質問・店舗ページの説明は「" + WEAR_FAQ + "」",
                   "items": {"タオル": "無料", "シューズ": "無料"}, "src": FAQ}
    o["rental_memo"] = "公式の中でウェアが食い違う（無料レンタルの表示と、持参したウエアを預かる説明）。ウェアは items に入れていない"
    o["hold"] = ("公式の中で食い違う：料金プランの時間・回数（/course/ は75分・16回→18回、店舗ページは1回60分・16回／18回）、"
                 "支払い方法（現金払いは店舗ページだけ）、ウェアのレンタル（無料レンタルの表示と、持参したウエアを預かる説明）")
    if any(l == o["name"] + "【新規会員様募集停止中】" for l in L):
        o["notice"] = {"text": f"{o['name']}【新規会員様募集停止中】（公式の店舗一覧の表記）", "src": LIST}
    return o

def run(brand, cfgname):
    CFG = json.load(open(os.path.join(ROOT, f"docs/verify-2026/config/{cfgname}.json"), encoding="utf-8"))
    out = {"brand": brand, "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
    for p, u in sorted(CFG["stores"].items()):
        out["stores"][p] = store(u)
    # tomomi-2 1585976820086603887：料金表はコース名と金額だけ（分数・回数は書かない、「詳しい内容は店舗にご確認ください」を添える）／ウェアは店舗に要確認／支払いはクレジットカード・銀行振込・分割払い（現金は載せない）→ 公開候補
    _LB = {179685: "太ももダイエットプログラム 2ヶ月コース 179,685円（税込）", 221760: "リバウンド防止付プログラム（アフターフォロー6か月付） 221,760円（税込）", 44000: "トライアルプラン 月額44,000円（税込）"}
    for _o in out["stores"].values():
        _o.pop("hold", None)
        for _q in _o.get("plans") or []:
            if _q["price"] in _LB: _q["label"] = _LB[_q["price"]]
            _q["count"] = None; _q["minutes"] = None
        _o["plans_note"] = "詳しい内容は店舗にご確認ください"
        _o["minutes_omit_re"] = "."; _o["count_omit"] = True
        _o["minutes_omit_fix"] = "1回の分数と回数は書かない（コース名と金額だけ載せ、「詳しい内容は店舗にご確認ください」を添える）"
        _o["minutes_omit_memo"] = "時間（/course/ は75分、店舗ページは60分）と回数（16回／18回）が公式の中で食い違う"
        if _o.get("rental"):
            _o["rental"]["items"]["ウェア"] = "店舗に要確認"
            _o["rental"]["fix"] = "レンタルを「ウェア:店舗に要確認・シューズ:無料・タオル:無料」にそろえる（ウェアは無料レンタルの表示と、持参したウェアを預かる説明が公式の中で食い違う）"
        if _o.get("payment"):
            _o["payment"]["no_cards"] = "クレジットカード・銀行振込・分割払い"
            _o["payment"]["no_cards_reason"] = "現金は載せない：現金払いは店舗ページだけにあり /course/ に無い"
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official1/{brand}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for p, o in out["stores"].items():
        print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"][:20], "|", (o.get("notice") or {}).get("text", ""), o.get("address_memo", ""))

run("bconcept", "bconcept_g1")
run("bconcpt", "bconcpt_g1")
