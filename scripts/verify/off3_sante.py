#!/usr/bin/env python3
"""SANTE（/gyms/sante/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：santedasuke.com（/store/ 店舗情報、/system/ コース・料金、/faq/）
・入会金22,000円 → 当日入会で0円。月額プラン（約50分）月2回27,500円・月4回48,400円・月8回88,000円は取り消し線（txt-delete）で、
  その横に19,800円・35,200円・66,000円。値下げの理由は画像バナー（alt「5周年キャンペーンで月額プランがMAX25%OFF」）にしか無い
  → plans は通常価格（取り消し線の金額）、campaign に表示中の価格（期限の記載なし）
・短期集中 2ヶ月/8回123,200円・4ヶ月/16回242,000円・6ヶ月/24回356,400円、チケット 1回11,000円・10回88,000円・20回165,000円・30回239,250円（税込）
・無料体験。支払い：「現金一括・分割払いもOK！」。ウェアの無料貸出
・営業時間 平日9:00～23:00・土日9:00～19:00【完全予約制】、定休日 木曜日。JR東海「沼津」駅より徒歩15~20分
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://santedasuke.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
st = rd("santedasuke_com_store_.html"); sy = rd("santedasuke_com_system_.html")
raw = open(os.path.join(SRC, "pages", "santedasuke_com_system_.html"), encoding="utf-8").read()
need(st, "〒410-0053　静岡県沼津市寿町26-24 メルヴェール 101", "JR東海「沼津」駅より徒歩15~20分", "平日　9:00～23:00 | 土・日　9:00～19:00 | 【完全予約制】", "定休日 | 木曜日", "ウェアの無料 | 貸出あり")
need(sy, "当日入会 | で | 入会金無料！ | 入会金 | 22,000 | 円 | 0 | 円", "月 | 2 | 回 | 27,500 | 円/月 | 19,800 | 円/月", "月 | 4 | 回 | 48,400 | 円/月 | 35,200 | 円/月", "月 | 8 | 回 | 88,000 | 円/月 | 66,000 | 円/月",
     "（約50分）", "2 | ヶ月 / | 8 | 回 | 食事サポート：1ヶ月 | 123,200 | 円", "4 | ヶ月 / | 16 | 回 | 食事サポート：2ヶ月 | 242,000 | 円", "6 | ヶ月 / | 24 | 回 | 食事サポート：3ヶ月 | 356,400 | 円",
     "1 | 回 | 11,000 | 円", "10 | 回 | 88,000 | 円", "20 | 回 | 165,000 | 円", "30 | 回 | 239,250 | 円", "※料金は全て税込み価格です。", "現金一括・分割払いもOK！", "無料体験")
assert 'txt-delete">27,500' in raw and "5周年キャンペーンで月額プランがMAX25%OFF" in raw
P = B + "system/"
PL = [{"label": f"月額プラン 月{c}回 {p:,}円/月（税込・パーソナルトレーニング約50分）", "count": c, "minutes": 50, "price": p} for c, p in ((2, 27500), (4, 48400), (8, 88000))]
PL += [{"label": f"短期集中プラン {m}ヶ月/{c}回 {p:,}円（税込・食事サポート{f}ヶ月）", "count": c, "minutes": 50, "price": p} for m, c, f, p in ((2, 8, 1, 123200), (4, 16, 2, 242000), (6, 24, 3, 356400))]
PL += [{"label": f"チケットプラン {c}回 {p:,}円（税込）", "count": c, "minutes": None, "price": p} for c, p in ((1, 11000), (10, 88000), (20, 165000), (30, 239250))]
out = {"brand": "sante", "list_url": B + "store/", "common": {"price_src": P, "plans": PL,
    "plans_memo": "月額プランの金額は取り消し線付きの通常価格（表示中の価格はcampaign）。チケットプランは時間の記載なし。オプション（食事指導・レシピ）は除いた",
    "fee": {"text": "入会金22,000円。当日入会で入会金無料（0円）", "prices": [22000, 0]},
    "trial": {"text": "無料体験（カウンセリング・ストレッチ＆運動）", "prices": [0], "src": P}, "trial_src": P,
    "payment": {"text": "現金一括・分割払いもOK！（その他の手段・カードの記載なし）", "kinds": ["現金", "分割・ローン"]}, "payment_src": P,
    "rental": {"text": "ウェアの無料貸出あり", "items": {"ウェア": "無料"}}, "rental_src": B + "store/",
    "campaign": {"text": "月額プラン：月2回 27,500円→19,800円／月4回 48,400円→35,200円／月8回 88,000円→66,000円（取り消し線表示）", "src": P, "until": None,
                 "memo": "値下げの名目は画像バナーの代替テキスト「5周年キャンペーンで月額プランがMAX25%OFF」にしか無い（画面の文字ではない）。期限の記載なし"}},
    "stores": {"/gyms/sante/numazu": {"src": B + "store/", "name": "SANTE（サンテ）", "address": "静岡県沼津市寿町26-24 メルヴェール 101", "access": "JR東海「沼津」駅より徒歩15~20分",
        "hours": "平日 9:00～23:00／土・日 9:00～19:00【完全予約制】", "closed": "木曜日", "address_memo": "公式は「メルヴェール 101」。当サイトは「メルヴェール1号室」"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/sante.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
