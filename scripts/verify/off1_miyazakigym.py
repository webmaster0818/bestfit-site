#!/usr/bin/env python3
"""MIYAZAKI GYM（/gyms/miyazakigym/*）の公式の値を書き写す（区分①やり直し）。
公式：miyazaki-gym.jp（robots.txt は User-Agent: * Allow: /）。
・店舗ページ /shop/<店>/ の店舗情報（住所・アクセス・営業時間・定休日）。店名はパンくず（TOP／店舗一覧／<店名>）
・料金：店舗ページの「料金プラン」は全46店で同じ文字（月額プラン 60分・30分、入会金・体験）。/plan/ とも同じ
・90分プラン・回数券10回・月額プラン準備中の店舗の回数券8回は 特定商取引法に基づく表記 /tokusyoho/ にだけ記載
・支払い方法も /tokusyoho/ の「お支払い方法」（クレジットカード／銀行振込／分割払い（提携信販会社））
・レンタルの記載なし（よくある質問は「動きやすい上下のウェアをお持ちください。シューズは無くても大丈夫です。」だけ）→ None
・店舗一覧 /shop/ は店名だけ（住所なし）。店名が店舗ページと同じかを確かめる
使い方：python3 scripts/verify/off1_miyazakigym.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://miyazaki-gym.jp/"; PLAN = B + "plan/"; TOKU = B + "tokusyoho/"; FAQ = B + "faq/"; LIST = B + "shop/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/miyazakigym_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def num(x): return int(x.replace(",", "").replace("円", ""))

# 料金（/plan/ の文字。店舗ページの料金プラン欄と同じであることを下で確かめる）
PL_ = lines(PLAN)
def plan_seg(L):
    a = L.index("月額プラン"); b = L.index("無料体験レッスンを申し込む")
    return L[a:b]
SEG = plan_seg(PL_); SS = " | ".join(SEG)
def grab(pat):
    m = re.search(pat, SS); assert m, pat; return m
plans = []
m60 = grab(r"月額プラン \| 60分 \| 月額（税込） \| 1回あたり \| 月2回 \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 月4回 \| おすすめ \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 月8回 \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 月12回 \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 最低契約期間なし")
for c, (tot, per) in zip((2, 4, 8, 12), [(m60.group(i), m60.group(i + 1)) for i in (1, 3, 5, 7)]):
    plans.append({"label": f"月額プラン 60分 月{c}回 {tot}円（税込・1回あたり{per}円）", "count": c, "minutes": 60, "price": num(tot), "src": PLAN})
m30 = grab(r"30分 \| 月額（税込） \| 1回あたり \| 月4回 \| デイプラン \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 月4回 \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 月8回 \| ([\d,]+) \| 円 \| ([\d,]+) \| 円 \| 30分プランに対応していない店舗もございます。")
M30 = "公式：「30分プランに対応していない店舗もございます。詳しくはお問い合わせください。」"
plans.append({"label": f"月額プラン 30分 月4回 デイプラン {m30.group(1)}円（税込・1回あたり{m30.group(2)}円）", "count": 4, "minutes": 30, "price": num(m30.group(1)), "src": PLAN, "memo": M30 + "　デイプランは「平日の日中を中心にご利用いただく30分のプラン」"})
plans.append({"label": f"月額プラン 30分 月4回 {m30.group(3)}円（税込・1回あたり{m30.group(4)}円）", "count": 4, "minutes": 30, "price": num(m30.group(3)), "src": PLAN, "memo": M30})
plans.append({"label": f"月額プラン 30分 月8回 {m30.group(5)}円（税込・1回あたり{m30.group(6)}円）", "count": 8, "minutes": 30, "price": num(m30.group(5)), "src": PLAN, "memo": M30})
# 特商法表記の 回数券・90分
TK = lines(TOKU); TS = " | ".join(TK)
m = re.search(r"\| 回数券 10回 \| ([\d,]+)円（税込） \|", TS); assert m
plans.append({"label": f"回数券 10回 {m.group(1)}円（税込）", "count": 10, "minutes": None, "price": num(m.group(1)), "src": TOKU, "memo": "特定商取引法に基づく表記に記載（料金ページには「回数券・90分のプランもあります。体験時にご案内します。」）"})
m = re.search(r"\| 月額プラン準備中の店舗 \| 回数券 8回 ([\d,]+)円（税込・有効期限6か月） \|", TS); assert m
plans.append({"label": f"月額プラン準備中の店舗：回数券 8回 {m.group(1)}円（税込・1回8,800円・有効期限6か月）", "count": 8, "minutes": None, "price": num(m.group(1)), "src": TOKU, "memo": "料金ページ・店舗ページ：「※月額プラン準備中の店舗では、8回70,400円（1回8,800円・有効期限6か月）の回数券でご案内します。」どの店舗が準備中かの記載なし"})
for c, p in re.findall(r"\| 90分 月(\d+)回 \| ([\d,]+)円（税込）(?= \|)", TS):
    plans.append({"label": f"90分 月{c}回 {p}円（税込）", "count": int(c), "minutes": 90, "price": num(p), "src": TOKU, "memo": "特定商取引法に基づく表記に記載"})
assert len(plans) == 13, len(plans)

fm = grab(r"入会金 \| 体験当日のご入会で \| 0 \| 円 \| (後日のご入会は33,000円（税込）です。)")
FEE = {"text": "入会金 33,000円（税込）。体験当日のご入会で0円（後日のご入会は33,000円（税込））", "prices": [33000, 0], "src": PLAN}
assert "| 入会金 | 33,000円（税込）。体験当日にご入会の場合は0円 |" in TS
tm = grab(r"体験レッスン \| (60〜90分・お一人様1回) \| 0 \| 円 \| (カウンセリングを含みます。2回目以降は5,500円（税込）です。)")
TRIAL = {"text": f"体験レッスン（{tm.group(1)}）0円。{tm.group(2)}", "prices": [0], "src": PLAN}
pm = re.search(r"\| お支払い方法 \| ([^|]+) \|", TS.split("お支払い方法・時期", 1)[1]); assert pm
PAY = {"text": pm.group(1).strip(), "kinds": ["クレジットカード", "銀行振込", "分割・ローン"], "src": TOKU}
FAQL = lines(FAQ)
PAY["memo"] = "よくある質問：「" + FAQL[FAQL.index("分割払いはできますか。") + 1] + "」"
HM = re.search(r"営業時間の目安は ([^。]+)。", TS).group(0)

# 店舗一覧の店名
LL = lines(LIST); LNAMES = {l for l in LL if l.endswith("店")}

def store(u):
    L = lines(u); o = {"src": u, "price_src": u, "trial_src": u}
    assert plan_seg(L) == SEG, u  # 店舗ページの料金プラン欄は /plan/ と同じ文字
    t = L.index("TOP"); assert L[t + 1] == "店舗一覧"; o["name"] = L[t + 2]
    if o["name"] not in LNAMES: o["name_memo"] = "店舗一覧 /shop/ に同じ店名が見つからない"
    i = L.index("住所"); j = i + 1
    if re.fullmatch(r"〒[\d\-−ー‐]+", L[j]): j += 1
    o["address"] = re.sub(r"^〒[\d\-−ー‐]+\s*", "", L[j]).strip()
    note = L[j + 1:L.index("アクセス")]
    if note: o["address_memo"] = "店舗ページの住所の下に「" + "".join(note) + "」"
    a = L.index("アクセス"); tl = L.index("TEL", a)
    acc = []
    for l in L[a + 1:tl]:  # 「■市ヶ谷駅」「徒歩3分」のように駅名と分数が別の行のときは1つにまとめる（文字は変えない）
        if acc and acc[-1].endswith("駅") and "駅" not in l and re.search(r"徒歩", l): acc[-1] += " " + l
        else: acc.append(l)
    o["access"] = "／".join(acc)
    o["hours"] = L[L.index("営業時間") + 1]; o["hours_memo"] = "特定商取引法に基づく表記：「" + HM + "」"
    o["closed"] = L[L.index("定休日") + 1] if "定休日" in L else None
    # 食い違いの確認：ページタイトルの「駅徒歩N分」
    mt = re.search(r"（(\S+?)駅徒歩(\d+)分）", L[0])
    if mt:
        segs = re.split(r"[／。、]", unicodedata.normalize("NFKC", o["access"]))
        got = [g for sg in segs if mt.group(1) + "駅" in sg for g in re.findall(r"徒歩\s*(\d+)\s*分", sg)]
        if mt.group(2) not in got:
            o["access_memo"] = f"ページのタイトルは「{mt.group(1)}駅徒歩{mt.group(2)}分」。店舗情報のアクセス欄には{mt.group(1)}駅の徒歩分数の記載" + ("が " + "・".join(got) + "分" if got else "なし")
    o["plans"] = plans; o["fee"] = FEE; o["trial"] = dict(TRIAL, src=u); o["payment"] = PAY; o["rental"] = None
    return o

out = {"brand": "miyazakigym", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(u)
# tomomi-2 1585976820086603887：「月額プラン準備中の店舗：回数券8回」は一部の店だけの案内 → 料金表の行にせず注記。30分プラン非対応の店舗もある旨も添える
for _o in [out["common"]] + list(out["stores"].values()):
    for _q in _o.get("plans") or []:
        if _q["label"].startswith("月額プラン準備中の店舗"): _q["exclude"] = True; _q["hide"] = True
    if _o.get("plans") is not None or _o is out["common"]:
        _o["plans_note"] = "月額プラン準備中の店舗は回数券8回 70,400円（税込・有効期限6か月）。30分プランに対応していない店舗もあります"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/miyazakigym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"][:70], "|", o["hours"], o["closed"], "|", o.get("address_memo", ""), o.get("access_memo", ""), o.get("name_memo", ""))
