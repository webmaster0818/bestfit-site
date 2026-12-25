#!/usr/bin/env python3
"""4Fのパーソナルジム（/gyms/4fgym/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：4fgym.com。/access/（住所・アクセス・営業時間・定休日）、/plan/（料金）、/faq/（レンタル）。
・月額コース QUICK DIET TRIAL 4（30分×4回）26,620円／8（30分×8回）51,040円、ダイエット・ボディメイク LIGHT 202,400円〜COMPLETE 627,200円（60分）、継続 MONTHLY PLAN 4 42,500円／8 79,600円（税込）
・トップの料金紹介は「24,200円〜」「184,000円〜」で料金ページと違う（料金ページを採用し memo）
・入会金・支払い方法の記載なし。体験トレーニングの記載なし（「無料カウンセリング」のみ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://4fgym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("4fgym_com_access_.html"); pr = rd("4fgym_com_plan_.html"); fq = rd("4fgym_com_faq_.html"); tp = rd("4fgym_com_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
PL = []
for nm, per, c, mn, yen in re.findall(r"([A-Z][A-Z ]+?\d?) \| \1 \| ([\d〜]+ヶ月) \| (\d+)回 \| 1レッスン \| (\d+)分 \| ([\d,]+)円 \| （税込）", pr):
    q = {"label": f"{nm} {per}・{c}回・1レッスン{mn}分 {yen}円（税込）", "count": int(c), "minutes": int(mn), "price": int(yen.replace(",", ""))}
    if nm.startswith("MONTHLY"): q["memo"] = "継続プラン（通常のコースを終了された方のみが対象）"
    PL.append(q)
assert len(PL) == 8, PL
need(fq, "トレーニングに必要なものは、すべて無料でレンタル可能です")
need(pr, "お水無料　レンタルウェア・タオル")
need(tp, "24,200 | 円〜", "184,000 | 円〜")
a = re.search(r"住所 \| (.+?) \| (.+?) \| アクセス \| (.+?) \| 電話 .*? 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", ac)
o = {"src": B + "access/", "name": None, "address": a.group(1) + " " + a.group(2), "access": "／".join(a.group(3).split(" | ")),
     "hours": a.group(4), "closed": a.group(5), "name_memo": "公式は1店舗のみで店名（用賀店等）の表記なし。屋号は「4Fのパーソナルジム」"}
out = {"brand": "4fgym", "list_url": B + "access/", "common": {"price_src": B + "plan/", "plans": PL,
    "plans_memo": "トップの料金紹介は「月額コース 24,200円〜」「ダイエット・ボディメイクコース 184,000円〜」で、料金ページ（26,620円〜・202,400円〜）と違う。料金ページを採用",
    "fee": None, "trial": None, "trial_memo": "体験トレーニングの記載なし（「無料カウンセリング」のみ）", "trial_src": B,
    "payment": None, "payment_src": B + "plan/",
    "rental": {"text": "トレーニングに必要なものは、すべて無料でレンタル可能（料金ページ：レンタルウェア・タオル）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "faq/"}},
    "stores": {"/gyms/4fgym/yoga": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/4fgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(PL); print(o)
