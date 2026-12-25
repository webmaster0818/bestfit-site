#!/usr/bin/env python3
"""QUALITAS（/gyms/qualitas/*）の公式の値を書き写す（区分③やり直し）。
公式は店ごとに別サイト：
・神楽坂店＝qualitas-kagurazaka.com（トップの店舗詳細・/price/）
・青山外苑前店＝qualitas-conditioning.com/studio/minamiaoyama/（ブランド総合サイト。店舗ページに載る店舗ドメイン qualitas-aoyama-gaienmae.com は 2026-12-25 に DNS 解決できず取得不可）
・早稲田店＝Kirei by QUALITAS 早稲田店 kirei-qualitas.com（女性専用セミパーソナル。トップ・/price-system/・/questions/）
ブランド総合サイトの店舗一覧は神楽坂店・青山外苑前店の2店（早稲田は別ブランド Kirei のサイトで案内）。
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
num = lambda x: int(x.replace(",", ""))
K = "https://qualitas-kagurazaka.com/"; Q = "https://qualitas-conditioning.com/"; W = "https://kirei-qualitas.com/"
kt = rd("qualitas-kagurazaka_com_.html"); kp = rd("qualitas-kagurazaka_com_price_.html")
qa = rd("qualitas-conditioning_com_studio_minamiaoyama_.html"); qt = rd("qualitas-conditioning_com_.html")
wt = rd("kirei-qualitas_com_.html"); wp = rd("kirei-qualitas_com_price-system_.html"); wq = rd("kirei-qualitas_com_questions_.html")
out = {"brand": "qualitas", "list_url": Q, "common": {}, "stores": {}}
# ---- 神楽坂店
PLk = []
for c, p, per in re.findall(r"90分 / ?\|? ?月(\d)回 \| ([\d,]+)円 \| 1回あたり([\d,]+)円", kp):
    PLk.append({"label": f"月額プラン 90分 / 月{c}回 {p}円（税込・1回あたり{per}円）", "count": int(c), "minutes": 90, "price": num(p)})
for c, p, per, lim in re.findall(r"(\d+)回券 \| ([\d,]+)円 \| 1回あたり([\d,]+)円 \| (\d+ヶ月間)", kp):
    PLk.append({"label": f"回数券プラン {c}回券 {p}円（税込・1回あたり{per}円・有効期限{lim}）", "count": int(c), "minutes": None, "price": num(p), "memo": "回数券の1回の時間の記載なし"})
assert len(PLk) == 7, PLk
assert "※表示価格は全て税込みです。" in kp and "2026年12月31日まで限定‼︎ | 総額25,300円分がお得に | ※体験レッスン当日に入会したお客様に限ります。 | 体験レッスン | 8,800円 | → | 無料 | 入会金 | 16,500円 | → | 無料" in kp
assert "支払い方法は何がありますか？ | クレジットカードのみ承っております。" in kt
m = re.search(r"店舗名 \| QUALITAS 神楽坂店 \| 住所 \| (.+?) \| 最寄駅 \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", kt)
ad, ac, hr, cl = m.groups()
ad = ad.replace(" | F", "F").replace(" | ", " "); ac = ac.replace("牛込 | 神楽坂駅", "牛込神楽坂駅").replace(" | ", "／")
out["stores"]["/gyms/qualitas/kagurazaka"] = {
    "src": K, "price_src": K + "price/", "name": "神楽坂店", "address": ad, "access": ac, "hours": hr, "closed": cl, "plans": PLk,
    "plans_memo": "月額プラン限定オプション（サクッとトレーニング45分5,000円・サクッとエステ）はオプションのため除外",
    "fee": {"text": "入会金16,500円（税込）→ 体験レッスン当日入会で無料（2026年12月31日まで）", "prices": [16500, 0]},
    "trial": {"text": "体験レッスン8,800円（税込）→ 体験レッスン当日入会で無料（2026年12月31日まで）", "prices": [8800, 0], "src": K + "price/"}, "trial_src": K + "price/",
    "payment": {"text": "クレジットカードのみ承っております（回数券プランは一括払いのみ）", "kinds": ["クレジットカード"], "src": K},
    "rental": {"text": "レンタルウェア、シューズ、タオル、靴下、ミネラルウォーター、セッション後のプロテインをすべて無料で提供", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": K},
    "campaign": {"text": "体験レッスン当日入会で体験レッスン8,800円→無料・入会金16,500円→無料（総額25,300円分）", "src": K + "price/", "until": "2026年12月31日まで"},
    "address_memo": "公式（店舗サイトの店舗詳細・ブランド総合サイトの店舗一覧）はいずれも「東京都新宿区神楽坂3-6 丸岡ビル 3F」。当サイトの矢来町80-14 KAGURA'S 1F は公式のどのページにも無い。沿革に「2025年06月｜QUALITAS神楽坂店リニューアルオープン」",
    "access_memo": "店舗サイトは「飯田橋駅B3出口徒歩2分／神楽坂駅1a出口徒歩6分／牛込神楽坂駅1a出口徒歩4分」、ブランド総合サイトの店舗一覧は「飯田橋駅徒歩2分／牛込神楽坂駅徒歩5分／神楽坂駅徒歩8分」で、公式の中で分数が食い違う。店舗サイトの値を採用"}
assert "東京都新宿区神楽坂3-6 丸岡ビル 3F | アクセス | 東京メトロ東西線「飯田橋駅」徒歩2分 | 都営大江戸線「牛込神楽坂駅」徒歩5分 | 東京メトロ東西線「神楽坂駅」徒歩8分" in qt
# ---- 青山外苑前店
PLa = []
for nm, c, p, per in re.findall(r"(\w+ Plan)（90分 × 月(\d)回） \| 月額 \| ([\d,]+) \| 円 \| （ \| 1回あたり([\d,]+)円", qa):
    PLa.append({"label": f"月額プラン {nm}（90分 × 月{c}回）月額{p}円（税込・1回あたり{per}円）", "count": int(c), "minutes": 90, "price": num(p)})
assert len(PLa) == 4, PLa
assert "体験レッスン | 8,800 | 円 | ※当日入会で無料 | 入会金 | 55,000 | 円 | ※当日入会で33,000円" in qa and "※表示価格は全て税込みです。" in qa
m = re.search(r"店舗名 \| QUALITAS 青山外苑前店 \| 公式サイト \| (\S+) \| Instagram \| \S+ \| 住所 \| (.+?) \| 最寄駅 \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", qa)
site, ad, ac, hr, cl = m.groups()
out["stores"]["/gyms/qualitas/minamiaoyama"] = {
    "src": Q + "studio/minamiaoyama/", "price_src": Q + "studio/minamiaoyama/", "name": "青山外苑前店", "address": ad, "access": ac.replace(" | ", "／"), "hours": hr, "closed": cl, "plans": PLa,
    "fee": {"text": "入会金55,000円（税込）※当日入会で33,000円", "prices": [55000, 33000]},
    "trial": {"text": "体験レッスン8,800円（税込）※当日入会で無料", "prices": [8800, 0], "src": Q + "studio/minamiaoyama/"}, "trial_src": Q + "studio/minamiaoyama/",
    "payment": None, "payment_src": Q + "faq/", "payment_memo": "ブランド総合サイト（店舗ページ・FAQ）に支払い方法の記載なし。神楽坂店サイトの「クレジットカードのみ」は他店のため流用しない",
    "rental": {"text": "すべてのプランについてくる無料サービス：レンタルフルセット（レンタルウェア（上下）、タオル、レンタルシューズ、ミネラルウォーター）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": Q + "price-plan/"},
    "campaign": {"text": "体験レッスン当日入会で体験レッスン8,800円→無料・入会金55,000→33,000円", "src": Q + "studio/minamiaoyama/", "until": None},
    "address_memo": f"店舗ページに載る公式サイト {site} は 2026-12-25 に DNS 解決できず取得不可。ブランド総合サイトの店舗ページと店舗一覧の値"}
assert "東京都港区南青山2-27-11 Hilltop青山 2F" in qt
# ---- 早稲田店（Kirei by QUALITAS）
PLw = []
for c, p, per in re.findall(r"月(\d)回プラン \| (?:1回あたり\d+%お得 \| )?月額 \| ([\d,]+) \| 円 \| １回あたり： \| ?税込([\d,]+)円", wp.replace("１回あたり：税込", "１回あたり： | 税込")):
    PLw.append({"label": f"月{c}回プラン 月額{p}円（税込・1回あたり{per}円）セミパーソナル", "count": int(c), "minutes": 50, "price": num(p), "memo": "女性専用セミパーソナル（専用ブースでのレッスン）。50分はトップ・料金ページの比較表の「レッスン時間 50分」"})
assert len(PLw) == 3, PLw
assert "単発チケット（会員様限定） | 1回 | 5,500 | 円" in wp and "月4回・6回・8回・通い放題の4つのプランをご用意しております" in wp
PLw.append({"label": "単発チケット（会員様限定）1回5,500円（税込）", "count": 1, "minutes": 50, "price": 5500})
assert "会費はすべて、お客様のクレジットカードからの自動御引き落としとなっております。" in wq
m = re.search(r"店舗名 \| (Kirei by QUALITAS早稲田店) \| 住所 \| (.+?) \| 最寄駅 \| (.+?) \| 駐輪場 \| .+? \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \|", wt)
nm, ad, ac, hr, cl = m.groups()
out["stores"]["/gyms/qualitas/waseda"] = {
    "src": W, "price_src": W + "price-system/", "name": nm, "name_mismatch": True,
    "name_memo": "公式の店名は「Kirei by QUALITAS早稲田店」（女性専用セミパーソナルジム・別サイト kirei-qualitas.com）。ブランド総合サイト qualitas-conditioning.com の店舗一覧には無い（沿革に「2021年11月｜Kirei by QUALITAS早稲田店オープン」）",
    "address": ad, "access": ac, "hours": re.sub(r"\s+", " ", hr.replace(" | ", " / ")), "closed": cl, "plans": PLw,
    "plans_memo": "料金ページの見出しは「月4回・6回・8回・通い放題の4つのプラン」だが、表に通い放題プランの金額は無い",
    "fee": {"text": "入会金16,500円（税込）→ 体験レッスン当日入会で無料", "prices": [16500, 0]},
    "trial": {"text": "体験レッスン5,500円（税込）→ 体験レッスン当日入会で無料", "prices": [5500, 0], "src": W + "price-system/"}, "trial_src": W + "price-system/",
    "payment": {"text": "会費はすべて、お客様のクレジットカードからの自動御引き落とし", "kinds": ["クレジットカード"], "src": W + "questions/"},
    "rental": {"text": "レンタルウェア（上下）、タオル、レンタルシューズ、ミネラルウォーターを無料で提供", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": W + "price-system/"},
    "campaign": {"text": "体験レッスン当日入会で体験レッスン5,500円→無料・入会金16,500円→無料・初月会費から10,000円割引", "src": W + "price-system/", "until": None,
                 "memo": "お得額の合計がトップでは「総額32,000円分」、料金ページでは「総額30,800円分」と食い違う"}}
assert "総額32,000円分が | お得に" in wt and "総額30,800円分がお得に" in wp
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/qualitas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
    for q in o["plans"]: print("   ", q["label"], q["count"], q["minutes"], q["price"])
