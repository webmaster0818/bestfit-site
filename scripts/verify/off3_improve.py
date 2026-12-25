#!/usr/bin/env python3
"""improve（/gyms/improve/*）の公式の値を書き写す（区分③やり直し）。
2026-12-25 時点で両店とも「HIBIQA」に名称変更。
・南林間店：improve-minamirinkan.com（HIBIQA南林間店）。トップ（アクセス・営業時間）、/menu/（料金・入会金1,100円・支払い 現金・クレジットカード）
・保土ヶ谷店：hibiqa.com/location-hodogaya/（住所・最寄り駅・体験3,980円）、hibiqa.com/menu/（料金）、/faq/（支払い：現金・各種クレジットカード・交通系IC）、
  営業時間はサイト共通フッター「保土ヶ谷店・中山店 10:00〜22:00 月曜〜日曜（不定休）」
・料金：パーソナル回数券（50/80/100/120分×1・5・10・20回券）、ボディメイク1〜3ヶ月（80分×8/16/24回）、ペア（南林間のみ、1名あたり）。整体は除く
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; M = "https://improve-minamirinkan.com/"; H = "https://hibiqa.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
mt = rd("improve-minamirinkan_com_.html"); mm = rd("improve-minamirinkan_com_menu_.html")
hh = rd("hibiqa_com_location-hodogaya_.html"); hm = rd("hibiqa_com_menu_.html"); hf = rd("hibiqa_com_faq_.html")
def n(x): return int(x.replace(",", ""))
def tickets(seg, kind, per=""):
    out = []
    for mi, a, b, c, d in re.findall(r"(\d+)分 \| ([\d,]+) \| ([\d,]+) \| 1回 [\d,]+ \| ([\d,]+) \| 1回 [\d,]+ \| ([\d,]+) \| 1回 [\d,]+", seg):
        for cnt, v in zip((1, 5, 10, 20), (a, b, c, d)):
            out.append({"label": f"{kind} {mi}分 {cnt}回券{per} {v}円（税込）", "count": cnt, "minutes": int(mi), "price": n(v)})
    return out
def bodymake(seg):
    return [{"label": f"ボディメイクプログラム {k}ヶ月コース 80分×全{c}回 {v}円（税込）", "count": int(c), "minutes": 80, "price": n(v)}
            for k, c, v in re.findall(r"(\d)ヶ月コース \| 80分 × 全(\d+)回 \| ([\d,]+) \| 円", seg)]
PM = bodymake(mm) + tickets(mm[mm.find("PERSONAL TRAINING"):mm.find("PAIR TRAINING")], "パーソナルトレーニング") + tickets(mm[mm.find("PAIR TRAINING"):mm.find("CONDITIONING")], "ペアトレーニング", "（1名あたり）")
assert len(PM) == 3 + 16 + 12, len(PM)
# hibiqa.com/menu/
pt = hm[hm.find("HIBIQAは50分～120分まで"):hm.find("ボディメイクプログラム | BODY MAKE")]
PH = [{"label": f"ボディメイクプログラム {k}ヶ月コース トレーニング{c}回（食事管理アドバイス付き）{v}円", "count": int(c), "minutes": None, "price": n(v)}
      for k, c, v in re.findall(r"(\d)ヶ月コース \| トレーニング回数 (\d+)回 \| 食事管理アドバイス付き \| ([\d,]+)", hm)]
for mi, seg in re.findall(r"(\d+)分コース \| (.+?)(?= \| \d+分コース| \| ※代表)", pt):
    for cnt, v in re.findall(r"(\d+)回券 \| ([\d,]+)", seg):
        PH.append({"label": f"パーソナルトレーニング {mi}分コース {cnt}回券 {v}円", "count": int(cnt), "minutes": int(mi), "price": n(v)})
assert len(PH) == 3 + 16, len(PH)
assert "入会金 | 通常1,100円（税込） | 。コース料金とは別に" in mm and "お支払い | 現金・クレジットカード |" in mm
assert "現金・各種クレジットカード・交通系ICでのお支払いが可能です。" in hf
assert "02 | カウンセリング＋ | 体験トレーニング | （所要時間：約90分） | 3,980 | 円" in hh
out = {"brand": "improve", "list_url": H, "common": {}, "stores": {}}
# 南林間
a = re.search(r"ACCESS \| 南林間駅から \| 徒歩2分 \| 住所 \| (.+?) \| (.+?) \| 電車 \| (.+?) \| 駐車場 .+? \| 営業時間 \| (.+?) \| (不定休)（", mt)
foot = re.search(r"HIBIQA 南林間店 \| 〒[\d\-]+ (.+?) \| (.+?) \| (.+?) \|", mm)
out["stores"]["/gyms/improve/minamirinkan"] = {"src": M, "name": "HIBIQA南林間店", "address": foot.group(1) + " " + foot.group(2), "access": a.group(3),
    "hours": a.group(4), "closed": a.group(5), "price_src": M + "menu/", "trial_src": M, "plans": PM,
    "fee": {"text": "入会金 通常1,100円（税込）。体験トレーニングだけの方・既に支払済みの方・退会後に再入会の方・2027年1月31日までにキャンペーンページから整体を申し込んだ方は不要", "prices": [1100, 0]},
    "trial": {"text": "体験トレーニング 3,980円（税込・約90分。カウンセリング＋トレーニング約45分）。無料カウンセリング（40〜60分）もあり", "prices": [3980], "src": M},
    "payment": {"text": "現金・クレジットカード（基本的に初回トレーニング日）", "kinds": ["現金", "クレジットカード"]},
    "rental": {"text": "ウェア・タオルは料金に含まれる（ボディメイク・パーソナル・ペア）。室内用シューズは持参（貸出はありません）", "items": {"ウェア": "無料", "タオル": "無料"}},
    "name_memo": "公式は「HIBIQA南林間店」（improve から名称変更。ドメインは improve-minamirinkan.com のまま）",
    "hours_memo": "公式トップは「9:00〜22:00（最終受付21:00） 不定休」、フッターは「9:00〜22:00（不定休）」"}
assert "ウェア・ | ウォーターサーバー | 含まれる | 含まれる | 含まれる" in mm and "室内用シューズ（貸出はありません）" in mm
# 保土ヶ谷
b = re.search(r"HIBIQA保土ヶ谷店/HODOGAYA \| 住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 最寄り駅 \| (.+?) \| (.+?) \| ※", hh)
fh = re.search(r"保土ヶ谷店・中山店 \| 【営業時間】(.+?) \| 【営業日】 (.+?) \|", hh)
out["stores"]["/gyms/improve/yokohama"] = {"src": H + "location-hodogaya/", "name": "HIBIQA保土ヶ谷店", "address": b.group(1) + " " + b.group(2), "access": b.group(3) + "／" + b.group(4),
    "hours": fh.group(1), "closed": "不定休", "price_src": H + "menu/", "trial_src": H + "location-hodogaya/", "plans": PH,
    "fee": None, "fee_memo": "hibiqa.com（店舗ページ・メニュー・FAQ）に入会金の記載なし",
    "trial": {"text": "カウンセリング＋体験トレーニング（約90分）3,980円。初回カウンセリング（約60分）は無料", "prices": [3980], "src": H + "location-hodogaya/"},
    "payment": {"text": "現金・各種クレジットカード・交通系IC", "kinds": ["現金", "クレジットカード", "交通系IC"]}, "payment_src": H + "faq/",
    "rental": {"text": "ウェア・タオル（フェイス・バス）・ウォーターサーバーのお水を利用可。シューズは無料でお預かり", "items": {"ウェア": "あり", "タオル": "あり"}},
    "name_memo": "公式は「HIBIQA保土ヶ谷店」（hibiqa.com）",
    "hours_memo": "営業時間はサイト共通フッターの「保土ヶ谷店・中山店 【営業時間】10:00〜22:00 【営業日】月曜〜日曜（不定休）」",
    "address_memo": "公式は「植木第3ビル2〜3階」（当サイトは2階）"}
assert "ウェア・タオル（フェイス・バス）・ウォーターサーバーのお水をご利用いただけます。シューズは無料でお預かりも可能" in hh
for _p, _o in out["stores"].items():
    if _o.get("name"):
        _o.update({"name_mismatch": True, "name_memo": "公式の表記どおり。「旧 IMPROVE」とは公式に書かれていないため、その説明は付けない。URL は今のまま（tomomi-2 1585959540984258611）"})
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/improve.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), len(o["plans"]))
