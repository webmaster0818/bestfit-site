#!/usr/bin/env python3
"""SIN-YOU（/gyms/sinyou/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：sin-you.skillup-gym.com（トップ・共通フッターに住所・アクセス・営業時間、/price-service/ 料金表、/faq/）
・月額プラン 60分/75分/100分 × 月2・4・8回、回数券 60分/75分/100分 × 10・20・30回（税込）。初回限定お試しコース 4回60分39,600円（トップ）
・入会金33,000円 → 入会金無料キャンペーン期間中（当日入会・HPからの申込が対象）0円。体験45分3,300円（当日入会で無料）
・支払い：画面の文字は「銀行振込」のみ。カード等はロゴ画像（visa・mastercard・jcb・amex・discover・diners・paypay）だけ → memo。トップに「分割・都度払いも可能」
・ウェア、タオル、シューズなど全て無料レンタル（トップ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://sin-you.skillup-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
top = rd("sin-you_skillup-gym_com_.html"); pr = rd("sin-you_skillup-gym_com_price-service_.html"); fq = rd("sin-you_skillup-gym_com_faq_.html")
MON = {60: (19800, 38600, 75200), 75: (24750, 48500, 95000), 100: (33000, 65000, 128000)}
TIC = {60: (94000, 178000, 253000), 75: (118750, 227500, 326250), 100: (160000, 300000, 420000)}
for m in (60, 75, 100):
    need(pr, f"{m}分 | ¥{MON[m][0]:,} | ¥", f"| ¥{MON[m][1]:,} | ¥", f"| ¥{MON[m][2]:,} | ¥", f"{m}分 | ¥{TIC[m][0]:,} | ¥", f"| ¥{TIC[m][1]:,} | ¥", f"| ¥{TIC[m][2]:,} | ¥")
need(pr, "※表示は全て税込価格です。", "入会金33,000円", "※HPからお申し込みの方が対象", "お支払方法について | 銀行振込", "キャンペーン期間中！")
need(top, "初回限定お試しコース", "4回 | 60分 | 39,600円（税込）", "分割・都度払いも可能です。", "ウェア、タオル、シューズなど全て無料レンタル可能",
     "東京都品川区東五反田1-8-3 ディーウィング島津山702", "JR 五反田駅 徒歩4分 ／ 都営浅草線 高輪台駅 徒歩7分", "営業時間 | 7:00〜23:00")
need(fq, "体験は45分・3,300円（税込）です。当日ご入会いただいた場合、体験料金は無料となります。")
logos = sorted(set(re.findall(r'payment__item ([a-z]+)', open(os.path.join(SRC, "pages", "sin-you_skillup-gym_com_price-service_.html"), encoding="utf-8").read())))
P = B + "price-service/"
PL = [{"label": f"月額プラン {m}分 月{c}回 ¥{p:,}（税込）", "count": c, "minutes": m, "price": p} for m in (60, 75, 100) for c, p in zip((2, 4, 8), MON[m])]
PL += [{"label": f"回数券プラン {m}分 {c}回 ¥{p:,}（税込）", "count": c, "minutes": m, "price": p} for m in (60, 75, 100) for c, p in zip((10, 20, 30), TIC[m])]
PL.append({"label": "初回限定お試しコース 4回 60分 39,600円（税込）（1ヶ月）", "count": 4, "minutes": 60, "price": 39600})
out = {"brand": "sinyou", "list_url": B, "common": {"price_src": P, "plans": PL, "plans_memo": "同伴者料金は除いた。月額 75分8回の「1回あたり」は公式表で¥111,875と表示（総額¥95,000）",
    "fee": {"text": "入会金33,000円。ただいま入会金無料キャンペーン期間中：当日入会された方は0円（HPからお申し込みの方が対象）", "prices": [33000, 0]},
    "trial": {"text": "体験 45分・3,300円（税込）。当日入会で体験料金無料", "prices": [3300, 0], "src": B + "faq/"}, "trial_src": B + "faq/",
    "payment": {"text": "お支払方法：銀行振込（画面の文字）。トップに「分割・都度払いも可能」", "kinds": ["銀行振込", "分割・ローン"],
                "memo": "カード・決済ブランドはロゴ画像のみ（" + "・".join(logos) + "）で画面の文字に無いため kinds に入れていない"}, "payment_src": P,
    "rental": {"text": "ウェア、タオル、シューズなど全て無料レンタル可能", "items": {"ウェア": "無料", "タオル": "無料", "シューズ": "無料"}}, "rental_src": B,
    "campaign": {"text": "入会金無料キャンペーン期間中：当日入会で入会金33,000円→0円（HPからお申し込みの方が対象）", "src": P, "until": None}},
    "stores": {"/gyms/sinyou/gotanda": {"src": B, "name": "SIN-YOU", "address": "東京都品川区東五反田1-8-3 ディーウィング島津山702",
        "access": "JR 五反田駅 徒歩4分／都営浅草線 高輪台駅 徒歩7分", "hours": "7:00〜23:00", "closed": None, "hours_memo": "公式に定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/sinyou.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(logos, json.dumps(out["stores"], ensure_ascii=False))
