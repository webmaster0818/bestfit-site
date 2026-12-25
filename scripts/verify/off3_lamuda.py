#!/usr/bin/env python3
"""LAMUDA Body Make Club（/gyms/lamuda/*・1店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：lamuda.co（/access 住所・営業日、/course 料金・支払い・レンタル、/ladies-plan 女性限定プラン、/faq 体験・支払い、/info/20210828 受付状況）
・年会費制：年会費270,000円（税込297,000円）＋パーソナルトレーニング1回（50分）6,600円（税込）。入会金の記載なし
・女性限定お弁当付きプラン：価格は画像（ladies-price_pc.png）のみ。画像の文字＝「年会費・トレーニング15回分・お弁当20食分 人数限定 ¥399,800（税込）／今ならオーガニックマルチミネラルビタミン2ヶ月分プレゼント」（2026-12-25目視）
・無料カウンセリング・無料体験トレーニング（15〜20分）。支払い：現金・銀行振込・クレジットカード・電子マネー・QRコード
・2026/01/19「新規入会をご検討されている皆様へ」：全営業日満員・新規入会は概ね3カ月〜1年待ち
・最寄駅・徒歩分数の記載なし。店名（宇都宮店）の表記なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://lamuda.co/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def has(t, *ss):
    for s in ss: assert s in t, s
ac = rd("lamuda_co_access.html"); co = rd("lamuda_co_course.html"); fq = rd("lamuda_co_faq.html"); lp = rd("lamuda_co_ladies-plan.html"); nt = rd("lamuda_co_info_20210828.html")
has(ac, "栃木県宇都宮市駅前通り3-4-5 U-SQUARE 8F", "営業日/月曜〜土曜 10:00〜23:00 定休日/日曜")
has(co, "年会費 | ¥ | 270,000 | (税込 ¥297,000)", "パーソナルトレーニング料金 1回（50分） | ¥ | 6,000 | (税込 ¥6,600)",
    "現金・銀行振込・クレジットカード・電子マネー・QRコードにてお支払い可能です。", "レンタルウェア+タオル(無料)", "キープシューズ(無料)")
has(fq, "1人あたり15～20分程度のお時間をいただきます。", "現金、銀行振込、クレジットカード、電子マネーに対応しております。")
has(lp, "女性限定 お弁当付きプラン", "※ トレーニング16回目以降は1回6,000円(税抜)になります。")
has(nt, "新規のご入会につきましては、概ね３カ月～１年ほどお待ちいただいております。", "現在すべての営業日において満員のご入会をいただいております。")
o = {"src": B + "access", "price_src": B + "course", "trial_src": B + "faq",
     "name_memo": "公式は「LAMUDA Body Make Club」の1店のみで、店名（宇都宮店）の表記なし",
     "address": "栃木県宇都宮市駅前通り3-4-5 U-SQUARE 8F", "access": "",
     "access_memo": "公式に最寄駅・徒歩分数の記載なし（「お客様専用駐車場をご用意」のみ）",
     "hours": "月曜〜土曜 10:00〜23:00", "closed": "日曜",
     "plans": [
         {"label": "パーソナルトレーニング料金 1回（50分）6,600円（税込・税抜6,000円）※別途 年会費297,000円（税込）", "count": 1, "minutes": 50, "price": 6600},
         {"label": "女性限定 お弁当付きプラン（年会費・トレーニング15回分・お弁当MEALLAB 20食分）人数限定 399,800円（税込）※画像の表記", "count": 15, "minutes": None, "price": 399800,
          "memo": "価格は ladies-plan ページの画像（ladies-price_pc.png）のみ。16回目以降は1回6,000円(税抜)（本文）"}],
     "fee": {"text": "年会費270,000円（税込297,000円）。全コース年会費制で、トレーニング初日に年会費と初回トレーニング料金を支払う。入会金の記載なし", "prices": [297000],
             "memo": "公式は「入会金」ではなく「年会費」（1年間の食事管理・定期カウンセリング・測定を含む）"},
     "trial": {"text": "無料体験トレーニング（1人あたり15～20分程度）・無料カウンセリング", "prices": [0], "src": B + "faq"},
     "payment": {"text": "現金・銀行振込・クレジットカード・電子マネー・QRコード。分割はお客様のクレジットカードの分割払い（/course）", "kinds": ["現金", "銀行振込", "クレジットカード", "電子マネー", "QRコード"], "src": B + "course"},
     "rental": {"text": "レンタルウェア+タオル（無料）・キープシューズ（無料・シューズの預かり）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "course"},
     "campaign": {"text": "女性限定お弁当付きプラン：今ならオーガニックマルチミネラルビタミン2ヶ月分プレゼント（画像の表記）", "src": B + "ladies-plan", "until": None},
     "notice": {"text": "新規入会は概ね3カ月～1年待ち（2026年1月現在、全営業日が満員。無料カウンセリング・無料体験はweb予約の受付可能枠で受付）", "src": B + "info/20210828"}}
out = {"brand": "lamuda", "list_url": B, "common": {}, "stores": {"/gyms/lamuda/utsunomiya": o}}
# 画像を目で読んだ行のメモに画像URLを残す（tomomi-2 1585959540984258611）。2026-12-25 saburo-2 も画像を開いて値を確認済み
_IMGS = [('399,800', 'https://lamuda.co/img/ladies-price_pc.png')]
for _o in [out.get("common", {})] + list(out["stores"].values()):
    for _q in _o.get("plans") or []:
        for _k, _u in _IMGS:
            if _k in _q["label"] and "画像から書き写し" not in (_q.get("memo") or ""):
                _q["memo"] = ("画像から書き写し：" + _u + "　" + (_q.get("memo") or "")).strip(); break
for _o in [out.get("common", {})] + list(out["stores"].values()):
    for _q in _o.get("plans") or []:
        if "399,800" in _q["label"]: _q["src"] = "https://lamuda.co/ladies-plan"  # 人数限定の条件つき料金（画像は ladies-plan ページ）
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lamuda.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("lamuda ok", [(q["label"][:20], q["price"]) for q in o["plans"]])
