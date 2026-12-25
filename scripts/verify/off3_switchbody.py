#!/usr/bin/env python3
"""SWITCH BODY（/gyms/switchibody/okayama 岡山駅前店・/gyms/switchbody/fukuyama 福山駅前店）の公式の値を書き写す（区分③やり直し・batch5）。
公式：switchbody-dietgym.com（/facility 店舗一覧、/gymdetail01/ 福山・/gymdetail02/ 岡山、/price 料金）。
当サイトでは switchbody（福山）と switchibody（岡山）が別ブランド登録だが、公式は同じ SWITCH BODY（S-Style Group）。
このスクリプトは off3_switchbody.py からも呼ばれる（ブランド名はファイル名から決める）。
・シェイプアップコースは「158,400円（税込174,240円）」の表記 → 税込の金額を price に
・支払い方法のうちクレジットカード・お振込みは画像（alt）のみで文字は分割（2〜36分割）の説明だけ
・最寄駅・徒歩分・定休日の記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://switchbody-dietgym.com/"
BR = re.sub(r"^off3_|\.py$", "", os.path.basename(sys.argv[0]))
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    for x in xs: assert x in s, x
fa = rd("switchbody-dietgym_com_facility.html"); pr = rd("switchbody-dietgym_com_price.html")
ST = {}
for m in re.finditer(r"SWITCH BODY (\S+店) \| 営業時間 \| ([^|]+) \| 住所 \| 〒[\d\-]+ \| ([^|]+) \| ([^|]+) \| 電話番号", fa):
    ST[m.group(1)] = {"name": "SWITCH BODY " + m.group(1), "hours": m.group(2).strip(), "address": m.group(3).strip() + " " + m.group(4).strip()}
PL = [{"label": "2週間トライアルコース 4回・2週間 29,800円（税込）", "count": 4, "minutes": None, "price": 29800}]
_pi = pr.find("2名様ペアでトレーニングをします")
for pre, seg in (("", pr[:_pi]), ("ペア", pr[_pi:pr.find("ペアシェイプアップコースを継続")])):
    for c, mo, ex, inc in re.findall(r"\| (\d+) \| 回 \| (\d)ヶ月間 \| ([\d,]+) \| 円 \| （税込 \| ([\d,]+) \| 円）", seg):
        PL.append({"label": f"{pre}シェイプアップコース {c}回・{mo}ヶ月間 {ex}円（税込{inc}円）", "count": int(c), "minutes": None, "price": int(inc.replace(",", ""))})
need(pr, "コース回数 | ダイエット期間目安 | 価格 | （税込） | 4 | 回 | 2週間 | 29,800 | 円", "入会金や年会費などは一切なく", "※ 2分割〜最大36分割まで出来ます。", "※ 毎月5日の引き落としになります。")
DET = {"switchibody": ("/gyms/switchibody/okayama", "岡山駅前店", "gymdetail02_"), "switchbody": ("/gyms/switchbody/fukuyama", "福山駅前店", "gymdetail01_")}
path, nm, det = DET[BR]
d = rd(f"switchbody-dietgym_com_{det}.html")
need(d, "ウエアやタオルも置いてあり、シューズもお預かりができますので、手ぶらで通えることが可能です。", "ウェアやお水、トレーニング後のプロテインなどもすべて無料です。", "体験トレーニングをご希望の方はご新規様限定で無料で行なっております")
o = {"src": B + det.rstrip("_") + "/", **ST[nm], "closed": None, "access": None, "access_memo": "公式に最寄駅・徒歩分の記載なし"}
tp = re.search(r"([\d,]+)円\(税込\)の費用以外は一切かかりません", d).group(1)
if tp != "29,800":
    o["plans_memo"] = f"2週間トライアルコースの金額が公式の中で食い違う：料金ページ（/price）は29,800円（税込）、{nm}の店舗ページのQ&Aは「{tp}円(税込)の費用以外は一切かかりません」（画像の説明文も{tp}円）。料金ページの値を入れ、どちらを採るかは決めない"
out = {"brand": BR, "list_url": B + "facility", "common": {"price_src": B + "price", "plans": PL,
    "plans_memo": "1回の時間は画面の文字に無い（店舗ページの画像の説明文に「パーソナルトレーニング55分」）。サブスクコース（/womens-subsc-training）の金額は画面の文字に無い",
    "fee": {"text": "入会金・年会費なし", "prices": [0]},
    "trial": {"text": "無料体験トレーニング（カウンセリング付き・ご新規様限定）", "prices": [0], "src": B + det.rstrip("_") + "/"}, "trial_src": B + det.rstrip("_") + "/",
    "payment": {"text": "分割払い（2分割〜最大36分割・毎月5日の引き落とし）。クレジットカード・お振込みは画像のみの表示", "kinds": ["分割・ローン"], "src": B + "price", "memo": "クレジットカード・お振込みは画像（alt）でのみ表示"}, "payment_src": B + "price",
    "rental": {"text": "ウエア・タオルあり（ウェアは無料）。シューズはお預かり", "items": {"ウェア": "無料", "タオル": "あり"}, "src": B + det.rstrip("_") + "/"}, "rental_src": B + det.rstrip("_") + "/"},
    "stores": {path: o}}
json.dump(out, open(os.path.join(ROOT, f"docs/verify-2026/official3/{BR}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(BR, o, [(q["label"], q["price"]) for q in PL])
