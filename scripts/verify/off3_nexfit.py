#!/usr/bin/env python3
"""Nexfit for Personal（/gyms/nexfit/*・センター南の1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：personal.nexfit-yokohama.com（/access/ 所在地・営業時間、/price/ 料金プラン、/faq/ 入会金・支払い）
・料金（すべて税込）：コンディショニングパーソナル（60分・90分）とボディメイクパーソナル（60分・30分）のチケット・月額定期を書き写す。
  for Care（オールハンド筋膜リリース整体）とメンバーズ（フェイスリフト等を含む）は除外。〈初回限定〉の3回お試しチケットは条件つき価格
・体験〈初回限定〉：ボディメイク50分2,970円・80分4,950円（通常11,550円）、コンディショニング60体験80分5,980円（通常12,980円）・90体験110分8,980円（通常16,500円）
・入会金：FAQ「¥33,000（税込）※入会金は設定予定のため、詳細はLINEまたはお電話にて」。料金ページは「すべて税込・追加費用なし」
・支払い（FAQ）：現金・クレジットカード・各種キャッシュレス決済・銀行振込。ウェア・シューズ・タオル無料貸出
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://personal.nexfit-yokohama.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
ac = rd("personal_nexfit-yokohama_com_access_.html"); pr = rd("personal_nexfit-yokohama_com_price_.html"); fq = rd("personal_nexfit-yokohama_com_faq_.html")
has(ac, "Nexfit for Personal | 〒224-0006 | 神奈川県横浜市都筑区 | 荏田東4丁目8-3 | バースシティ港北センター南 202", "横浜市営地下鉄 | ブルーライン・グリーンライン | 「センター南駅」徒歩5分",
    "月・火・水・木・金 | 8:00 〜 22:00 | 最終受付 21:00", "土・日・祝日 | 7:00 〜 22:00 | 最終受付 21:00")
has(pr, "すべて税込・追加費用なし。", "・ウェア・シューズ・タオルの無料貸出")
has(fq, "入会金は | ¥33,000（税込） | です。", "※ 入会金は設定予定のため、詳細はLINEまたはお電話にてご確認ください。", "・現金 | ・クレジットカード | ・各種キャッシュレス決済 | ・銀行振込", "・平日：8:00〜22:00 | ・土日祝：7:00〜22:00")
def num(x): return int(x.replace(",", ""))
# 区間ごとに切り出す
SEG = [("コンディショニングパーソナル", 60, "チケットプラン | （60分コース）", "チケットプラン | （90分コース）"),
       ("コンディショニングパーソナル", 90, "チケットプラン | （90分コース）", "Body Make Personal | ボディメイク"),
       ("ボディメイクパーソナル", 60, "チケットプラン | （60分コース） | ダイエット", "チケットプラン | （30分コース）"),
       ("ボディメイクパーソナル", 30, "チケットプラン | （30分コース）", "for Care | オールハンド")]
PL = []
for name, mn, a, b in SEG:
    i = pr.find(a); j = pr.find(b, i + 1); assert i >= 0 and j > i, (a, b); seg = pr[i:j]
    for p in re.findall(r"3回お試しチケット〈初回限定〉 \| 初回限定 \| ¥([\d,]+)", seg):
        PL.append({"label": f"{name}（{mn}分）3回お試しチケット〈初回限定〉{p}円", "count": 3, "minutes": mn, "price": num(p)})
    for c, p in re.findall(r"(\d+)回チケット〈有効期限6ヵ月〉 \| ¥([\d,]+)", seg):
        PL.append({"label": f"{name}（{mn}分）{c}回チケット〈有効期限6ヵ月〉{p}円", "count": int(c), "minutes": mn, "price": num(p)})
    for c, p in re.findall(r"月(\d+)回(?:（\d+分）)? \| (?:おすすめ \| )?¥([\d,]+) \| /月", seg):
        PL.append({"label": f"{name}（{mn}分）月額定期プラン〈3ヵ月〜〉月{c}回 {p}円/月", "count": int(c), "minutes": mn, "price": num(p)})
assert len(PL) == 4 + 4 + 4 + 4 + 4 + 3 + 4 + 3, len(PL)
o = {"src": B + "access/", "price_src": B + "price/", "trial_src": B + "price/",
     "name_memo": "公式は「Nexfit for Personal」で、店名（センター南店）の表記なし",
     "address": "神奈川県横浜市都筑区荏田東4丁目8-3 バースシティ港北センター南 202",
     "access": "横浜市営地下鉄 ブルーライン・グリーンライン「センター南駅」徒歩5分",
     "hours": "平日 8:00〜22:00（最終受付21:00）／土日祝 7:00〜22:00（最終受付21:00）", "closed": None,
     "hours_memo": "「年末年始などの特別休業は事前にご案内」のみで定休日の記載なし",
     "plans": PL,
     "fee": {"text": "入会金33,000円（税込）※入会金は設定予定のため、詳細はLINEまたはお電話にて（FAQ）。料金ページは「すべて税込・追加費用なし」で入会金の記載なし", "prices": [33000],
             "memo": "FAQ の入会金は「設定予定」と但し書きつき。料金ページに入会金の記載なし"},
     "trial": {"text": "ボディメイク体験セッション〈初回限定〉50分2,970円・じっくり80分4,950円（通常11,550円）／コンディショニングパーソナル60体験〈初回限定〉80分5,980円（通常12,980円）・90体験110分8,980円（通常16,500円）",
               "prices": [11550, 2970, 4950, 12980, 5980, 16500, 8980], "src": B + "price/",
               "fix": "通常11,550円を主にし、「初回限定2,970円（50分）」を添える"},
     "payment": {"text": "現金・クレジットカード・各種キャッシュレス決済・銀行振込（FAQ）", "kinds": ["現金", "クレジットカード", "キャッシュレス決済", "銀行振込"], "src": B + "faq/"},
     "rental": {"text": "ウェア・シューズ・タオルの無料貸出", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "price/"}}
out = {"brand": "nexfit", "list_url": B + "access/", "common": {}, "stores": {"/gyms/nexfit/centers": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/nexfit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["price"])
