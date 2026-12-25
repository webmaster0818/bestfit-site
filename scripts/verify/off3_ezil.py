#!/usr/bin/env python3
"""EZIL（/gyms/ezil/*）の公式の値を書き写す（区分③やり直し）。
公式：www.ezil.jp。各スタジオページ（住所・最寄駅・営業時間・休業日）、/pricing（料金・入会金）、/trial（体験・レンタル）。
・入会金55,000円。新規コース 16回288,000円〜100回1,500,000円、継続コース 16回272,000円〜（いずれも1回75分・税込）
・体験トレーニング75分 11,000円。ウェア・シューズ・タオルのレンタルあり（料金の記載なし）。支払い方法の記載は公式に無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.ezil.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("www_ezil_jp_pricing.html")
def num(x): return int(x.replace(",", ""))
PL = []
new = pr[pr.find("16回コース | ¥288,000"):pr.find("継続コース | 更新費用無料")]; cont = pr[pr.find("継続コース | 更新費用無料"):pr.find("ご入会後の途中解約")]
for lab, seg in (("新規", new), ("継続", cont)):
    for c, p in re.findall(r"(\d+)回コース \| ¥([\d,]+)", seg):
        PL.append({"label": f"{lab}{c}回コース {p}円（1回75分・税込）", "count": int(c), "minutes": 75, "price": num(p)})
out = {"brand": "ezil", "list_url": B + "studios", "common": {"price_src": B + "pricing", "plans": PL,
    "fee": {"text": "入会金55,000円（税込）。継続コースは更新費用無料", "prices": [55000]},
    "trial": {"text": "体験トレーニング（75分）11,000円（税込）", "prices": [11000]}, "trial_src": B + "trial",
    "payment": None, "payment_src": B + "pricing",
    "rental": {"text": "ウェア・シューズ・タオルのレンタルあり（料金の記載なし）", "items": {"ウェア": "あり", "シューズ": "あり", "タオル": "あり"}}},
    "stores": {}}
MAP = {"ginza": "ginzashimbashi", "shinjuku": "shinjuku", "shibuya": "shibuya", "honmachi": "osaka", "fukuoka": "fukuoka"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/ezil.json"), encoding="utf-8"))["stores"]):
    k = MAP[p.split("/")[-1]]; s = rd(f"www_ezil_jp_studios_{k}.html")
    m = re.search(r"(\S+スタジオ) \| EZIL（エジル）|\| ([^|]+スタジオ(?: 本店 / 別館)?) \| EZIL（エジル）", s)
    nm = re.search(r"\| 無料カウンセリング \| ([^|]+?スタジオ(?: 本店 / 別館)?) \| EZIL", s).group(1)
    a = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| (?:\(※[^)]*\) \| )?Googleマップ", s)
    st = re.search(r"最寄駅 \| (.+?) \| 営業時間 \| (.+?) \| 休業日 \| (.+?) \|", s)
    acc = "／".join(dict.fromkeys(re.sub(r"\s+", " ", x).strip() for x in re.findall(r"([^|]+?駅[^|]*?徒歩[^|]+)", st.group(1))))
    o = {"src": B + "studios/" + k, "name": nm, "address": a.group(1) + " " + a.group(2), "access": acc, "hours": st.group(2), "closed": st.group(3)}
    if k == "ginzashimbashi": o["address_memo"] = "公式は「パトリアタワー1401号室(本店),701号室 (別館)」。当サイトの701号室は別館"; o["name_memo"] = "公式は1ページで本店（1401号室）と別館（701号室）を案内。当サイトの住所は別館"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/ezil.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"][:6], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
