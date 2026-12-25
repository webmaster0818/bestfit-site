#!/usr/bin/env python3
"""UNDEUX SUPERBODY（/gyms/undeux/*）の公式の値を書き写す（区分①やり直し）。
公式：www.diet-undeux.jp。スタジオページ /studio/<店>/ の末尾の店舗情報（店舗名・住所・営業時間・定休日・アクセス）、
料金表（スタンダードプラン DAY会員／ALL会員 月2・4・8回、コミットプラン月6回。店ごとに金額が違う）、よくある質問（1回50分・支払い方法）、
体験トレーニング（約60分）0円、サービス内容（レンタルシューズ・ウェア・タオル）。
スタジオ一覧 /studio/ にも店名・住所・アクセス → 店舗ページと食い違えば address_memo / access_memo に両方。
・入会金は公式（店舗ページ・料金ページ・よくある質問）に記載なし → fee は None
・カード名は料金ページ /price/ の「お支払い方法」（全店共通の記載）から
・銀座Annexスタジオのページは /studio/shimbashi/（/studio/ginza-annex/ はトップへ302）
使い方：python3 scripts/verify/off1_undeux.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://www.diet-undeux.jp/"; PRICE = B + "price/"; LIST = B + "studio/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/undeux_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def num(x): return int(x.replace(",", "").replace("円", ""))

# 料金ページの支払い方法（カード名）
PS = " | ".join(lines(PRICE))
m = re.search(r"\| お支払い方法 \| ([^|]+) \|", PS)
PAY_PRICE = m.group(1).strip() if m else ""

# スタジオ一覧：店名 → (住所, アクセス)
LL = lines(LIST); SL = {}
for i, l in enumerate(LL):
    if l.endswith("スタジオ") and i + 2 < len(LL) and re.match(r"(東京都|北海道|(?:京都|大阪)府|.{2,3}県).*\d", LL[i + 1]) and l not in SL:
        SL[l] = (LL[i + 1], LL[i + 2])

def akey(x):
    x = unicodedata.normalize("NFKC", x).replace("−", "-")
    for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目")
    x = re.sub(r"(\d+)丁目(\d+)番(\d+)号?", r"\1-\2-\3", x); x = re.sub(r"(\d+)丁目", r"\1-", x)
    m = re.search(r"([^\d\s-]{1,3})\s*(\d+(?:\s*-\s*\d+)*)", re.sub(r"^.*?[都道府県]", "", x))
    return (m.group(1)[-2:], re.sub(r"\s", "", m.group(2))) if m else x

def after(L, lbl):
    idx = [i for i, l in enumerate(L) if l == lbl and i + 1 < len(L)]
    return L[idx[-1] + 1] if idx else ""

def store(u):
    L = lines(u); s = " | ".join(L); o = {"src": u, "price_src": u}
    full = after(L, "店舗名")
    nm = re.sub(r"^UNDEUX SUPERBODY\s*", "", full).strip()
    paren = re.search(r"（[^）]*）", nm)
    o["name"] = re.sub(r"（[^）]*）", "", nm).strip()
    if paren: o["name_memo"] = f"公式の店舗情報の店舗名は「{full}」（括弧内は最寄駅の案内）"
    o["address"] = after(L, "住所")
    o["hours"] = after(L, "営業時間")
    if "※平日を中心に9:00開店となる場合がございます。" in L: o["hours_memo"] = "店舗ページに「※平日を中心に9:00開店となる場合がございます。」"
    o["closed"] = after(L, "定休日") or None
    o["access"] = after(L, "アクセス")
    # 食い違いの確認：スタジオ一覧・ページ冒頭の「駅徒歩N分」
    am = []; amemo = []
    lk = SL.get(o["name"]) or next((v for v in SL.values() if akey(v[0]) == akey(o["address"])), None)
    if lk and o["name"] not in SL:
        ln = [k for k, v in SL.items() if v == lk][0]
        o["name_memo"] = (o.get("name_memo", "") + f"　公式の中で店名の表記が2通り：スタジオ一覧・トップは「{ln}」、店舗ページの店舗情報は「{o['name']}」。name には一覧の表記を入れた（どちらが正式かは決めていない）").strip()
        o["name"] = ln
    if lk:
        if akey(lk[0]) != akey(o["address"]):
            o["address_memo"] = f"公式の中で住所が食い違う：店舗ページは「{o['address']}」、スタジオ一覧（/studio/）は「{lk[0]}」。どちらが正しいかは決めていない"
            o["hold"] = "公式の中で住所が食い違う（店舗ページとスタジオ一覧）"
        elif unicodedata.normalize("NFKC", lk[0]).replace(" ", "") != unicodedata.normalize("NFKC", o["address"]).replace(" ", ""):
            o["address_memo"] = f"番地は同じ。建物名・階の表記はスタジオ一覧（/studio/）では「{lk[0]}」"
        if unicodedata.normalize("NFKC", lk[1]).replace(" ", "") != unicodedata.normalize("NFKC", o["access"]).replace(" ", ""):
            amemo.append(f"スタジオ一覧のアクセスは「{lk[1]}」")
    else: amemo.append("スタジオ一覧に同じ店名が見つからない")
    mins = [int(x) for x in re.findall(r"徒歩\s*約?\s*(\d+)\s*分", unicodedata.normalize("NFKC", o["access"]))]
    hero = re.search(r"\| 駅徒歩 \| (\d+) \| 分", s)
    if hero and mins and int(hero.group(1)) not in mins: amemo.append(f"ページ冒頭の表示は「駅徒歩{hero.group(1)}分」")
    tag = [l for l in L[L.index("電話番号"):] if re.fullmatch(r"駅徒歩\s*\S+分", l)][:1] if "電話番号" in L else []
    if tag and mins and int(unicodedata.normalize("NFKC", tag[0])[3:-1]) not in mins: amemo.append(f"店舗情報の下の特徴タグは「{tag[0]}」")
    if amemo: o["access_memo"] = "公式の中で徒歩分数等が食い違う：店舗情報のアクセスは「" + o["access"] + "」、" + "・".join(amemo)
    # 料金表
    PL = []; mn = 50 if "1回50分間のマンツーマントレーニングです。" in s else None
    for c, day, all_ in re.findall(r"\| 月(\d)回プラン \| ([^|]+?) \| ([^|]+?) \|", s):
        c = int(c); day = day.strip(); all_ = all_.strip()
        if c == 6:
            if re.fullmatch(r"[\d,]+円", day):
                PL.append({"label": f"コミットプラン 月6回 {day}（税込・8時~22時・1回50分・栄養士サポート・宅配食30食つき）", "count": 6, "minutes": 50, "price": num(day)})
            continue
        if re.fullmatch(r"[\d,]+円", day):
            PL.append({"label": f"スタンダードプラン DAY会員（平日9時~18時） 月{c}回 {day}（税込）", "count": c, "minutes": mn, "price": num(day)})
        if re.fullmatch(r"[\d,]+円", all_):
            PL.append({"label": f"スタンダードプラン ALL会員（8時~22時） 月{c}回 {all_}（税込）", "count": c, "minutes": mn, "price": num(all_)})
    o["plans"] = PL
    if mn: o["plans_memo"] = "1回50分はよくある質問「1回50分間のマンツーマントレーニングです。（お着替え、有酸素運動などの時間は含みません）」"
    o["fee"] = None
    tm = re.search(r"\| 体験トレーニング\(約(\d+)分\) \| 0円", s)
    o["trial"] = {"text": f"体験トレーニング（約{tm.group(1)}分）0円（初めての方に限ります）。カウンセリング（約30分）は無料" if tm else "無料体験", "prices": [0], "src": u} if tm or "無料体験" in s else None
    o["trial_src"] = u
    if "お支払い方法は、「クレジットカード」または「口座振替」からお選びいただけます。" in L:
        own = after(L, "お支払い方法")  # 武蔵小杉など店舗情報にカード名がある店
        o["payment"] = {"text": "「クレジットカード」または「口座振替」（よくある質問）。" + (f"店舗情報：口座振替／{L[L.index('お支払い方法', L.index('電話番号')) + 2]}" if own == "口座振替" and "電話番号" in L else f"料金ページ：{PAY_PRICE}"),
                        "kinds": ["クレジットカード", "口座振替"], "src": u if own == "口座振替" else PRICE}
    else: o["payment"] = None
    o["rental"] = {"text": "レンタルシューズ・ウェア・タオル（店舗ページのサービス内容。レンタル0円）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": u} \
        if ("レンタルシューズ、ウェア、タオル" in s or "レンタルシューズ・ウェア・タオル" in s) and re.search(r"\| レンタル \| 0 \| 円", s) else None
    return o

out = {"brand": "undeux", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    out["stores"][p] = store(u)
os.makedirs(os.path.join(ROOT, "docs/verify-2026/official1"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/undeux.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], o["closed"], "|", [q["price"] for q in o["plans"]], "|", (o["payment"] or {}).get("text", "")[:40], "|", o.get("address_memo", ""), o.get("access_memo", ""))
