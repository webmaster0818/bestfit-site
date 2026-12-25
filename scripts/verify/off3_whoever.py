#!/usr/bin/env python3
"""WHOEVER（/gyms/whoever/*）の公式の値を書き写す（区分③やり直し）。
公式：www.whoever.jp。各店ページ（/shop/<店>/）の店舗情報、/course/（全店共通のコース料金）、/flow/（体験・支払い）。
・コース（各回75分＝トレーニング60分）：ベリーショート 8回114,400円／クイックダイエット 16回198,000円・24回290,400円
  スタンダードボディメイク（105分）16回290,400円・24回422,400円。延長チケット 4回50,600円〜32回369,600円（税込）
・入会金 通常33,000円（当日入会の場合に限り無料）。体験レッスン 5,000円（/flow/）、ページ下部に「今なら体験＆入会金0円」（期限の記載なし）
・支払い：お振込み・クレジットカード払い、分割は相談（/flow/）。レンタル：ハンドタオル・バスタオル・レンタルウェアを料金に含む
・注意：各ページの末尾にポップアップ用の非表示ブロック（sgpb popup 9822）があり、別の料金（ベリーショート92,400円・入会金55,000円など）が入っている。
  画面の本文ではないため採らない（本文の料金表を公式の値とする）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.whoever.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def num(x): return int(x.replace(",", ""))
c = rd("www_whoever_jp_course_.html")
main = c[c.find("全ての店舗共通のコースメニューです"):c.find("WHOEVER ✕ 筋肉食堂DELIコラボコースはこちら")]
PL = []
for m in re.finditer(r"(ベリーショートコース|クイックダイエットコース|スタンダードボディメイクコース) (\d+)分", main):
    seg = main[m.end():]; nxt = re.search(r"(ベリーショートコース|クイックダイエットコース|スタンダードボディメイクコース) \d+分", seg)
    seg = seg[:nxt.start()] if nxt else seg
    for mo, cnt, tax in re.findall(r"(\d+)ヶ月 / 全(\d+)回コース \| コース料金 \| [\d,]+円 \| （税込([\d,]+)円）", seg):
        PL.append({"label": f"{m.group(1)}（{m.group(2)}分・{mo}ヶ月/全{cnt}回）税込{tax}円", "count": int(cnt), "minutes": int(m.group(2)), "price": num(tax)})
t = c[c.find("延長チケット"):]; t = t[:t.find("※各コース15分間")]
for cnt, tax in re.findall(r"(\d+)回チケット \| [\d,]+ \| 円 \| （税込([\d,]+)円）", t):
    PL.append({"label": f"延長{cnt}回チケット 税込{tax}円（コース終了後の会員向け）", "count": int(cnt), "minutes": None, "price": num(tax)})
out = {"brand": "whoever", "list_url": B + "shop/", "common": {"price_src": B + "course/", "plans": PL,
    "fee": {"text": "入会金 通常33,000円（税込）。当日入会の場合に限り無料", "prices": [33000, 0], "fix": "通常33,000円を主にし、「当日入会で無料」を添える"},
    "trial": {"text": "体験レッスン 5,000円（税込）。ページ下部に「今なら体験＆入会金0円」の案内（期限の記載なし）", "prices": [5000, 0], "src": B + "flow/",
              "fix": "通常5,000円を主にし、「キャンペーン中：体験0円（期限の記載なし・2026-12-25確認）」を添える"},
    "payment": {"text": "お振込み・クレジットカード払い。分割でのお支払いも相談可（/flow/）", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"]}, "payment_src": B + "flow/",
    "rental": {"text": "料金にハンドタオル・バスタオル・レンタルウェアを含む（シューズの記載なし）", "items": {"ウェア": "無料", "タオル": "無料"}},
    "campaign": {"text": "今なら体験＆入会金0円（期限の記載なし）", "src": B}},
    "stores": {}}
MAP = {"tsunashima": ("tsunashima", "WHOEVER 綱島店"), "yokohama": ("yokohama", "WHOEVER 横浜店"), "shinyokohama": ("shin-yokohama", "WHOEVER 新横浜店"),
       "kosugi": ("musashi-kosugi", "WHOEVER 武蔵小杉１号店"), "kosugi2": ("musashi-kosugi", "WHOEVER 武蔵小杉２号店")}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/whoever.json"), encoding="utf-8"))["stores"]):
    pg, nm = MAP[p.split("/")[-1]]; s = rd(f"www_whoever_jp_shop_{pg}_.html")
    s2 = s.replace("1号店", "１号店").replace("2号店", "２号店")
    m = re.search(re.escape(nm) + r" \| ([^|]+?[都道府県][^|]+) \| ([^|]+) \| アクセス \| (.+?) \| 営業時間 \| ([^|]+) \|", s2)
    if not m: print("NG", p); continue
    out["stores"][p] = {"src": B + f"shop/{pg}/", "name": nm.replace("１", "1").replace("２", "2").replace("WHOEVER ", ""), "address": m.group(1) + " " + m.group(2).replace("\u3000", " "),
                        "access": m.group(3).replace(" | ", "／"), "hours": m.group(4), "closed": None}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/whoever.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["count"], q["minutes"], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"])
