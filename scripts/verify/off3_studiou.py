#!/usr/bin/env python3
"""PERSONAL TRAINING STUDIO U（/gyms/studiou/*）の公式の値を書き写す（区分③やり直し）。
公式：p-studio-u.com/locations/ の店舗一覧から各店の公式サイトへ（調布本店・調布ANNEXは p-studio-u.com/facility/、他店は店舗ごとのドメイン）
各店の「店舗情報」（住所・アクセス・営業時間・定休日）と /price/（体験・入会金・月額・ビジター・支払い）を書き写す
・入会金 33,000円（当日入会で0円）。体験トレーニング 50分 5,500円。支払い：クレジットカード・PayPay・現金・銀行振込
使い方：python3 scripts/verify/off3_studiou.py <studiou の保存フォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]
def rd(p): return " | ".join(text(open(p, encoding="utf-8", errors="ignore").read()).split("\n"))
def num(x): return int(x.replace(",", ""))
MAIN = os.path.join(SRC, "pages"); P2 = os.path.join(SRC, "pages2")
ST = {"/gyms/studiou/chofu": ("https://p-studio-u.com", os.path.join(MAIN, "p-studio-u_com_facility_.html"), os.path.join(MAIN, "p-studio-u_com_price_.html"), "調布店"),
      "/gyms/studiou/chofuannex": ("https://p-studio-u.com", os.path.join(MAIN, "p-studio-u_com_facility_.html"), os.path.join(MAIN, "p-studio-u_com_price_.html"), "調布ANNEX店")}
for p, h in (("shinyurigaoka", "p-studio-u-shinyuri.com"), ("musashishinjou", "p-studio-u-musashishinjou.com"), ("sengawa", "p-studio-u-sengawa.com"), ("fuchu", "p-studio-u-fuchu.com"), ("mejiro", "p-studio-arg.com")):
    ST["/gyms/studiou/" + p] = ("https://" + h, os.path.join(P2, h + ".html"), os.path.join(P2, h + "-price.html"), None)
out = {"brand": "studiou", "list_url": "https://p-studio-u.com/locations/", "common": {"rental": None}, "stores": {}}
for p, (base, fp, pp, want) in sorted(ST.items()):
    s = rd(fp); pr = rd(pp)
    o = {"src": base + ("/facility/" if want else "/"), "price_src": base + "/price/"}
    pat = r"PERSONAL TRAINING STUDIO U (\S+店) \| 店舗情報 \| 住所 \| (?:〒[\d\-]+ )?(.+?) \| アクセス \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|"
    ms = [m for m in re.finditer(pat, s) if not want or m.group(1) == want]
    if not ms: o["status"] = "nostore"; o["memo"] = "店舗情報を読めない"; out["stores"][p] = o; continue
    m = ms[0]; o["name"], o["address"], o["access"], o["hours"] = m.group(1), m.group(2), m.group(3).replace(" | ", "／"), m.group(4)
    o["closed"] = None if "予約制" in m.group(5) else m.group(5)
    if p.endswith("/chofu"): o["name"] = "調布本店"; o["name_memo"] = "施設案内では「調布店」、公式の店舗一覧では「調布本店」"
    if "女性専用" in o["name"]: o["name_memo"] = "公式の店名は「" + o["name"] + "」（女性専用）"
    PL = []
    for c, per, tot in re.findall(r"コース名 \| 料金 \| 月(\d+)回 50分コース \| 一回あたり \| ([\d,]+) \| 円 \| \(税込\) \| 合計([\d,]+)円", pr):
        PL.append({"label": f"月{c}回 50分コース 月額{tot}円（1回{per}円・税込）", "count": int(c), "minutes": 50, "price": num(tot)})
    mv = re.search(r"ビジター \| 1回 50分 \| ([\d,]+) \| 円", pr)
    if mv: PL.append({"label": f"ビジター（都度）1回50分 {mv.group(1)}円（税込）", "count": 1, "minutes": 50, "price": num(mv.group(1))})
    o["plans"] = PL
    mf = re.search(r"入会金 \| 入会金 \| ([\d,]+) \| 円", pr)
    o["fee"] = {"text": f"入会金 {mf.group(1)}円（税込）。当日入会で0円", "prices": [num(mf.group(1)), 0], "fix": f"通常{mf.group(1)}円を主にし、「当日入会で0円」を添える"} if mf else None
    mt = re.search(r"体験トレーニング \| 50分 \| ([\d,]+) \| 円", pr)
    o["trial"] = {"text": f"体験トレーニング 50分 {mt.group(1)}円（税込）", "prices": [num(mt.group(1))]} if mt else None
    if "各種お支払い方法に対応" in pr:
        o["payment"] = {"text": "クレジットカード・キャッシュレス決済（PayPay）・現金・銀行振込", "kinds": ["クレジットカード", "PayPay", "現金", "銀行振込"]}
    else: o["payment"] = None
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/studiou.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", [(q["count"], q["price"]) for q in o.get("plans", [])], (o.get("fee") or {}).get("prices"), (o.get("trial") or {}).get("prices"), bool(o.get("payment")))
