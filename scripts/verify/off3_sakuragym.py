#!/usr/bin/env python3
"""SAKURA GYM 自由が丘（/gyms/sakuragym/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：sakura-gym.com（1ページ：PRICE・AMENITY・ACCESS・よくある質問。/202612/ 12月の定休日）
・入会金0円。月額 2回17,600円・4回30,800円・8回52,800円（50分）、回数券 1回9,900円・5回44,000円・10回77,000円（50分・有効1年）、VIP月額プレミアム（170分）2回52,800円・4回92,400円・8回
  → VIP 8回は同じページの2か所（PC用・スマホ用の表）で「税込158,000円」と「税込158,400円」が食い違う → price None・memo
・体験トレーニングの記載なし（無料カウンセリングのみ）。クレジットカード：Visa、Master、JCB、AMEX、Diners。レンタルウェア・タオル無料
・営業時間10:00〜22:00、定休日 火曜・金曜（年末年始など時期により変更）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://sakura-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
s = rd("sakura-gym_com_.html"); dec = rd("sakura-gym_com_202612_.html")
need(s, "入会金：0円", "2回 | パーソナルトレーニング：50分 | 16,000円 | （税込17,600円）", "4回 | パーソナルトレーニング：50分 | 28,000円 | （税込30,800円）", "8回 | パーソナルトレーニング：50分 | 48,000円 | （税込52,800円）",
     "1回 | パーソナルトレーニング：50分 | 9,000円 | （税込9,900円）", "5回 | パーソナルトレーニング：50分 | 40,000円 | （税込44,000円）", "10回 | パーソナルトレーニング：50分 | 70,000円 | （税込77,000円）", "有効期限：ご購入日より1年間",
     "2回 | パーソナルトレーニング：170分 | 48,000円 | （税込52,800円）", "4回 | パーソナルトレーニング：170分 | 84,000円 | （税込92,400円）", "パーソナルトレーニング：170分 | 144,000円 | （税込158,000円）", "8回 | 144,000円 | （税込158,400円）",
     "食事指導、プロテイン、ミネラルウォーター、 | レンタルウェア等全て無料！", "レンタルウェア | レンタルタオル", "Visa、Master、JCB、AMEX、Dinersがご利用いただけます。",
     "東京都目黒区自由が丘1-3-22 自由が丘アッシュ303", "営業時間 | 10:00〜22:00 | 定休日 火曜・金曜 | ※年末年始など時期により変更となる場合がございます。",
     "東急東横線 自由が丘駅 北口 徒歩3分 | 東急大井町 自由が丘駅 北口 徒歩3分 | 東急目黒線 奥沢駅 徒歩8分")
need(dec, "火曜：1,8,15,22,29", "金曜：4,11,18,25")
PL = [{"label": f"月額プラン {c}回 {p:,}円（税込）（パーソナルトレーニング50分）", "count": c, "minutes": 50, "price": p} for c, p in ((2, 17600), (4, 30800), (8, 52800))]
PL += [{"label": f"回数券プラン {c}回 {p:,}円（税込）（50分・有効期限1年間）", "count": c, "minutes": 50, "price": p} for c, p in ((1, 9900), (5, 44000), (10, 77000))]
PL += [{"label": f"VIP 月額プレミアム {c}回 {p:,}円（税込）（パーソナルトレーニング170分）", "count": c, "minutes": 170, "price": p} for c, p in ((2, 52800), (4, 92400))]
PL.append({"label": "VIP 月額プレミアム 8回 144,000円（税込158,000円／同じページの別の表では税込158,400円）（170分）", "count": 8, "minutes": 170, "price": None,
           "memo": "公式ページ内で税込額が2通り（158,000円・158,400円）。税抜144,000円の1.1倍は158,400円だが、どちらが正かは公式に確認が必要"})
out = {"brand": "sakuragym", "list_url": B, "common": {"price_src": B + "#price", "plans": PL,
    "plans_memo": "追加トレーニング1回8,800円（税込）、VIP単発26,400円（税込）。VIP 8回の税込額が公式ページ内で食い違う（158,000円／158,400円）",
    "fee": {"text": "入会金：0円", "prices": [0]},
    "trial": None, "trial_src": B, "trial_memo": "体験トレーニングの記載なし（無料カウンセリングのみ）",
    "payment": {"text": "クレジットカード：Visa、Master、JCB、AMEX、Diners（その他の支払い方法の記載なし）", "kinds": ["クレジットカード"], "cards": ["VISA", "MasterCard", "JCB", "American Express", "Diners Club"]}, "payment_src": B + "#faq",
    "rental": {"text": "レンタルウェア等全て無料（AMENITY：レンタルウェア・レンタルタオル・シューズ預かり）", "items": {"ウェア": "無料", "タオル": "無料"}}, "rental_src": B},
    "stores": {"/gyms/sakuragym/jiyugaoka": {"src": B, "name": "SAKURA GYM 自由が丘", "address": "東京都目黒区自由が丘1-3-22 自由が丘アッシュ303",
        "access": "東急東横線 自由が丘駅 北口 徒歩3分／東急大井町 自由が丘駅 北口 徒歩3分／東急目黒線 奥沢駅 徒歩8分", "hours": "10:00〜22:00", "closed": "火曜・金曜 ※年末年始など時期により変更となる場合がございます。",
        "hours_memo": "お知らせ「12月予定」（2026-11-30）：12月の定休日は火曜1,8,15,22,29・金曜4,11,18,25"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/sakuragym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
