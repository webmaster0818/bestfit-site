#!/usr/bin/env python3
"""FunctionJunction（/gyms/functionjunction/*）の公式の値を書き写す（区分③やり直し）。
公式：functionjunction.info。トップ（2店：陽東地区・戸祭地区）、料金システム、よくある質問
・所在地は非公開（FAQ「予約後にメールなどで伝える。おおよそ宇都宮市陽東付近と戸祭付近の2店舗」）。営業時間・最寄り駅の記載なし
・料金：入会金33,000円、短期集中16回プラン158,400円、体質改善24回プラン224,400円（税込・税別の表記なし）。1回のトレーニングは50分（FAQ）
・体験：トップ「無料カウンセリング、無料体験トレーニングをご希望の方は…」、FAQ「無料体験トレーニングは不定期イベントで行っています」
・支払い：FAQ「分割払いは出来ますか？ はい、利用可能です」のみ。レンタルの記載なし（持ち物は動ける服装・タオル、靴下でトレーニング）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://functionjunction.info/"
PRICE = B + "%e6%96%99%e9%87%91%e3%82%b7%e3%82%b9%e3%83%86%e3%83%a0/"; FAQ = B + "%e3%82%88%e3%81%8f%e3%81%82%e3%82%8b%e8%b3%aa%e5%95%8f/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("functionjunction_info_.html")
pr = rd("functionjunction_info__e6_96_99_e9_87_91_e3_82_b7_e3_82_b9_e3_83_86_e3_83_a0_.html")
fq = rd("functionjunction_info__e3_82_88_e3_81_8f_e3_81_82_e3_82_8b_e8_b3_aa_e5_95_8f_.html")
assert "入会金 | 33,000円 | 短期集中16回プラン | 158,400円 | 体質改善24回プラン | 224,400円" in pr
assert "1回のトレーニングは50分" in fq and "Q.分割払いは出来ますか？ | A.はい、利用可能です。" in fq
assert "無料体験トレーニングは行っていますか？ | A.不定期イベントで行っています。" in fq
assert "無料カウンセリング、無料体験トレーニングをご希望の方は" in top
loc = re.search(r"(おおよそですが、宇都宮市陽東付近と、宇都宮市戸祭付近2店舗です。)", fq).group(1)
NT = "（税込・税別の表記なし）"
out = {"brand": "functionjunction", "list_url": B, "common": {"price_src": PRICE,
    "plans": [{"label": "短期集中16回プラン 158,400円" + NT, "count": 16, "minutes": 50, "price": 158400},
              {"label": "体質改善24回プラン 224,400円" + NT, "count": 24, "minutes": 50, "price": 224400}],
    "plans_memo": "料金ページに回数・金額のみ。1回50分はよくある質問の記載。税込・税別の表記なし",
    "fee": {"text": "入会金33,000円" + NT, "prices": [33000]},
    "trial": {"text": "無料カウンセリング・無料体験トレーニング（トップ）。よくある質問では「無料体験トレーニングは不定期イベントで行っています」（HP・フェイスブックページで告知）", "prices": [0], "src": FAQ}, "trial_src": FAQ,
    "payment": {"text": "分割払いは利用可能（手続きに時間を要する）。ほかの支払い方法の記載なし", "kinds": ["分割・ローン"]}, "payment_src": FAQ,
    "rental": None, "rental_src": FAQ},
    "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/functionjunction.json"), encoding="utf-8"))["stores"]):
    n = {"yoto": "陽東", "tomaturi": "戸祭"}[p.split("/")[-1]]
    out["stores"][p] = {"src": B, "name": f"{n}地区のスタジオ", "address": "", "access": "", "hours": "", "closed": None,
        "address_memo": "公式は所在地非公開。よくある質問「" + loc + "」（予約後にメール等で伝える）",
        "name_memo": "公式トップは「陽東地区と戸祭地区に2店舗」。店名としての表記（○○スタジオ）は LINE リンクの「陽東スタジオＬＩＮＥ」「戸祭スタジオＬＩＮＥ」のみ",
        "hours_memo": "公式に営業時間・定休日の記載なし"}
    if "スタジオＬＩＮＥ" in top: out["stores"][p]["name"] = f"{n}スタジオ"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/functionjunction.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address_memo"])
