#!/usr/bin/env python3
"""OXWM オキシウム（/gyms/oxwm/*）の公式の値を書き写す（区分③やり直し）。
公式：oxwm.net。全ページ共通のフッターに店舗（新御徒町・東日本橋・千駄ヶ谷の住所、上目黒5丁目店は「住所は掲載しておりません」）。
・料金（/course/personal/）：基本2ヶ月コース 週1回45分×8回「月額 ¥40,000（税込）」／週1回60分×8回「月額 ¥48,000（税込）」。表記どおり書き写す
・レンタルウェア・タオル・シャワー 無料貸出。営業時間は「お問い合わせ時間 9時から23時（年中無休）」のみで店の営業時間の記載なし
・入会金・体験料金・支払い方法の記載なし（「無料カウンセリング・体験トレーニング」の申込案内のみ）
・お知らせ：2024/04/01 上野店→新御徒町店へ移転、2024/03/01 世田谷公園店→上目黒５丁目店へ移転
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://oxwm.net/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
s = rd("oxwm_net_.html"); c = rd("oxwm_net_course_personal_.html")
ST = {m.group(1): m.group(2) for m in re.finditer(r"\| (\S+店) \| 〒 \| [\d\-]+ \| ([^|]+) \| Google Map", s)}
PL = [{"label": f"基本2ヶ月コース 週1回{mi}分×8回 月額{p}円（税込）", "count": 8, "minutes": int(mi), "price": int(p.replace(",", ""))} for mi, p in re.findall(r"週1回 \| (\d+) \| 分 x 8回 \| 月額 \| ¥ \| ([\d,]+)", c)]
out = {"brand": "oxwm", "list_url": B, "common": {"price_src": B + "course/personal/", "plans": PL,
    "plans_memo": "公式は2ヶ月・8回のコースに「月額」と表記。当サイトの96,000円は月額48,000円×2ヶ月に当たる可能性があるが、公式に総額の記載はない",
    "fee": None, "trial": None, "trial_src": B + "first/", "payment": None, "payment_src": B + "course/personal/",
    "rental": {"text": "レンタルウェア・タオル・シャワー 無料貸出", "items": {"ウェア": "無料", "タオル": "無料"}}},
    "stores": {}}
MAP = {"nihonbashi": "東日本橋店", "ueno": "新御徒町店", "sendagaya": "千駄ヶ谷店", "setagaya": "上目黒5丁目店"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/oxwm.json"), encoding="utf-8"))["stores"]):
    n = MAP[p.split("/")[-1]]
    o = {"src": B, "name": n, "address": ST.get(n, ""), "access": None, "hours": None, "closed": None,
         "hours_memo": "公式はお問い合わせ時間（9時から23時・年中無休）のみ"}
    if n == "上目黒5丁目店":
        o["address_memo"] = "公式は「完全予約制の隠れ家ジムのため、住所は掲載しておりません」"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/oxwm.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(ST, [(q["minutes"], q["price"]) for q in PL])
