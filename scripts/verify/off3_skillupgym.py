#!/usr/bin/env python3
"""Skill UP GYM（/gyms/skillupgym/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：skillup-gym.com（トップ・共通フッターに住所・アクセス・営業時間、/price-service/ 料金表、/faq/）
・定額プラン 60分/75分/100分 × 月2・4・8回、回数券 60分/75分/100分 × 10・20・30回（税込）（SIN-YOU と同じ料金表）
・入会金33,000円 → 入会金無料キャンペーン期間中（当日入会・HPからの申込が対象）0円。体験45分3,300円（当日入会で無料）
・支払い：画面の文字は「銀行振込」のみ。カード等はロゴ画像（visa・mastercard・jcb・amex・discover・diners・paypay）だけ → memo。トップに「分割・都度払いも可能」
・ウェア、タオル、シューズなど全て無料レンタル（トップ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://skillup-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
top = rd("skillup-gym_com_.html"); pr = rd("skillup-gym_com_price-service_.html"); fq = rd("skillup-gym_com_faq_.html")
MON = {60: (19800, 38600, 75200), 75: (24750, 48500, 95000), 100: (33000, 65000, 128000)}
TIC = {60: (94000, 178000, 253000), 75: (118750, 227500, 326250), 100: (160000, 300000, 420000)}
for m in (60, 75, 100):
    need(pr, f"{m}分 | ¥{MON[m][0]:,} | ¥", f"| ¥{MON[m][1]:,} | ¥", f"| ¥{MON[m][2]:,} | ¥", f"{m}分 | ¥{TIC[m][0]:,} | ¥", f"| ¥{TIC[m][1]:,} | ¥", f"| ¥{TIC[m][2]:,} | ¥")
need(pr, "定額プラン", "※表示は全て税込価格です。", "入会金33,000円", "※HPからお申し込みの方が対象", "お支払方法について | 銀行振込", "キャンペーン期間中！")
need(top, "分割・都度払いも可能です。", "トレーニングで必要なウェア、シューズ、タオル、ドリンクはすべてジムでご用意します。",
     "神奈川県川崎市川崎区中島2丁目1-6 プレシエKAWASAKI101", "川崎駅から徒歩20分 ／ 港町駅から徒歩10分", "中島交番前」から徒歩3分 ／「市立川崎高校前」から徒歩2分", "営業時間 | 7:00〜23:00", "駐車場、駐輪場完備")
need(pr, "神奈川県川崎市川崎区中島2丁目1-6 プレシエKAWASAKI | 電車")
need(fq, "神奈川県川崎市川崎区中島2丁目1-6 プレシエ川崎101")
need(fq, "体験は45分・3,300円（税込）です。当日ご入会いただいた場合、体験料金は無料となります。")
logos = sorted(set(re.findall(r'payment__item ([a-z]+)', open(os.path.join(SRC, "pages", "skillup-gym_com_price-service_.html"), encoding="utf-8").read())))
P = B + "price-service/"
PL = [{"label": f"定額プラン {m}分 月{c}回 ¥{p:,}（税込）", "count": c, "minutes": m, "price": p} for m in (60, 75, 100) for c, p in zip((2, 4, 8), MON[m])]
PL += [{"label": f"回数券プラン {m}分 {c}回 ¥{p:,}（税込）", "count": c, "minutes": m, "price": p} for m in (60, 75, 100) for c, p in zip((10, 20, 30), TIC[m])]
out = {"brand": "skillupgym", "list_url": B, "common": {"price_src": P, "plans": PL, "plans_memo": "同伴者料金は除いた",
    "fee": {"text": "入会金33,000円。ただいま入会金無料キャンペーン期間中：当日入会された方は0円（HPからお申し込みの方が対象）", "prices": [33000, 0]},
    "trial": {"text": "体験 45分・3,300円（税込）。当日入会で体験料金無料", "prices": [3300, 0], "src": B + "faq/"}, "trial_src": B + "faq/",
    "payment": {"text": "お支払方法：銀行振込（画面の文字）。トップに「分割・都度払いも可能」", "kinds": ["銀行振込", "分割・ローン"],
                "memo": "カード・決済ブランドはロゴ画像のみ（" + "・".join(logos) + "）で画面の文字に無いため kinds に入れていない"}, "payment_src": P,
    "rental": {"text": "トレーニングで必要なウェア、シューズ、タオル、ドリンクはすべてジムでご用意（料金の記載なし）。FAQ：ウェアやタオルなどのレンタルあり", "items": {"ウェア": "あり", "タオル": "あり", "シューズ": "あり"}}, "rental_src": B,
    "campaign": {"text": "入会金無料キャンペーン期間中：当日入会で入会金33,000円→0円（HPからお申し込みの方が対象）", "src": P, "until": None}},
    "stores": {"/gyms/skillupgym/kawasaki": {"src": B, "name": "Skill UP GYM", "address": "神奈川県川崎市川崎区中島2丁目1-6 プレシエKAWASAKI101",
        "access": "川崎駅から徒歩20分／港町駅から徒歩10分／「中島交番前」から徒歩3分／「市立川崎高校前」から徒歩2分", "hours": "7:00〜23:00",
        "address_memo": "公式の建物名が3通り：トップ「プレシエKAWASAKI101」、料金ページ「プレシエKAWASAKI」、FAQ「プレシエ川崎101」。番地 中島2丁目1-6 は当サイトと同じだが、当サイトの建物名「キヨマルビル101」は公式に無い", "closed": None, "hours_memo": "公式に定休日の記載なし"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/skillupgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(logos, json.dumps(out["stores"], ensure_ascii=False))
