#!/usr/bin/env python3
"""CALORE（/gyms/calore/toyonaka）の公式の値を書き写す（区分③やり直し）。
公式：calore-gym.com（店名・住所で特定）。/access（住所）、トップ（住所・営業時間・体験・入会金）、/price（料金・キャンペーン）、よくある質問（定休日・レンタル）。
・月額制 月4回29,000円／月6回42,000円／月8回54,000円、短期集中 2ヶ月全16回167,000円／3ヶ月全24回232,000円／6ヶ月全48回395,000円（1回60分＝トレーニング50分＋ストレッチ10分）
・入会金30,000円（体験当日のご入会で0円）。体験無料（90分）。ウェア・シューズ・タオル無料。支払い方法の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://calore-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("calore-gym_com_.html"); pr = rd("calore-gym_com_price_.html"); ac = rd("calore-gym_com_access_.html")
FAQ = "calore-gym_com__e3_82_88_e3_81_8f_e3_81_82_e3_82_8b_e8_b3_aa_e5_95_8f_.html"; fq = rd(FAQ)
FQU = B + "%e3%82%88%e3%81%8f%e3%81%82%e3%82%8b%e8%b3%aa%e5%95%8f/"
a = re.search(r"CALORE\(カローレ\)豊中店 \| 〒[\d-]+ \| (.+?) \| TEL", ac).group(1)
h = re.search(r"営業時間：(.+?) \|", top).group(1)
def num(x): return int(x.replace(",", ""))
PL = [{"label": f"月額制プラン 月{c}回 {p}円（1回60分＝トレーニング50分＋ストレッチ10分）", "count": int(c), "minutes": 60, "price": num(p)}
      for c, p in re.findall(r"月(\d)回 \| ([\d,]+)円 \| / \| 1回あたり", pr[:pr.find("短期集中プラン")])]
PL += [{"label": f"短期集中プラン {m}ヶ月週2回/全{c}回 {p}円（1回60分・血液検査・毎日サポート付き）", "count": int(c), "minutes": 60, "price": num(p)}
       for m, c, p in dict.fromkeys(re.findall(r"(\d)ヶ月週2回/全(\d+)回 \| ([\d,]+)円", pr))]
assert len(PL) == 6, PL
assert "定休日は不定休でいただいております" in fq and "30,000円→当日入会で0円" in pr and "無料（90分）" in top
o = {"src": B + "access/", "name": "CALORE(カローレ)豊中店", "address": a, "access": "阪急宝塚線の豊中駅の南改札口から徒歩1分",
     "hours": h, "closed": "不定休",
     "hours_memo": "⚠時刻の組は一致するが曜日の割り当てが違う：当サイトは日曜を9:00~22:00としているが、公式は土日祝11:00〜20:00。最終受付は平日21時・土日祝19時（よくある質問）。定休日は「不定休」（よくある質問）",
     "access_memo": "アクセスはよくある質問の記載（トップ・アクセスページは「阪急豊中駅徒歩1分」）"}
out = {"brand": "calore", "list_url": B + "access/", "common": {"price_src": B + "price/", "plans": PL,
    "fee": {"text": "入会金30,000円（体験当日のご入会で0円）", "prices": [30000, 0], "fix": "30,000円を主にし、「体験当日のご入会で0円」を添える"},
    "trial": {"text": "体験トレーニング無料（90分）", "prices": [0], "src": B},
    "payment": None, "payment_src": FQU,
    "rental": {"text": "ウェア・シューズ・タオル・水分など全て無料で貸し出し", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": FQU},
    "campaign": {"text": "短期集中コース限定で3つのキャンペーンから1つ選択（痩せ得キャンペーン：-1kgごとに3,000円キャッシュバック・上限40,000円／Amazonギフト最大50,000円分／モニター30%・10%OFF）", "src": B + "price/", "until": None}},
    "stores": {"/gyms/calore/toyonaka": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/calore.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(a, "|", h); [print(q["label"], q["price"]) for q in PL]
