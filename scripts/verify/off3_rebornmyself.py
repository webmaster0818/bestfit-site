#!/usr/bin/env python3
"""Reborn myself（/gyms/rebornmyself/*）の公式の値を書き写す（区分③やり直し）。
公式：reborn-myself.com。トップの「貴女のお近くのスタジオ」に3店の住所・最寄り・営業時間。
料金：/price_umeda/（梅田店）、/price/（梅田店以外＝京都駅店・大濠公園店。/price/ に「梅田店の料金表はこちら」、/price_umeda/ に「大濠公園店の料金表はこちら」→/price/）
・ダイエットプラン（週2回45分＋食事指導）：梅田 16回184,800円／24回250,800円、他 16回202,400円／24回277,200円
・チケットプラン（45分・食事指導なし）フルタイム8/16/24回 92,400／176,000／250,800円、デイタイム 83,600／158,400／224,400円（両ページ同額）
・入会金22,000円。体験トレーニング0円（初回限定）。お試しコース4回29,800円（梅田店・大濠公園店限定「今だけ」）→キャンペーン
・支払い：FAQ「カード決済、お振込み、分割払いの3種類」。ウェア・タオル無料貸出（FAQ）、シューズの用意も不要（/flow/）
・トップの「アクセスMAP」リンク先 fukusen.biz/shapes/<店>/ は営業時間・最寄り駅がトップと食い違う → memo に両方（値はトップを採る）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; T = "https://reborn-myself.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("reborn-myself_com_.html"); fq = rd("reborn-myself_com_faq_.html"); fl = rd("reborn-myself_com_flow_.html")
def num(x): return int(x.replace(",", ""))
def plans(pg):
    s = rd(pg); out = []
    d = re.search(r"16回合計([\d,]+)円 \| \(税込\) \| 1回あたり[\d,]+円 \| \(税込\) \| 24回合計([\d,]+)円", s)
    out.append({"label": f"ダイエットプラン ショートコース（2ヶ月）16回 {d.group(1)}円（週2回45分＋食事指導・税込）", "count": 16, "minutes": 45, "price": num(d.group(1))})
    out.append({"label": f"ダイエットプラン ベーシックコース（3ヶ月）24回 {d.group(2)}円（週2回45分＋食事指導・税込）", "count": 24, "minutes": 45, "price": num(d.group(2))})
    t = s[s.find("フルタイムチケット | デイタイムチケット"):s.find("※デイタイムチケット")]
    for c, full, day in re.findall(r"(\d+)回 \| 1回あたり[\d,]+円 \| \(税込\) \| \d+回合計([\d,]+)円 \| \(税込\) \| 1回あたり[\d,]+円 \| \(税込\) \| \d+回合計([\d,]+)円", t):
        out.append({"label": f"チケットプラン フルタイムチケット {c}回 {full}円（45分・食事指導なし・税込）", "count": int(c), "minutes": 45, "price": num(full)})
        out.append({"label": f"チケットプラン デイタイムチケット {c}回 {day}円（45分・食事指導なし・平日12～16時・税込）", "count": int(c), "minutes": 45, "price": num(day)})
    assert "入会金 | 22,000円 | (税込)" in s and "体験トレーニング | ０円（初回限定）" in s and "4回合計29,800円(税込)" in s
    return out
assert "カード決済、お振込み、分割払いの3種類からお選びいただけます" in fq
assert "ウェア、タオルなどは無料でお貸出し" in fq and "タオルやシューズのご用意も不要" in fl
CP = {"text": "お試しコース トレーニング4回（食事指導あり）4回合計29,800円（税込・1回あたり7,450円）。梅田店、大濠公園店限定で「今だけ」実施中", "src": T + "price/", "until": None}
out = {"brand": "rebornmyself", "list_url": T, "common": {
    "fee": {"text": "入会金22,000円（税込）", "prices": [22000]},
    "trial": {"text": "無料カウンセリング・体験トレーニング０円（初回限定）", "prices": [0], "src": T + "price/"}, "trial_src": T + "price/",
    "payment": {"text": "カード決済、お振込み、分割払いの3種類からお選びいただけます（Q＆A）", "kinds": ["クレジットカード", "銀行振込", "分割・ローン"]}, "payment_src": T + "faq/",
    "rental": {"text": "トレーニング時はウェア、タオルなどは無料でお貸出し（Q＆A）。タオルやシューズのご用意も不要（予約＆体験の流れ）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": T + "faq/"}},
    "stores": {}}
st = top[top.find("貴女のお近くのスタジオ"):top.find("| STAFF |")]
FK = {"umeda": ("梅田店", "price_umeda", "umeda"), "kyoto": ("京都駅店", "price", "kyotoekimae"), "ohorikouen": ("大濠公園店", "price", "ohorikouen")}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/rebornmyself.json"), encoding="utf-8"))["stores"]):
    n, pg, fk = FK[p.split("/")[-1]]
    m = re.search(r"\| " + n + r" \| (.+?) \| [\d\-]{10,13} \| (.+?) \| 〒[\d\-]+ \| (.+?) \| アクセスMAP", st)
    acc, hrs, addr = m.groups()
    cl = re.search(r"定休日：(\S+)", hrs)
    hours = re.sub(r" \| 定休日：\S+", "", hrs).replace(" | ", " ")
    f = rd(f"fukusen_biz_shapes_{fk}_.html"); f = f[f.find("店舗情報"):f.find("| WEB", f.find("店舗情報"))]
    fh = re.search(r"営業時間 \| (.+?) \| 最寄り駅", f).group(1).replace(" | ", " "); fa = re.search(r"最寄り駅 \| (.+)$", f).group(1).strip(" |").replace(" | ", " ")
    o = {"src": T, "name": n, "address": addr, "access": re.sub(r"\s+", " ", acc), "hours": hours, "closed": cl.group(1) if cl else None,
         "price_src": T + pg + "/", "plans": plans(f"reborn-myself_com_{pg}_.html"),
         "hours_memo": f"公式トップの店舗欄は「{hours}」{'・定休日：' + cl.group(1) if cl else '（定休日の記載なし）'}。トップの『アクセスMAP』リンク先（fukusen.biz/shapes/{fk}/）は「{fh}」で食い違う",
         "access_memo": f"公式トップの店舗欄は最寄り1駅のみ。『アクセスMAP』リンク先（fukusen.biz/shapes/{fk}/）の最寄り駅：{fa}"}
    if n in ("梅田店", "大濠公園店"): o["campaign"] = CP
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rebornmyself.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
    for q in o["plans"]: print("   ", q["label"], q["price"])
    print("   ", o["hours_memo"]); print("   ", o["access_memo"])
