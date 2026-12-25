#!/usr/bin/env python3
"""パーソナルトレーニングジム サモーナ（/gyms/samona/*）の公式の値を書き写す（区分③やり直し）。
公式：samona.training（2026-12-25 に検索で特定。旧 config メモの「整骨院サイトのみ」は誤り）。
店舗ページ /honten/・/samona-2nd/・/sumiyoshihonten/・/sumiyoshiten/、/access/（施設紹介・アクセス）、/qa/、/membership-rules/（入会規約）。
・料金表（/price/）の金額はすべて画像（alt は「短期集中ボディメイク＆ダイエットプラン」「ダイエット月額コース」「月額コース」「回数券」のみ）で、文字の記載なし → plans は []
・初回体験カウンセリング 2,200円（体験当日の入会で無料）。入会金の記載なし
・支払い：入会規約「お支払いはご入会時に現金又はクレジットカード」（月会費は登録カードに決済）
・レンタル：お着替え・タオル無料（/qa/）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://samona.training/"
def rd(k): return " | ".join(text(open(os.path.join(SRC, "pages", f"samona_training_{k}.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("access_"); qa = rd("qa_"); mr = rd("membership-rules_"); top = rd("")
raw = open(os.path.join(SRC, "pages", "samona_training_price_.html"), encoding="utf-8").read()
assert not re.search(r"\d{1,3},\d{3}\s*円|¥\s?\d{1,3},\d{3}", text(raw).replace("¥1,000", "")), "料金表に文字の金額がある"
alts = re.findall(r'alt="(短期集中ボディメイク＆ダイエットプラン|ダイエット月額コース|月額コース|回数券|LINE食事サポート)"', raw)
assert "２．お支払いはご入会時に現金又はクレジットカードでお支払いいただきます。" in mr
assert "レンタルは無料ですのでご安心ください。" in qa and "お着替え、タオル、パーソナルトレーニング中の水分もご用意がございます。" in qa
head = re.search(r"受付 \| (平日　10:00-12:00 / 15:00-21:00) \| (土日祝　9:00-18:00) \| 営業 \| (年中無休)", top)
out = {"brand": "samona", "list_url": B + "access/", "common": {
    "price_src": B + "price/", "plans": [],
    "plans_unlisted": "公式の料金表（/price/）は金額がすべて画像で、文字の記載なし（画像の alt：" + "・".join(dict.fromkeys(alts)) + "）",
    "fee": None, "fee_memo": "入会金の記載なし",
    "trial": {"text": "初回体験カウンセリング（2,200円）。体験当日の入会で初回体験料無料", "prices": [2200, 0]},
    "payment": {"text": "お支払いはご入会時に現金又はクレジットカード（入会規約）。毎月20日に次月の月会費がご登録のカードに決済", "kinds": ["現金", "クレジットカード"], "src": B + "membership-rules/"},
    "payment_src": B + "membership-rules/",
    "rental": {"text": "お着替え、タオル、パーソナルトレーニング中の水分もご用意。レンタルは無料（よくある質問）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "qa/"}},
    "stores": {}}
MAP = {"/gyms/samona/ojima": ("honten", "大島本店", "大島駅前パーソナルトレーニングジムサモーナ本店"),
       "/gyms/samona/ojima2": ("samona-2nd", "大島2号店", "大島駅前パーソナルトレーニングジムサモーナ2号店"),
       "/gyms/samona/sumiyoshi": ("sumiyoshihonten", "住吉本店", "住吉駅前パーソナルトレーニングジムサモーナ本店"),
       "/gyms/samona/sumiyoshi2": ("sumiyoshiten", "住吉2号店", "住吉駅前パーソナルトレーニングジムサモーナ2号店")}
for p, (k, nm, fac) in MAP.items():
    s = rd(k + "_"); u = B + k + "/"
    m = re.search(r"施設名： \| " + fac + r" \| (?:\d{4}年\d+月\d+日OPEN \| )?住所： \| 〒[\d\-]+ \| (.+?) \| (?:Tel:[\d\-]+ \| )?受付時間： \| (.+?) \| (.+?) \| (?:整骨院に併設された施設です。入口は共用になっております。 \| )?(都営新宿線\S+?徒歩\S+?) \|", ac)
    ad, h1, h2, acc = m.groups()
    sm = re.search(r"\| 住所 \| (?:〒[\d\-]+ \| )?(.+?) \| 電話番号 \| [\d\-]+ \| 受付時間 \| (.+?) \| (.+?) \| 店舗からのお知らせ", s)
    o = {"src": u, "name": nm, "address": ad.replace(" | ", " "), "access": acc, "hours": f"受付時間：{h1} / {h2}", "closed": head.group(3),
         "hours_memo": f"公式は営業時間ではなく「受付時間」（/access/）。店舗ページは「{sm.group(2)} / {sm.group(3)}」。全ページ上部に「受付 {head.group(1)} {head.group(2)} 営業 年中無休」",
         "name_memo": f"公式の店名は「{nm}」（全ページ上部の店舗一覧）。施設名は「{fac}」",
         "trial_src": u}
    o["trial"] = dict(out["common"]["trial"], src=u)
    assert "初回体験カウセンリング（2,200円）がございます。体験当日の入会で初回体験料無料" in s
    if k == "honten": o["address_memo"] = "/access/・全ページ上部は「アプツ大島1階」、店舗ページの住所欄は「アブツ大島1階」（同じ番地）"
    if k == "samona-2nd": o["access_memo"] = "/access/ の施設一覧は「都営新宿線大島駅から徒歩2分」、店舗ページと /access/ の本文は「大島駅A6出口から徒歩10秒（以内）」で、公式の中で食い違う"
    out["stores"][p] = o
# 料金表は画像のみ → 画像を目で読んで書き写し（tomomi-2 1585959540984258611）。LINE食事サポート単体（p-line.png）はオプションのため除外
out["common"]["plans"] = [{'label': '短期集中ボディメイク＆ダイエットプラン 2ヶ月16回 税込140,800円（税抜128,000円）', 'count': 16, 'minutes': None, 'price': 140800, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/tanki02.png'}, {'label': '短期集中ボディメイク＆ダイエットプラン 4ヶ月32回 税込261,800円（税抜238,000円）', 'count': 32, 'minutes': None, 'price': 261800, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/tanki02.png'}, {'label': '短期集中ボディメイク＆ダイエットプラン 6ヶ月48回 税込382,800円（税抜348,000円）', 'count': 48, 'minutes': None, 'price': 382800, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/tanki02.png'}, {'label': 'ダイエット月額コース 月8回（LINE食事サポート付き）税込72,600円/月（税抜66,000円）', 'count': 8, 'minutes': None, 'price': 72600, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/diet_month02.png'}, {'label': 'ダイエット月額コース 月12回（LINE食事サポート付き）税込99,000円/月（税抜90,000円）', 'count': 12, 'minutes': None, 'price': 99000, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/diet_month02.png'}, {'label': '月額コース 月4回 税込26,400円/月（税抜24,000円）', 'count': 4, 'minutes': None, 'price': 26400, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/month02-1.png'}, {'label': '月額コース 月6回 税込38,500円/月（税抜35,000円）', 'count': 6, 'minutes': None, 'price': 38500, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/month02-1.png'}, {'label': '月額コース 月8回 税込50,600円/月（税抜46,000円）', 'count': 8, 'minutes': None, 'price': 50600, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2026/11/month02-1.png'}, {'label': '回数券 4回分 税込33,000円（税抜30,000円）', 'count': 4, 'minutes': None, 'price': 33000, 'memo': '画像から書き写し：https://samona.training/wp-content/uploads/2024/04/p-ticket.png'}]
out["common"].pop("plans_unlisted", None)
for _o in out["stores"].values(): _o.pop("plans_unlisted", None); _o.pop("plans", None) if _o.get("plans") == [] else None
out["common"]["plans_memo"] = "料金表は画像のみ。2026-12-25 に画像を目で読んで書き写した（4店共通の料金ページ /price/）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/samona.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
print(out["common"].get("plans_memo"))
