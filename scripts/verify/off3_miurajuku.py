#!/usr/bin/env python3
"""三浦塾（/gyms/miurajuku/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：cmb-body.net（/access 住所・営業時間、/course コース・料金、/post-2150/ トライアルコース）
・コースの金額は**すべて画像**（画面の文字に金額なし）。画像の文字を目視で書き写す（2026-12-25）：
  【A】三浦塾丸ごとコース 全20回 ¥320,000（税込）＝price_new-1.jpg／【B】スペシャルチェンジコース 全20回 ¥280,000（税込・スポーツマッサージ含む）＝407237291_…n.png／
  【C】キープコース 月8回 ¥60,000（税込・1セッションあたり¥7,500）＝price2.png／単発1回 ¥9,500（税込）＝e6bfbd8a….png／6か月10回 ¥88,000（税込・1セッションあたり¥8,800）＝price04-2_88.jpg
  本文：B・C は1セッション60分、10回チケットは6ヶ月有効
・1回の有料お試し体験はなし。スペシャルチェンジコースの最初の4回を受ける「トライアルコース」（料金は「破格」とあるだけで金額の記載なし）
・営業時間 9:00〜19:00（応相談）・休日 不定休。アクセスは「大塚駅から徒歩2分」（同じページの案内カードは「大塚駅より徒歩5分」）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://cmb-body.net/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
ac = rd("cmb-body_net_access.html"); co = rd("cmb-body_net_course.html"); tr = rd("cmb-body_net_post-2150_.html")
hc = open(os.path.join(SRC, "pages", "cmb-body_net_course.html"), encoding="utf-8", errors="ignore").read()
has(ac, "住所 | 豊島区北大塚２－１２－６ INOUE BLD | 大塚駅から徒歩2分", "営業時間 | 9:00〜19:00（応相談）", "休日 | 不定休", "豊島区・大塚駅より徒歩5分")
has(co, "【A】ガチでごめん！三浦塾丸ごとコース", "●20回トレーニング（基本週2回）", "【B】スペシャルチェンジコース", "1セッション60分 1日3食指導つき", "【C】キープコース(食事指導なし）",
    "1セッション60分/食事指導なし | 6ヶ月有効 10回チケット")
assert "円" not in co  # 画面の文字に金額なし（すべて画像）
for f in ("price_new-1.jpg", "407237291_234153386369931_9159435167051680966_n.png", "price2.png", "e6bfbd8aebd64a856da565ea5ec86081-e1740577442979.png", "price04-2_88.jpg"): assert f in hc, f
has(tr, "三浦塾では1回有料お試し体験セッションというものはやっておりません。", "最初の4回に挑戦していただこうという「トライアルコース」を設けております。", "料金は破格。")
IMG = "※画像の表記（2026-12-25目視）"
o = {"src": B + "access", "price_src": B + "course", "trial_src": B + "post-2150/",
     "name_memo": "公式は「三浦塾」の1店のみで、店名（大塚店）の表記なし",
     "address": "東京都豊島区北大塚2-12-6 INOUE BLD", "address_memo": "公式は「豊島区北大塚２－１２－６ INOUE BLD」（部屋番号なし）",
     "access": "大塚駅から徒歩2分", "access_memo": "同じページ下部の案内カードは「豊島区・大塚駅より徒歩5分」と食い違う",
     "hours": "9:00〜19:00（応相談）", "closed": "不定休",
     "plans": [{"label": "【A】ガチでごめん！三浦塾丸ごとコース 全20回 320,000円（税込）" + IMG, "count": 20, "minutes": None, "price": 320000},
               {"label": "【B】スペシャルチェンジコース 全20回 280,000円（税込・スポーツマッサージ含む・1セッション60分・食事指導つき）" + IMG, "count": 20, "minutes": 60, "price": 280000},
               {"label": "【C】キープコース 月8回 60,000円（税込・1セッション60分・食事指導なし）" + IMG, "count": 8, "minutes": 60, "price": 60000},
               {"label": "単発 1回 9,500円（税込・1セッション60分・食事指導なし）" + IMG, "count": 1, "minutes": 60, "price": 9500},
               {"label": "6ヶ月有効 10回チケット 88,000円（税込・1セッション60分）" + IMG, "count": 10, "minutes": 60, "price": 88000}],
     "fee": None,
     "trial": None, "trial_memo": "1回の有料お試し体験はなし。スペシャルチェンジコースの最初の4回を受けるトライアルコースあり（金額の記載なし）",
     "payment": None, "payment_src": B + "course", "rental": None, "rental_src": B + "course"}
out = {"brand": "miurajuku", "list_url": B + "access", "common": {}, "stores": {"/gyms/miurajuku/otsuka": o}}
# 画像を目で読んだ行のメモに画像URLを残す（tomomi-2 1585959540984258611）。2026-12-25 saburo-2 も画像を開いて値を確認済み
_IMGS = [('320,000', 'https://cmb-body.net/wp/wp-content/uploads/price_new-1.jpg'), ('280,000', 'https://cmb-body.net/wp/wp-content/uploads/407237291_234153386369931_9159435167051680966_n.png'), ('60,000', 'https://cmb-body.net/wp/wp-content/uploads/price2.png'), ('9,500', 'https://cmb-body.net/wp/wp-content/uploads/e6bfbd8aebd64a856da565ea5ec86081-e1740577442979.png'), ('88,000', 'https://cmb-body.net/wp/wp-content/uploads/price04-2_88.jpg')]
for _o in [out.get("common", {})] + list(out["stores"].values()):
    for _q in _o.get("plans") or []:
        for _k, _u in _IMGS:
            if _k in _q["label"] and "画像から書き写し" not in (_q.get("memo") or ""):
                _q["memo"] = ("画像から書き写し：" + _u + "　" + (_q.get("memo") or "")).strip(); break
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/miurajuku.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("miurajuku ok")
