#!/usr/bin/env python3
"""ASmake（/gyms/asmake/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：asmake.jp。トップ（住所・アクセス・料金・体験キャンペーン）、/menu/（料金）、/qanda/（営業時間・持ち物）、/law/（支払い方法）、/flow/（体験）。
・3か月・全12回 150,000円（税込・1回40分）、入会金・事務手数料0円。月2回 月額24,000円／月3回 月額35,250円（税込表記なし）
・初回体験 通常10,500円 → 12月31日まで初回限定・先着5名様 0円
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://asmake.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
tp = rd("asmake_jp_.html"); mn = rd("asmake_jp_menu_.html"); qa = rd("asmake_jp_qanda_.html"); lw = rd("asmake_jp_law_.html"); fl = rd("asmake_jp_flow_.html")
def need(s, *xs):
    for x in xs: assert x in s, x
need(tp, "３か月・全12回：150,000円（税込）", "入会金・事務手数料：0円", "週1回40分の個別トレーニング", "月2回　月額24,000円", "月3回　月額35,250円",
     "2026年12月31日まで｜初回限定・先着5名様 | 体験トレーニング | 0円 | （通常10,500円）")
need(qa, "Q.営業時間は、何時から何時までですか？ | 平日：9時～21時 | 土曜・日曜・祝日：9時～18時 | 定休日：年末年始など", "もしお着替えを忘れても貸しウェアをご用意しています。", "シューズはお持ちいただかなくて大丈夫です")
need(lw, "支払い方法 | クレジットカード、銀行振込。")
need(fl, "体験トレーニング　通常10,500円 → 0円")
m = re.search(r"＜住所＞ \| 〒[\d\-]+ (.+?) \| (.+?) \| (.+?) \| (.+?) \| Google", tp)
o = {"src": B, "name": "ASmake（立川）", "address": m.group(1) + " " + m.group(2), "access": m.group(3) + "／" + m.group(4),
     "hours": "平日：9時～21時／土曜・日曜・祝日：9時～18時", "closed": "年末年始など"}
o["name"] = None; o["name_memo"] = "公式は1店舗のみで店名（立川店）の表記なし。屋号は「立川のパーソナルジムASmake」"
PL = [{"label": "3か月・全12回 150,000円（税込）（週1回40分・入会金・事務手数料0円）", "count": 12, "minutes": 40, "price": 150000},
      {"label": "月2回 月額24,000円（税込か税別かの表記なし）", "count": 2, "minutes": None, "price": 24000, "memo": "税込・税別の表記なし"},
      {"label": "月3回 月額35,250円（税込か税別かの表記なし）", "count": 3, "minutes": None, "price": 35250, "memo": "税込・税別の表記なし"}]
out = {"brand": "asmake", "list_url": B, "common": {"price_src": B + "menu/", "plans": PL,
    "fee": {"text": "入会金・事務手数料：0円", "prices": [0]},
    "trial": {"text": "初回体験 通常10,500円（2026年12月31日まで初回限定・先着5名様は体験トレーニング0円）", "prices": [10500, 0], "src": B + "flow/"}, "trial_src": B + "flow/",
    "payment": {"text": "クレジットカード、銀行振込。", "kinds": ["クレジットカード", "銀行振込"], "src": B + "law/"}, "payment_src": B + "law/",
    "rental": {"text": "お着替えを忘れても貸しウェアをご用意（数が少ないので、なるべく持参）。シューズ不要（裸足または靴下推奨）。タオルもなるべく持参", "items": {"ウェア": "あり"}, "src": B + "qanda/"},
    "campaign": {"text": "12月体験キャンペーン：初回限定・先着5名様 体験トレーニング0円（通常10,500円）", "src": B, "until": "2026年12月31日"}},
    "stores": {"/gyms/asmake/tachikawa": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/asmake.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o)
