#!/usr/bin/env python3
"""GSトレーニング（/gyms/gs/*）の公式の値を書き写す（区分③やり直し）。1店舗（西新宿）。
公式：gs-training.jp（1ページ構成：店舗案内・料金表・アメニティ）。https の証明書が期限切れのため curl -k で取得（©2018-2020 表記で更新が止まっている可能性）
・料金表は「※表示価格は税別です」→ 決まりどおり price は None（税込に換算しない）。ショート45分・ベーシック75分・グループ（2名）75分。リモート（オンライン）・もみほぐし・法人は除く
・入会金￥0（コース契約に限る）。体験は「無料カウンセリングと体験申し込みを受け付けています」のみで体験の料金の記載なし
・営業時間・定休日・支払い方法の記載なし（「24時間いつでもOK!」は申し込み受付の文言）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://gs-training.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("gs-training_jp_.html")
PL = []
for nm, mn, a, b in (("ショートコース", 45, "45分コース | トレーニング回数", "PDFはこちら > | ベーシック"), ("ベーシックコース", 75, "75分コース | トレーニング回数", "PDFはこちら > | グループ")):
    seg = top[top.find(a):top.find(b)]; assert "※表示価格は税別です。" in seg
    for c, p in re.findall(r"\| (\d+)回 \| ([\d,]+)円 \|", seg):
        PL.append({"label": f"{nm}（{mn}分）{c}回 {p}円（税別）", "count": int(c), "minutes": mn, "price": None})
seg = top[top.find("2名様でのご利用（トレーナー1名）75分コース"):top.find("PDFはこちら > | リモート")]
p = re.search(r"\| 1回 \| ([\d,]+)円 \|", seg).group(1); assert "※表示価格は税別です。" in seg
PL.append({"label": f"グループセッション 2名様でのご利用（トレーナー1名）75分 1回 {p}円（税別）", "count": 1, "minutes": 75, "price": None, "name_re": "グループ|ペア|2名"})
assert len(PL) == 12, PL
assert "入会金 | ￥0 | 手軽にトレーニングをして頂く為に、 | 入会金をなくしました。（コース契約に限る）" in top
assert "レンタル料無料で、ウェア、 | シューズ、タオルを貸出しています。" in top
a = re.search(r"店舗案内 \| ACCESS \| 〒[\d\-]+\s+(.+?) \| ＜(西新宿店)＞ \| (.+?) \| 24時間いつでもOK!", top)
acc = "／".join(f"{l} {s}駅 {e}" for l, s, e in re.findall(r"(\S+線) \| (\S+?)(?:駅)? \| (\S+口から徒歩\S+分)", a.group(3)))
out = {"brand": "gs", "list_url": B, "common": {}, "stores": {"/gyms/gs/nishishinjuku": {
    "src": B, "name": a.group(2), "address": re.sub(r"\s+", " ", a.group(1)),
    "address_memo": "公式は「西新宿8-3-32 カーメル I 102号室・103号室」。当サイトは「103号室・203号室」",
    "access": acc, "hours": "", "closed": None, "hours_memo": "公式に営業時間・定休日の記載なし（「24時間いつでもOK!」は無料カウンセリング・体験の申し込み受付の文言）",
    "price_src": B, "plans": PL, "plans_memo": "料金表はすべて税別表示のため price は入れていない（税込に換算しない）。リモート（オンライン）・もみほぐし・法人プランは除いた",
    "fee": {"text": "入会金￥0（コース契約に限る）", "prices": [0], "src": B},
    "trial": None, "trial_memo": "「無料カウンセリングと体験申し込みを受け付けています」のみで、体験の料金の記載なし", "trial_src": B,
    "payment": None, "payment_memo": "公式に支払い方法の記載なし",
    "rental": {"text": "レンタル料無料で、ウェア、シューズ、タオルを貸出", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B},
    "name_memo": "公式サイトは https 証明書が期限切れ・著作権表記 ©2018-2020（更新が止まっている可能性）"}}}
# tomomi-2 1585966832647413781：証明書の期限が切れたサイト
for _o in out["stores"].values(): _o["publish_note"] = "公式サイトへのリンクは付けない（証明書の期限切れ）。公開の直前にもう一度公式を確認する"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/gs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
o = out["stores"]["/gyms/gs/nishishinjuku"]; print(o["name"], o["address"], "|", o["access"], "|", [q["label"] for q in PL][:3])
