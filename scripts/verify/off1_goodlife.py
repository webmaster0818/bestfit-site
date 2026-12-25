#!/usr/bin/env python3
"""GOODLIFE GYM（/gyms/goodlife/* と /gyms/goodlifegym/*）の公式の値を書き写す（区分①やり直し）。
公式：goodlifegym.jp（robots.txt は /wp-admin/ のみ Disallow）。goodlifegym は同じブランドの綴り違い slug（成増店1店）。
・店舗ページの店舗情報（営業時間：／定休日：／〒住所／アクセス（ある店だけ）／設備・サービス）。店名はパンくず（ホーム／店舗一覧／<店名>）
・店舗一覧 /store/ の店名・住所と食い違えば memo に両方
・料金：店舗ページの「タイプと通い方で選べる５つのコース」は画像だけ。通常店は料金ページ /price/ の文字（週1回コース・通い放題コースの4つ）
  ＋画像だけにある通い放題 49,800円（セミパーソナル・マンツーマンの両列にまたがる表示）。prime 店（西麻布・恵比寿広尾）は画像だけ（通い放題prime）
・1回の時間：料金ページのよくある質問「マンツーマンパーソナル50分。セミパーソナル40分。」
・入会金 33,000円・事務手数料 5,500円・体験料 3,300円：料金ページ「その他費用」。店ごとのキャンペーン（入会金22,000円OFF・体験無料など）は campaign
・支払い方法：店舗ページ「毎月のお支払い方法」
・レンタル：店舗ページの設備・サービスに「無料レンタルシューズ」がある店だけ シューズ:無料。料金ページの初回体験の流れに「ウェアやシューズは無料レンタルをご用意しております」とあるが、
  店舗ページの設備欄にウェアの記載が無いので items には入れず text に添えるだけ
使い方：python3 scripts/verify/off1_goodlife.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://goodlifegym.jp/"; PRICE = B + "price/"; LIST = B + "store/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def raw(u): return open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()
def num(x): return int(x.replace(",", "").replace("円", ""))
def zw(s): return s.replace("\u200b", "").strip()

PL = lines(PRICE); PS = " | ".join(PL)
m = re.search(r"週1回コース / 月4～5回 \| トレーニング方法 \| 料金（税込） \| セミパーソナルトレーニング \| ([\d,]+円) \| マンツーマンパーソナルトレーニング \| ([\d,]+円)", PS); assert m
w1s, w1m = m.groups()
m = re.search(r"通い放題コース / 何回でもOK \| トレーニング方法 \| 料金（税込） \| セミパーソナルトレーニング \| ([\d,]+円) \| マンツーマンパーソナルトレーニング \| ([\d,]+円)", PS); assert m
uls, ulm = m.groups()
assert "マンツーマンパーソナル50分。セミパーソナル40分。" in PL
MIN = "通い放題は公式の表に「人数限定」の表示（定員の意味。料金の条件ではないため label には入れない）。1回の時間はよくある質問「マンツーマンパーソナル50分。セミパーソナル40分。」"
IMG_N = "https://goodlifegym.jp/wp-content/uploads/2023/12/b787b0cfec470f3af69770e9b048d4a1-1024x339.jpg"
IMG_P = "https://goodlifegym.jp/wp-content/uploads/2024/01/481a4d023ff8a7617471a26b80e23925-1024x407.jpg"
def plans_normal():
    return [
        {"label": f"週1回コース（月4～5回分） セミパーソナルトレーニング {w1s}（税込・月額）", "count": None, "minutes": 40, "price": num(w1s), "src": PRICE, "memo": MIN},
        {"label": f"週1回コース（月4～5回分） マンツーマンパーソナルトレーニング {w1m}（税込・月額）", "count": None, "minutes": 50, "price": num(w1m), "src": PRICE, "memo": MIN},
        {"label": f"通い放題コース セミパーソナルトレーニング {uls}（税込・月額）", "count": None, "minutes": 40, "price": num(uls), "src": PRICE, "memo": MIN},
        {"label": f"通い放題コース マンツーマンパーソナルトレーニング {ulm}（税込・月額）", "count": None, "minutes": 50, "price": num(ulm), "src": PRICE, "memo": MIN},
        {"label": "通い放題 49,800円（税込・月額。セミパーソナル・マンツーマンの両列にまたがる表示）", "count": None, "minutes": None, "price": 49800, "src": IMG_N,
         "memo": f"画像から書き写し：{IMG_N}　料金ページの文字の表には無い（店舗ページの「５つのコース」の画像だけ）。画像に項目名の文字は無く、セミパーソナル・マンツーマン両方の列の下に1つの金額として表示"},
    ]
def plans_prime():
    mm = f"画像から書き写し：{IMG_P}　prime 店の店舗ページの「５つのコース」の画像だけ（料金ページの文字の表には通い放題prime の記載なし）"
    return [
        {"label": "週1回（月4～5回分） セミパーソナル 14,800円（税込・月額）", "count": None, "minutes": 40, "price": 14800, "src": IMG_P, "memo": mm + "　" + MIN},
        {"label": "週1回（月4～5回分） マンツーマン 24,800円（税込・月額）", "count": None, "minutes": 50, "price": 24800, "src": IMG_P, "memo": mm + "　" + MIN},
        {"label": "通い放題prime セミパーソナル 24,800円（税込・月額）", "count": None, "minutes": 40, "price": 24800, "src": IMG_P, "memo": mm + "　" + MIN},
        {"label": "通い放題prime マンツーマン 44,800円（税込・月額）", "count": None, "minutes": 50, "price": 44800, "src": IMG_P, "memo": mm + "　" + MIN},
        {"label": "通い放題prime 59,800円（税込・月額。セミパーソナル・マンツーマンの両列にまたがる表示）", "count": None, "minutes": None, "price": 59800, "src": IMG_P, "memo": mm + "。画像に項目名の文字は無く、両方の列の下に1つの金額として表示"},
    ]
m = re.search(r"入会金 \| ([\d,]+) \| 円（税込み） \| 事務手数料 \| ([\d,]+) \| 円（税込み） \| 体験料 \| ([\d,]+) \| 円（税込み）", PS); assert m
FEE = {"text": f"入会金 {m.group(1)}円（税込み）。事務手数料 {m.group(2)}円（税込み）", "prices": [num(m.group(1))], "src": PRICE}
TRIAL_P = num(m.group(3))
RENT_PRICE = "ウェアやシューズは無料レンタルをご用意しておりますので、手ぶらでもOKです。"
assert any(RENT_PRICE in l for l in PL)

# 店舗一覧：店名 → 住所
LL = lines(LIST); LST = {}
for i, l in enumerate(LL):
    if l == "ジムの詳細をみる":
        js = [j for j in range(i - 1, max(i - 7, 0), -1) if LL[j].endswith("店") or LL[j].startswith("prime")]
        if js: LST[LL[js[0]]] = " ".join(LL[js[0] + 1:i])
def akey(x):
    x = unicodedata.normalize("NFKC", x).replace("−", "-")
    for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目")
    x = re.sub(r"(\d+)丁目(\d+)番(\d+)号?", r"\1-\2-\3", x); x = re.sub(r"(\d+)丁目", r"\1-", x)
    m = re.search(r"([^\d\s-]{1,3})\s*(\d+(?:\s*-\s*\d+)*)", re.sub(r"^\s*(東京都|北海道|(?:京都|大阪)府|.{2,3}県)", "", re.sub(r"〒[\d-]+", "", x).strip()))
    return (m.group(1)[-1:], re.sub(r"\s", "", m.group(2))) if m else x

def store(u, ours_addr):
    L = lines(u); s = " | ".join(L); o = {"src": u, "price_src": u, "trial_src": PRICE}
    i = [j for j, l in enumerate(L) if l == "ホーム" and L[j - 1] in (L[j + 1], L[j + 2])]  # 見出し → パンくず（ホーム／(店舗一覧)／見出しと同じ店名）
    assert i, u; i = i[0]
    full = L[i - 1]; o["name"] = re.sub(r"^(グッドライフジム|GOODLIFE\s*GYM)[\s　]*", "", full)
    hi = [j for j, l in enumerate(L) if l.startswith("営業時間：")][0]
    o["hours"] = L[hi][len("営業時間："):].strip()
    assert L[hi + 1].startswith("定休日：")
    o["closed"] = L[hi + 1][len("定休日："):].strip() or None
    o["address"] = re.sub(r"^〒[\d\-]+\s*", "", L[hi + 2]).strip()
    k = hi + 3; o["access"] = ""
    if L[k] == "アクセス": o["access"] = re.sub(r"^[：:]\s*", "", zw(L[k + 1])); k += 2
    assert L[k] == "設備・サービス"; fac = zw(re.sub(r"^[：:]", "", zw(L[k + 1])))
    o["facility"] = fac
    # 一覧と照合
    ln = next((n for n in LST if n == o["name"] or n == o["name"] + "店"), None)
    if ln is None: ln = next((n for n, a in LST.items() if akey(a) == akey(o["address"])), None)
    if ln is None: o["name_memo"] = "店舗一覧 /store/ に同じ店名・住所の店が見つからない"
    else:
        if ln != o["name"]: o["name_memo"] = f"店舗一覧 /store/ の店名は「{ln}」、店舗ページのパンくずは「{full}」"
        if akey(LST[ln]) != akey(o["address"]):
            o["address_memo"] = f"公式の中で住所が食い違う：店舗ページは「{o['address']}」、店舗一覧 /store/ は「{LST[ln]}」。どちらが正しいかは決めていない"
            o["hold"] = "公式の中で住所が食い違う（店舗ページと店舗一覧）"
    if akey(ours_addr) != akey(o["address"]):
        # 当サイトの住所が公式の他の店のものか
        hit = [n for n, a in LST.items() if akey(a) == akey(ours_addr)]
        o["address_memo"] = (o.get("address_memo", "") + "　" + (f"当サイトの住所は公式の店舗一覧では「{hit[0]}」の住所" if hit else f"当サイトの住所（{ours_addr}）は公式の店舗ページ・店舗一覧・トップのどこにも無い（移転の可能性。公式の店舗ページは別の住所）")).strip()
    # 料金
    prime = "prime" in o["name"]
    h = raw(u)
    imgs = re.findall(r'src="(https://goodlifegym.jp/wp-content/uploads/[^"]+)"', h[h.find("５つのコース"):h.find("2分で分かる")])
    if prime: assert IMG_P in imgs, u
    else: assert IMG_N in imgs, u
    o["plans"] = plans_prime() if prime else plans_normal()
    o["fee"] = FEE
    o["trial"] = {"text": f"体験料 {TRIAL_P:,}円（税込み）", "prices": [TRIAL_P], "src": PRICE}
    pi = L.index("毎月のお支払い方法")
    o["payment"] = {"text": f"毎月のお支払い方法：{L[pi + 1]}{L[pi + 2]}", "kinds": [k for k, w in (("銀行振込", "銀行振込"), ("クレジットカード", "クレジットカード")) if w in L[pi + 1]], "src": u}
    if "無料レンタルシューズ" in fac:
        o["rental"] = {"text": f"店舗ページの設備・サービス：{fac}。料金ページ（初回体験の流れ）：「{RENT_PRICE}」", "items": {"シューズ": "無料"}, "src": u}
    else:
        o["rental"] = None
        o["rental_memo"] = f"店舗ページの設備・サービスにレンタルの記載なし（{fac}）。料金ページの初回体験の流れには「{RENT_PRICE}」（全店共通の文か、この店にも当てはまるかは書いていない）"
    if "キャンペーン実施中!" in L:
        a = L.index("キャンペーン実施中!"); b = L.index("お問い合わせ", a)
        t = "".join(L[a + 1:b]); t = re.sub(r"\s+", "", t)
        o["campaign"] = {"text": t, "src": u, "until": None}
    return o

def run(brand, cfgname):
    CFG = json.load(open(os.path.join(ROOT, f"docs/verify-2026/config/{cfgname}.json"), encoding="utf-8"))
    S = stores()
    out = {"brand": brand, "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
    for p, u in sorted(CFG["stores"].items()):
        out["stores"][p] = store(u, S[p].get("address", ""))
    # tomomi-2 1585976820086603887：通い放題は公式の画像に「人数限定」→ 料金表に添える
    for _o in [out["common"]] + list(out["stores"].values()):
        if _o.get("plans") is not None or _o is out["common"]: _o["plans_note"] = "通い放題は人数限定"
    json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official1/{brand}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for p, o in out["stores"].items():
        print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"][:40], "|", o["hours"], o["closed"], "|", [q["price"] for q in o["plans"]], "|", (o.get("campaign") or {}).get("text", "")[:40], "|", o.get("name_memo", ""), o.get("address_memo", ""))

run("goodlife", "goodlife_g1")
run("goodlifegym", "goodlifegym_g1")
