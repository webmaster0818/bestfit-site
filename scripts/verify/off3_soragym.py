#!/usr/bin/env python3
"""SORAGYM（/gyms/soragym/*）の公式の値を書き写す（区分③やり直し）。
公式：soragym.com（/ が千歳烏山店、/todoroki/ が等々力店。ACCESS欄で相互リンク）。
・両ページとも料金：入会金¥55,000、トータルビューティーボディメイクコース（60分）2ヶ月/16回 ¥176,000（すべて税込）
・住所・最寄り駅・営業時間・定休日・体験料金・支払い方法は画面の文字に記載なし（ACCESS欄は Google マップの埋め込みのみ）
・ウェア・タオル・お水は無料
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://soragym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
out = {"brand": "soragym", "list_url": B, "common": {}, "stores": {}}
for p, f, u, nm in (("/gyms/soragym/todoroki", "soragym_com_todoroki_.html", B + "todoroki/", "等々力店"), ("/gyms/soragym/chitosekarasuyama", "soragym_com_.html", B, "千歳烏山店")):
    s = rd(f)
    m = re.search(r"Price \| 入会金 \| ※すべて税込の金額です。 \| ¥([\d,]+) \| (トータルビューティーボディメイクコース) \| （(\d+)分） \| (\d+)ヶ月/(\d+)回 \| ¥([\d,]+)", s)
    assert m and "ウェア・タオル・お水も無料なので" in s and f"ACCESS | {nm}" in s
    fee, cname, mi, mo, c, pr = m.groups()
    assert not re.search(r"〒\d|徒歩\d|営業時間", s)
    out["stores"][p] = {"src": u, "name": "SORAGYM " + nm, "address": None, "access": "", "hours": None, "closed": None,
        "address_memo": "公式ページの画面の文字に住所の記載なし（ACCESS欄は店名と Google マップの埋め込みのみ）",
        "price_src": u, "plans": [{"label": f"{cname}（{mi}分）{mo}ヶ月/{c}回 ¥{pr}（税込）", "count": int(c), "minutes": int(mi), "price": int(pr.replace(",", ""))}],
        "fee": {"text": f"入会金 ¥{fee}（税込）", "prices": [int(fee.replace(",", ""))]},
        "trial": None, "trial_memo": "公式に体験料金の記載なし（お問い合わせフォームに「カウンセリング希望日時」の欄のみ）",
        "payment": None, "rental": {"text": "ウェア・タオル・お水も無料（シューズの記載なし）", "items": {"ウェア": "無料", "タオル": "無料"}}}
for _p, _o in out["stores"].items():
    _o["hold"] = "住所を確かめられる文字が公式に無い（埋め込み地図のみ。tomomi-2 も地図を確認 1585959540984258611）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/soragym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], o["plans"], o["fee"])
