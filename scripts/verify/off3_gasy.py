#!/usr/bin/env python3
"""パーソナルトレーニングジムGASY（/gyms/gasy/*）の公式の値を書き写す（区分③やり直し）。1店舗（秋葉原）。
公式：gasygym.jp/lp4/（「秋葉原店」ページ：料金・住所・最寄駅・営業時間・レンタル）、/tokutei/（支払い方法）
・月4回¥23,760～／月6回¥35,640～／月8回¥47,520～（税込・総額表記）。入会金は金額の記載なし（特商法表示に「入会金…が発生する場合がございます。金額はカウンセリングにてご案内」）
・体験：無料体験トレーニング（予約フォームの「90分無料カウンセリング＋体験トレーニング」）。定休日の記載なし
・トップ（gasygym.jp/）はブログ一覧で店舗への導線がなく、/shoplist/ は404。/lp4/ は WordPress の固定ページ一覧で特定
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://gasygym.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
lp = rd("gasygym_jp_lp4_.html"); tk = rd("gasygym_jp_tokutei_.html")
def num(x): return int(x.replace(",", ""))
seg = lp[lp.find("料金プラン | 月4回"):lp.find("全コース共通サービス")]
assert "※税込価格 | ※分割払いの最安金額表記ではなく、総額支払い料金の表記です。" in seg
PL = [{"label": f"月{c}回プラン ¥{p}～（税込）", "count": int(c), "minutes": None, "price": num(p)} for c, p in re.findall(r"月(\d)回プラン \| ¥([\d,]+)～", seg)]
assert len(PL) == 3
a = re.search(r"アクセス情報 \| 住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 最寄駅 \| (.+?) \| 営業時間 \| (.+?) \| (.+?) \| 電話番号", lp)
acc = "／".join(re.sub(r"\s+", " ", x).strip() for x in a.group(3).split(" | "))
pay = re.search(r"支払い方法について \| (クレジットカード（[^）]+）)", tk).group(1)
assert "ウェア、シューズ、タオルは全て無料レンタルできます。" in lp and "90分無料カウンセリング＋体験トレーニング" in lp
assert "入会金、休会手数料及び契約変更手数料等が発生する場合がございます。 | 各費用の金額及び適用条件については、ご来店時のカウンセリングにてご案内いたします。" in tk
out = {"brand": "gasy", "list_url": B + "lp4/", "common": {}, "stores": {"/gyms/gasy/akihabara": {
    "src": B + "lp4/", "name": "秋葉原店", "address": a.group(1) + " " + a.group(2), "access": acc,
    "hours": a.group(4) + "／" + a.group(5), "closed": None, "hours_memo": "公式に定休日の記載なし",
    "price_src": B + "lp4/", "plans": PL, "fee": None, "fee_memo": "入会金の金額は公式に記載なし（特定商取引法に基づく表示：入会金等が発生する場合がある・金額はカウンセリングで案内）",
    "trial": {"text": "無料体験トレーニング（90分無料カウンセリング＋体験トレーニング）", "prices": [0], "src": B + "lp4/"}, "trial_src": B + "lp4/",
    "payment": {"text": "支払い方法：" + pay, "kinds": ["クレジットカード"], "src": B + "tokutei/"},
    "rental": {"text": "ウェア、シューズ、タオルは全て無料レンタル（シューズのお預かりも無料）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "lp4/"},
    "access_memo": "公式の店舗ページはトップから導線のない「秋葉原店」ページ（/lp4/）"}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/gasy.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/gasy/akihabara"]; print(o["address"], "|", o["access"], "|", o["hours"], "|", pay, [(q["count"], q["price"]) for q in PL])
