#!/usr/bin/env python3
"""Gym gym（六本木・区分②）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：gymgym.net（/access/ 住所・アクセス・営業時間、/plan/ 料金・入会金・支払い方法・営業時間、トップ レンタル）
・料金：/plan/ の表は1周年キャンペーン（10%割引）適用後の金額で、各欄に「通常 …円」を併記 → 通常価格を書き写し、割引は campaign に
・入会金：新規入会特典 入会金0円／体験：無料体験（「無料体験を予約する」・注意事項の「無料体験当日」）
・支払い：電子決済 PayPay・クレジットカード（MasterCard/JCB/American Express/VISA）。月会費プランは毎月15日に自動引き落とし
・レンタル：トップ「ウェア、タオル、シューズまで全て無料レンタルが可能です。」
使い方：python3 scripts/verify/off2_gymgym.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://gymgym.net"; ACC = f"{B}/access/"; PR = f"{B}/plan/"; TOP = f"{B}/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u): return " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def yen(x): return int(x.replace(",", ""))
ac, pr, top = page(ACC), page(PR), page(TOP)
addr = re.search(r"アクセス \| 〒[\d-]+ \| (.+?) \| ACCESS", ac).group(1)
acc = re.search(r"ACCESS \| アクセス \| (.+?) \| INFO", ac).group(1).replace(" | ", "／")
assert "営業時間： 月〜日　9:00 AM - 9:00 PM" in ac and "営業時間：月〜日 9:00〜21:00（年中無休）" in pr
PL = []
for c, b, cp1, n1, cp2, n2, lim in re.findall(r"\| (16|32|48)回 \| ＋(\d)回 特典 \| ([\d,]+) \| 円 \| 通常 ([\d,]+)円 ／ 実質1回あたり [\d,]+円 \| ([\d,]+) \| 円 \| 通常 ([\d,]+)円 ／ 実質1回あたり [\d,]+円 \| (\d+日)", pr):
    PL.append({"label": f"チケットプラン スタンダード {c}回 通常{n1}円（税込・1回60分・有効期限{lim}）", "count": int(c), "minutes": 60, "price": yen(n1), "name_re": "スタンダード|^(?!.*エグゼクティブ)"})
    PL.append({"label": f"チケットプラン エグゼクティブ {c}回 通常{n2}円（税込・1回60分・有効期限{lim}）", "count": int(c), "minutes": 60, "price": yen(n2), "name_re": "エグゼクティブ|^(?!.*スタンダード)"})
for c, cp1, n1, cp2, n2, mo in re.findall(r"\| 月(\d)回 \| ([\d,]+) \| 円 \| /月 \| 通常 ([\d,]+)円 ／ 1回あたり [\d,]+円 \| ([\d,]+) \| 円 \| /月 \| 通常 ([\d,]+)円 ／ 1回あたり [\d,]+円 \| (\dヶ月)", pr):
    PL.append({"label": f"月会費プラン スタンダード 月{c}回 通常{n1}円/月（税込・1回60分・最低継続期間{mo}）", "count": int(c), "minutes": 60, "price": yen(n1), "name_re": "スタンダード|^(?!.*エグゼクティブ)"})
    PL.append({"label": f"月会費プラン エグゼクティブ 月{c}回 通常{n2}円/月（税込・1回60分・最低継続期間{mo}）", "count": int(c), "minutes": 60, "price": yen(n2), "name_re": "エグゼクティブ|^(?!.*スタンダード)"})
assert len(PL) == 12, PL
for w in ("新規入会特典 | COUPON | 入会金 | 0 | 円", "お支払い方法 | 電子決済 | PayPay | クレジットカード | MasterCard/JCB/ | American Express/VISA", "※月会費プランは、毎月15日に自動引き落としとなります。",
          "1周年キャンペーン | （2026年11月1日〜12月31日） | 1周年記念 全コース | 10%OFF"):
    assert w in pr, w
assert "ウェア、タオル、シューズまで全て無料レンタルが可能です。" in top
o = {"src": ACC, "price_src": PR, "trial_src": PR, "name": "Gym gym（六本木）", "address": addr, "access": acc, "hours": "月〜日 9:00〜21:00", "closed": "年中無休",
     "hours_memo": "料金ページ「営業時間：月〜日 9:00〜21:00（年中無休）」。アクセスページは「月〜日 9:00 AM - 9:00 PM」（同じ時間）",
     "name_memo": "公式は1店舗のみで店名の記載なし（所在地 六本木5丁目）",
     "plans": PL,
     "plans_note": "スタンダードはスタンダードトレーナーを指名でき、水曜・土曜を除く週5日予約可。エグゼクティブは全トレーナーを指名でき全曜日予約可",
     "fee": {"text": "新規入会特典 入会金0円", "prices": [0]},
     "trial": {"text": "無料体験", "prices": [0], "src": PR},
     "payment": {"text": "電子決済 PayPay・クレジットカード（MasterCard/JCB/American Express/VISA）。月会費プランは毎月15日に自動引き落とし", "kinds": ["PayPay", "クレジットカード"], "src": PR},
     "rental": {"text": "ウェア、タオル、シューズまで全て無料レンタル", "items": {"ウェア": "無料", "タオル": "無料", "シューズ": "無料"}, "src": TOP},
     "campaign": {"text": "1周年キャンペーン 全コース10%OFF（2026年11月1日〜2026年12月31日のご契約が対象・初回ご契約時のみ。チケットプランは初回ご購入分、月会費プランは最低継続期間中）。無料トレーニングチケット最大3枚（16回＝1枚、32回＝2枚、48回＝3枚）。体験当日のご入会で遺伝子検査無料（15,400円相当）",
                  "src": PR, "until": "2026-12-31"}}
out = {"brand": "gymgym", "checked": "2026-12-25", "list_url": TOP, "common": {}, "stores": {"/gyms/gymgym/roppongi": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/gymgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(addr, acc); [print(q["label"]) for q in PL]
