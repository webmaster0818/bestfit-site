#!/usr/bin/env python3
"""RIVILL（/gyms/rivill/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：rivill.jp（/access.html 住所・営業時間・定休日・支払い、/program.html コース、トップ、ブログ「新春キャンペーン実施中！！！」2026.12.01）
・金額に税込／税別の表記なし（プロテイン300円のみ「(税込)」）→ 金額はそのまま、plans_memo に記載
・短期集中ダイエット Plan A 165,000円（16回）／B 82,500円（8回）／C 247,500円（24回）、ブライダル 24回198,000円・16回132,000円、ペア 220,000円（ペアで）、
  メンテナンス 月4回39,600円・月8回78,200円（短期集中入会者限定）、ボディメイキング 1回8,800・4回34,800・8回69,400円、時短集中（30分）1回5,500・4回21,600・8回43,000円。1セッション60分
・入会金33,000円（トップ：OPEN記念 通常33,000円のところ16,500円）。カウンセリング＋体験トレーニング(30分)無料
・新春キャンペーン：全ダイエットメニュー30%OFF（期限の記載なし）
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://rivill.jp/"
def rd(n): return " | ".join(text(open(n if n.startswith("/") else os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　]", "", v)
    for x in xs: assert z(x) in z(s), x
acc = rd("rivill_jp_access_html.html"); pg = rd("rivill_jp_program_html.html"); top = rd("rivill_jp_.html")
camp = rd(glob.glob(os.path.join(SRC, "pages", "rivill_jp__e6_98_a5*.html"))[0])
need(acc, "愛知県豊橋市小向町西小向45 | スターガーデン新栄", "営業時間 | 10:00〜22:00 | 定休日 | 日曜日", "支払い方法 | 現金・カード・振込")
need(pg, "月8回×2ヶ月の合計16回（週2回）", "¥165,000", "月4回×2ヶ月の合計8回（週1回）", "¥82,500", "月8回×3ヶ月の合計24回（週2回）", "¥247,500", "※1セッション60分", "入会金 | ¥33,000",
     "カウンセリング＋体験トレーニング(30分) 無料", "月8回×3ヶ月の合計24回(週2回) | ¥198,000", "月8回×2ヶ月の合計16回(週2回) | ¥132,000", "ペアで¥220,000", "（お一人様当たり¥110,000）", "ペアで¥66,000",
     "（週1回） | ¥39,600", "（週2回） | ¥78,200", "1回チケット | ¥8,800 | 4回チケット | ¥34,800 | 8回チケット | ¥69,400", "セッションはすべて1回30分です", "1回チケット | ¥5,500 | 4回チケット | ¥21,600 | 8回チケット | ¥43,000",
     "モニターの方は通常金額より25％OFF")
need(top, "OPEN記念！入会金が通常33,000円のところ、16,500円にてご提供中！", "新春キャンペーン実施中！！！　なんと全ダイエットメニュー30％OFF!!")
need(camp, "【全ダイエットメニュー30%OFF】", "￥165000→¥115500", "¥82500→¥57750", "￥247500→173250", "¥198000→¥138600", "¥132000→¥92400", "→¥154000")
P = B + "program.html"
PL = [{"label": "短期集中ダイエットコース Plan A ¥165,000（月8回×2ヶ月の合計16回・1セッション60分）", "count": 16, "minutes": 60, "price": 165000},
      {"label": "短期集中ダイエットコース Plan B ¥82,500（月4回×2ヶ月の合計8回・1セッション60分）", "count": 8, "minutes": 60, "price": 82500},
      {"label": "短期集中ダイエットコース Plan C ¥247,500（月8回×3ヶ月の合計24回・1セッション60分）", "count": 24, "minutes": 60, "price": 247500},
      {"label": "ブライダルコース ¥198,000（月8回×3ヶ月の合計24回）", "count": 24, "minutes": 60, "price": 198000},
      {"label": "ブライダルコース ¥132,000（月8回×2ヶ月の合計16回）", "count": 16, "minutes": 60, "price": 132000},
      {"label": "ペアコース ペアで¥220,000（お一人様当たり¥110,000・月16回）", "count": 16, "minutes": 60, "price": 220000},
      {"label": "メンテナンスコース 月4回 ¥39,600（短期集中ダイエットコース入会者限定）", "count": 4, "minutes": 60, "price": 39600},
      {"label": "メンテナンスコース 月8回 ¥78,200（短期集中ダイエットコース入会者限定）", "count": 8, "minutes": 60, "price": 78200},
      {"label": "ボディメイキングコース 1回チケット ¥8,800", "count": 1, "minutes": 60, "price": 8800},
      {"label": "ボディメイキングコース 4回チケット ¥34,800", "count": 4, "minutes": 60, "price": 34800},
      {"label": "ボディメイキングコース 8回チケット ¥69,400", "count": 8, "minutes": 60, "price": 69400},
      {"label": "時短集中トレーニングコース 1回チケット ¥5,500（30分）", "count": 1, "minutes": 30, "price": 5500},
      {"label": "時短集中トレーニングコース 4回チケット ¥21,600（30分）", "count": 4, "minutes": 30, "price": 21600},
      {"label": "時短集中トレーニングコース 8回チケット ¥43,000（30分）", "count": 8, "minutes": 30, "price": 43000}]
out = {"brand": "rivill", "list_url": B, "common": {"price_src": P, "plans": PL,
    "plans_memo": "コース料金に税込／税別の表記なし（オプションのプロテインのみ「(税込)」）。モニター（Plan Aのみ・通常金額より25％OFF）は金額の記載なし",
    "fee": {"text": "入会金 ¥33,000（ペアはペアで¥66,000）。トップに「OPEN記念！入会金が通常33,000円のところ、16,500円にてご提供中！」", "prices": [33000, 16500]},
    "trial": {"text": "カウンセリング＋体験トレーニング(30分) 無料", "prices": [0], "src": P}, "trial_src": P,
    "payment": {"text": "現金・カード・振込（振込の場合は振込手数料のご負担）。カード名の記載なし", "kinds": ["現金", "クレジットカード", "銀行振込"]}, "payment_src": B + "access.html",
    "rental": None, "rental_src": B, "rental_memo": "レンタルの記載なし（よくある質問：運動着、室内用シューズをお持ちください）",
    "campaign": {"text": "新春キャンペーン：全ダイエットメニュー30%OFF（Plan A ¥115,500／Plan B ¥57,750／Plan C 173,250／ブライダル24回 ¥138,600・16回 ¥92,400／ペア ¥154,000）", "src": B + "%e6%98%a5%e3%81%ae%e3%82%ad%e3%83%a3%e3%83%b3%e3%83%9a%e3%83%bc%e3%83%b3%e5%ae%9f%e6%96%bd%e4%b8%ad%ef%bc%81%ef%bc%81%ef%bc%81%e3%80%80%e3%81%aa%e3%82%93%e3%81%a8%e5%85%a8%e3%83%80%e3%82%a4%e3%82%a8/", "until": None,
                 "memo": "ブログ 2026.12.01 投稿。期限の記載なし"}},
    "stores": {"/gyms/rivill/toyohashi": {"src": B + "access.html", "name": "RIVILL", "address": "愛知県豊橋市小向町西小向45 スターガーデン新栄", "access": None,
        "hours": "10:00〜22:00", "closed": "日曜日", "access_memo": "公式に最寄駅・徒歩分数の記載なし（駐車場3台完備）", "address_memo": "公式は「スターガーデン新栄」まで。当サイトの「2号室」は公式に無い"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/rivill.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
