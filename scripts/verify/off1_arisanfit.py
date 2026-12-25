#!/usr/bin/env python3
"""ARISAN FIT（/gyms/arisanfit/shibuya）の公式の値を書き写す（区分①やり直し）。
公式：arisanfit.com。渋谷店ページ /s-shibuya（住所・最寄り駅・営業時間、料金、よくある質問の支払い方法・レンタル）。
・料金表は「月額 50,000円→44,000円（税込48,400円）」の形で「※税抜価格となります（カッコ内は税込）」。price は税込の表示額
・入会金・体験はキャンペーン「渋谷店5周年記念 特別還元祭 先着5名様限定｜12/28(月)まで」
使い方：python3 scripts/verify/off1_arisanfit.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://arisanfit.com/s-shibuya"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
L = [l for l in text(open(os.path.join(SRC, "pages", fn(U) + ".html"), encoding="utf-8").read()).split("\n") if l.strip()]; s = " | ".join(L)
for x in ("週1回（月4回）プラン | 月額 50,000円 | → | 44,000円 | （税込48,400円）", "週2回（月8回）プラン | 月額 100,000円 | → | 80,000円 | （税込88,000円）", "※税抜価格となります（カッコ内は税込）",
          "入会金 | 50,000円 | → | 0円", "先着5名様限定｜12/28(月)まで", "体験（通常10,000円相当）は無料・毎月先着5名様・無理な勧誘なし",
          "お支払いは、原則としてクレジットカードまたはデビットカードとなります（入会金・月額とも同じです）。", "衛生面の理由から、ウェアやシューズのレンタルは行っておりません。"):
    assert x in s, x
i = L.index("住所"); j = L.index("最寄り駅", i); h = L.index("営業時間", j)
o = {"src": U, "price_src": U, "trial_src": U, "name": "渋谷店",
     "address": " ".join(L[i + 1:j]), "access": "／".join(L[j + 1:h]), "hours": L[h + 1], "closed": "木曜定休日",
     "hours_memo": "営業時間の欄は「9:00~22:00（木曜定休日）」。本文に「渋谷店の定休日は木曜のみ」",
     "plans": [
        {"label": "週1回（月4回）プラン 月額 50,000円→44,000円（税込48,400円）（※税抜価格。1回60分・食事指導込み）", "count": 4, "minutes": 60, "price": 48400,
         "memo": "通常の月額50,000円は税抜表記のみ（税込の記載なし）。「※今ご入会されると永続的に割引価格となります。」「※先着順につき、埋まり次第終了」"},
        {"label": "週2回（月8回）プラン 月額 100,000円→80,000円（税込88,000円）（※税抜価格。1回60分・食事指導込み）", "count": 8, "minutes": 60, "price": 88000,
         "memo": "通常の月額100,000円は税抜表記のみ（税込の記載なし）。「※今ご入会されると永続的に割引価格となります。」「※先着順につき、埋まり次第終了」"}],
     "plans_memo": "1回60分は「※1回60分あたり：週1回プラン11,000円（税込12,100円）／週2回プラン10,000円（税込11,000円）」と「マンツーマン指導（60分）」から",
     "fee": {"text": "入会金 50,000円→0円（渋谷店5周年記念 特別還元祭・先着5名様限定｜12/28(月)まで）", "prices": [50000, 0], "memo": "50,000円が税抜か税込かの表記なし"},
     "trial": {"text": "体験セッション 初回限定で無料（通常10,000円相当・毎月先着5名様・枠に限りあり）", "prices": [10000, 0], "src": U},
     "campaign": {"text": "渋谷店5周年記念 特別還元祭：体験 10,000円→0円・入会金 50,000円→0円（先着5名様限定）", "src": U, "until": "2026-12-28"},
     "payment": {"text": "お支払いは、原則としてクレジットカードまたはデビットカードとなります（入会金・月額とも同じです）。分割払いをご希望の方は、お使いのカード会社の「あとから分割」などのサービスをご利用ください。（よくある質問）",
                 "kinds": ["クレジットカード", "デビットカード"], "src": U},
     "rental": {"text": "衛生面の理由から、ウェアやシューズのレンタルは行っておりません。（よくある質問）", "items": {"ウェア": "レンタル不可", "シューズ": "レンタル不可"}, "src": U}}
out = {"brand": "arisanfit", "checked": "2026-12-25", "list_url": "https://arisanfit.com/", "common": {}, "stores": {"/gyms/arisanfit/shibuya": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/arisanfit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o["name"], o["address"], o["access"], o["hours"])
