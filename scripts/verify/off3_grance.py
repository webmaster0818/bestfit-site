#!/usr/bin/env python3
"""パーソナルトレーニングジム Grance（/gyms/grance/*）の公式の値を書き写す（区分③やり直し）。1店舗（岡山）。
公式：パーソナルトレーニングジム.jp（xn--3ckwafb5a0mi7jfb9843jpqa.jp）/access（店舗名・所在地・定休日）、/price/（料金表）、/qanda/（営業時間・体験料・支払い）、トップ（レンタル）
・料金表の 01 ダイエットプログラム・02 美姿勢&ダイエット（パッケージ。税抜→税込の税込を採る）、03 回数券、04 月額制を採る。05 美姿勢プラン（ピラティス・整体）・06 距骨調整は除く
・定休日：店舗情報欄「毎週日曜日」とQ&A「午前7時～午後10時（定休日なし）」が食い違う → hours_memo
・体験：Q&A「体験料金は4000円（税込）」。ページ下部の帯は「是非一度無料体験をお試しください」（無料はトレーニング体験なしのカウンセリング）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://xn--3ckwafb5a0mi7jfb9843jpqa.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", "xn--3ckwafb5a0mi7jfb9843jpqa_jp_" + n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("price_.html"); ac = rd("access.html"); qa = rd("qanda_.html"); top = rd(".html")
def num(x): return int(x.replace(",", ""))
PL = []
s1 = pr[pr.find("01 | ダイエットプログラム"):pr.find("03 | パーソナルトレーニング回数券")]
for nm, tax, body in re.findall(r"(ダイエット集中スタンダード|プレミアムダイエット|スタンダードダイエット) \| [\d,]+円 \| → \| [\d,]+円 \| ([\d,]+)円（税込） \| 月会費 \| メニュー \| 価格 \| 来店回数 \| (.*?)※スマホ", s1):
    sec = "美姿勢&ダイエット " if s1.find(nm + " | " ) > s1.find("02 | 美姿勢&ダイエット") or (nm == "プレミアムダイエット" and "美姿勢ピラティス" in body) else ""
    pc = re.search(r"パーソナルトレーニング \| [\d,]+円 \| [\d,]+円（税込） \| (?:全 \| )?(\d+) \| 回", body).group(1)
    inc = "・".join(re.sub(r"\s+", "", x) + f"{n}回" for x, n in re.findall(r"(美姿勢ピラティス&整体|パーソナルトレーニング|セミパーソナルトレーニング) \| (?:[\d,]+円 \| [\d,]+円（税込） \| )?(?:全 \| )?(\d+) \| 回", body))
    PL.append({"label": f"{sec}{nm}（{inc}・食事カウンセリング&サポート）{tax}円（税込）", "count": int(pc), "minutes": None, "price": num(tax)})
assert len(PL) == 4, PL
s3 = pr[pr.find("03 | パーソナルトレーニング回数券"):pr.find("04 | 月額制パーソナルトレーニング")]
for c, p in re.findall(r"回数券/(\d+|４)回 \| ([\d,]+)円 \| （税込）", s3):
    c = int(c.replace("４", "4")); PL.append({"label": f"パーソナルトレーニング回数券 {c}回 {p}円（税込）", "count": c, "minutes": 50, "price": num(p)})
s4 = pr[pr.find("04 | 月額制パーソナルトレーニング"):pr.find("05 | 美姿勢プラン")]
for mn, c, p in re.findall(r"(\d+)分/(\d+|４)回 \| ([\d,]+)円 \| （税込）", s4):
    c = int(c.replace("４", "4")); PL.append({"label": f"月額制パーソナルトレーニング {mn}分/{c}回 {p}円（税込）", "count": c, "minutes": int(mn), "price": num(p)})
assert len(PL) == 11, PL
assert "01 | ダイエットプログラム | 入会金 | 入会金 | 33,000円 | → | 0円" in pr and s3.count("入会費 | 30,000円 | → | 24,200円 | （税込）") == 1
assert "1回あたり50分となっております" in qa
h = re.search(r"営業時間は午前 \| (\d+) \| 時～午後 \| (\d+) \| 時（定休日なし）", qa)
assert "体験料金は、4000円（税込）になります。 | トレーニング体験なしの無料カウンセリングもございます。" in qa
assert "お支払い方法は、銀行振り込み・クレジットカード・分割払いの中からご選択いただけます。" in qa
assert "トレーニングウェアもタオルも | 貸出無料！" in top and "無料駐車場完備！10台以上！" in top
a = re.search(r"店舗名 \| (パーソナルトレーニングジム Grance) \| 所在地 \| 〒[\d\-]+ \| (.+?) \| 電話番号 \| [\d\-]+ \| 定休日 \| (\S+) \|", ac)
out = {"brand": "grance", "list_url": B + "access", "common": {}, "stores": {"/gyms/grance/okayama": {
    "src": B + "access", "name": a.group(1), "name_memo": "公式は1店舗のみ",
    "address": "岡山県" + a.group(2), "address_memo": "公式の表記は「〒700-0856 岡山市北区十日市西町6−16 パーソナルトレーニングジムGrance内」（県名なし）",
    "access": "", "access_memo": "公式に最寄駅の記載なし（「無料駐車場完備！10台以上」「2号線から近い」のみ）",
    "hours": f"午前{h.group(1)}時～午後{h.group(2)}時", "closed": a.group(3),
    "hours_memo": "営業時間はQ&A「営業時間は午前7時～午後10時（定休日なし）」。一方、全ページ下部の店舗情報は「定休日 毎週日曜日」で、公式の中で定休日が食い違う",
    "price_src": B + "price/", "plans": PL, "plans_memo": "05 美姿勢プラン（ピラティス・整体の回数券）・06 距骨調整（整体・物販）は除いた",
    "fee": {"text": "ダイエットプログラム：入会金33,000円→0円／回数券・月額制：入会費30,000円→24,200円（税込）", "prices": [33000, 0, 30000, 24200], "src": B + "price/"},
    "fee_memo": "プランで入会金が違う（ダイエットプログラムは33,000円→0円、回数券・月額制は30,000円→24,200円（税込））",
    "trial": {"text": "体験料金 4,000円（税込）・約90分。トレーニング体験なしの無料カウンセリングもあり", "prices": [4000], "src": B + "qanda/"}, "trial_src": B + "qanda/",
    "payment": {"text": "銀行振り込み・クレジットカード・分割払いの中から選択", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"], "src": B + "qanda/"},
    "rental": {"text": "トレーニングウェアもタオルも貸出無料（Q&Aの体験当日の持ち物は「トレーニングウェアをご持参ください」「シューズをお持ちでしたらご持参ください」）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B}}}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/grance.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/grance/okayama"]; print(o["address"], "|", o["hours"], o["closed"], "|"); [print(" ", q) for q in PL]
