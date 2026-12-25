#!/usr/bin/env python3
"""パーソナルジム LIMIT（/gyms/limit/*）の公式の値を書き写す（区分③やり直し）。
公式：limit-fitness.com。トップ＝目黒店ページ、/musashikoyama/・/fuchu/・/meguro-annex/ が各店ページ。
料金・体験・入会金・支払いは各店ページに同じ表（店ごとに同一であることを assert で確認）。
・体験 TRIALプラン 1回60分 0円。入会金 ¥15,000（税込16,500）
・マンスリー：ライト40分 月4/6/8回、スタンダード60分 月4/6/8回（税込）。ダイエット・プラン：フルチェンジ／プレミアム（税込・月額）
・白金高輪店は公式の店舗一覧（目黒・目黒アネックス・府中・武蔵小山）に無い。当サイトの住所（白金3-9-8）は公式のどの店舗ページにも無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://limit-fitness.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
PAGES = {"": "limit-fitness_com_.html", "musashikoyama/": "limit-fitness_com_musashikoyama_.html", "fuchu/": "limit-fitness_com_fuchu_.html", "meguro-annex/": "limit-fitness_com_meguro-annex_.html"}
T = {k: rd(v) for k, v in PAGES.items()}
def seg(s): return s[s.find("カウンセリング・体験トレーニング・入会金"):s.find("分割払いにもご対応")]
P0 = seg(T[""])
for k in PAGES: assert seg(T[k]) == P0, k
num = lambda x: int(x.replace(",", ""))
PL = []
lite = P0[P0.find("ライト 40分"):P0.find("スタンダード 60分")]; std = P0[P0.find("スタンダード 60分"):P0.find("ダイエット・プラン")]
for lab, mins, sg in (("ライト 40分", 40, lite), ("スタンダード 60分", 60, std)):
    for c, ex, inc in re.findall(r"月(\d+)回 \| ¥([\d,]+) \| \(税込([\d,]+)円?\)", sg):
        PL.append({"label": f"マンスリー・プラン {lab} 月{c}回 ¥{ex}（税込{inc}円）/月", "count": int(c), "minutes": mins, "price": num(inc)})
for w, nm, per, ex, inc in re.findall(r"(週\d回/60分) \| (\S+コース) \| (2ヶ月\d+回〜) \| ¥([\d,]+) \| \(税込([\d,]+)\)/月", P0):
    PL.append({"label": f"ダイエット・プラン {nm}（{w}・{per}）¥{ex}（税込{inc}円）/月", "count": None, "minutes": 60, "price": num(inc), "memo": "公式は月額表示（2ヶ月の総額の記載なし）"})
assert len(PL) == 8, PL
assert all("TRIALプラン | 1回 | 60 | 分 | 0 | 円" in T[k] for k in T) and "入会金 | ¥15,000 | (税込16,500)" in P0
pay_txt = "銀行振込（お振込み口座は各店舗にてご案内）／クレジットカード／キャッシュレス決済 PayPay / LINE pay / Alipay／分割払い（月々4,000円〜、最大36回払い）"
assert "銀行振込 | ※お振込み口座は各店舗にてご案内いたします。 | クレジットカード | キャッシュレス決済 | PayPay / LINE pay / Alipay | 分割払い | 月々4,000円〜分割払い" in P0
out = {"brand": "limit", "list_url": B, "common": {
    "price_src": B, "plans": PL,
    "fee": {"text": "入会金 ¥15,000（税込16,500）", "prices": [16500]},
    "trial": {"text": "体験トレーニング TRIALプラン 1回60分 0円（無料カウンセリング・体験トレーニング無料）", "prices": [0], "src": B}, "trial_src": B,
    "payment": {"text": pay_txt, "kinds": ["銀行振込", "クレジットカード", "PayPay", "LINE Pay", "Alipay", "分割・ローン"], "src": B,
                "memo": "店舗情報欄は「お振込・クレジットカード・ローン」。同じページのFAQは「毎月、口座振替かカードの自動引き落としでの決済になりますので分割はございません」と書いており、公式の中で食い違う"},
    "payment_src": B, "rental": None, "rental_src": B},
    "stores": {}}
MAP = {"/gyms/limit/meguro": "", "/gyms/limit/musako": "musashikoyama/", "/gyms/limit/fuchu": "fuchu/"}
names = re.findall(r"\| 店舗 \| ((?:目黒|府中|武蔵小山)\S*店) \| ((?:目黒|府中|武蔵小山)\S*店) \| ((?:目黒|府中|武蔵小山)\S*店) \| ((?:目黒|府中|武蔵小山)\S*店) \|", T[""])[0]
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/limit.json"), encoding="utf-8"))["stores"]):
    if p not in MAP:
        out["stores"][p] = {"status": "closed", "src": B, "evidence": "公式の店舗一覧：" + "・".join(names),
                            "memo": "公式トップのメニュー・お問い合わせの店舗選択（目黒店・目黒アネックス店・武蔵小山店・府中店）に白金高輪店が無い。当サイトの住所（港区白金3-9-8 鈴木ビル202）は公式の4店舗ページのどれにも無い（目黒ANNEX店は上大崎2-13-1 グリーンビュー白金401）。閉店の告知は保存したページに無い（2026-12-25確認）"}
        continue
    k = MAP[p]; s = T[k]
    m = re.search(r"店舗情報 \| 店舗 \| パーソナルジムLIMIT\s(\S+店) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| アクセス \| (.+?) \| 電話番号", s)
    o = {"src": B + k, "name": m.group(1), "address": m.group(2).replace(" | ", " "), "hours": m.group(3), "closed": None, "access": m.group(4).replace(" | ", "／")}
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/limit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("evidence", ""))
