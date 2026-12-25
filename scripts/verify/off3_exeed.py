#!/usr/bin/env python3
"""EXEED（/gyms/exeed/*）の公式の値を書き写す（区分③やり直し）。
公式：exeed-yoyogi.jp/studiopage/<店>/ 。店舗ページが2種類ある
・旧型（赤羽・ひばりヶ丘・大泉学園・新宿代々木）：「料金プラン / 回数券一覧」に入会金0円・体験5,500円（当日入会で0円）・都度8,800円（50分）・回数券・定額コース・ダイエットプラン。
  FAQの支払い方法は「原則クレジットカード、お持ちでない場合は現金」。レンタルウェアあり（金額の記載なし）。※FAQ本文は全店「大泉学園店では」と書かれた共通文
・新型（春日部・西新井・南越谷・草加）：「初回体験トレーニング 無料」「入会金0円」「ウェア無料レンタル」、定額（月2/3/4回）・回数券（有効期限なし）・ダイエットプラン。
  FAQの支払い方法は「現金・クレジットカード・PayPay・銀行口座振替、最大24回の分割」。1回の時間は料金表に記載なし
使い方：python3 scripts/verify/off3_exeed.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/exeed.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def num(x): return int(x.replace(",", ""))
out = {"brand": "exeed", "list_url": cfg.get("list_url", ""), "common": {}, "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    s = " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
    o = {"src": u, "price_src": u}
    m = re.search(r"\| EXEED ?(\S+店) \|", s); o["name"] = m.group(1) if m else None
    m = re.search(r"営業時間 \| (.+?) \| 電話番号", s); o["hours"] = re.sub(r"\s+", "", m.group(1)).replace("|", "／") if m else ""
    m = re.search(r"住所 \| (.+?) \| 最寄り駅 \| (.+?) \| (?:Access|特徴)", s)
    o["address"] = m.group(1).replace(" | ", " ") if m else ""; acc = m.group(2) if m else ""
    acc = re.sub(r"(ライン|線) \| ", r"\1 ", acc); o["access"] = acc.replace(" | ", "／").replace("\u3000", " ")
    PL = []
    if "料金プラン / 回数券一覧" in s:
        t = s[s.index("料金プラン / 回数券一覧"):s.index("分割払いに対応")]
        o["fee"] = {"text": "入会金 0円", "prices": [0]}
        o["trial"] = {"text": "体験トレーニング 5,500円（税込）※当日入会により0円", "prices": [5500, 0], "fix": "通常5,500円を主にし、「当日入会で0円」を添える"}
        m = re.search(r"都度払い\(50分\) \| ([\d,]+)円", t); PL.append({"label": f"都度払い {m.group(1)}円（50分）", "count": 1, "minutes": 50, "price": num(m.group(1))})
        if "25 | 分ショートコース" in t:
            a, b = t.index("25 | 分ショートコース"), t.index("50 | 分コース")
            for c, pr in re.findall(r"月(\d)回 \| ([\d,]+)円", t[a:b]): PL.append({"label": f"定額 25分ショートコース（平日限定）月{c}回 {pr}円", "count": int(c), "minutes": 25, "price": num(pr)})
            for c, pr in re.findall(r"月(\d)回 \| ([\d,]+)円", t[b:t.index("Personal Ticket")]): PL.append({"label": f"定額 50分コース 月{c}回 {pr}円（最低3ヶ月）", "count": int(c), "minutes": 50, "price": num(pr)})
        for c, pr in re.findall(r"(\d+)回券 \| ¥([\d,]+)\(税込\)", t): PL.append({"label": f"回数券 {c}回券 {pr}円（50分）", "count": int(c), "minutes": 50, "price": num(pr)})
        m = re.search(r"2ヶ月コース \| \(50分×16回\) \| ¥([\d,]+)", t); PL.append({"label": f"ダイエットプラン 2ヶ月コース（50分×16回・食事サポート付）{m.group(1)}円", "count": 16, "minutes": 50, "price": num(m.group(1))})
        o["payment"] = {"text": "原則クレジットカード（お持ちでない場合は現金）", "kinds": ["クレジットカード", "現金", "分割・ローン"], "partial": True, "memo": "クレジットカードの分割（一括〜24回）可"}
        o["rental"] = {"text": "レンタルウェアあり（金額の記載なし）", "items": {"ウェア": "あり"}}
    else:
        t = s[s.index("初回体験トレーニング"):s.index("分割払いにも対応")]
        o["fee"] = {"text": "入会金 0円", "prices": [0]}
        o["trial"] = {"text": "初回体験トレーニング 無料", "prices": [0]}
        for c, pr in re.findall(r"月 \| (\d) \| 回 \| ([\d,]+) \| 円", t): PL.append({"label": f"定額プラン 月{c}回 {pr}円", "count": int(c), "price": num(pr)})
        a = t.index("回数券"); b = t.index("ダイエットプラン")
        for c, pr in re.findall(r"(\d+) \| 回 \| ([\d,]+) \| 円", t[a:b]): PL.append({"label": f"回数券 {c}回 {pr}円（有効期限なし）", "count": int(c), "price": num(pr)})
        for c, mo, pr in re.findall(r"(\d+) \| 回 \| (?:おすすめ \| )?食事サポート \| (\d) \| ヶ月間 \| ([\d,]+) \| 円", t[b:]): PL.append({"label": f"ダイエットプラン {c}回（食事サポート{mo}ヶ月間）{pr}円", "count": int(c), "price": num(pr)})
        o["payment"] = {"text": "現金・クレジットカード・PayPay・銀行口座振替。最大24回の分割払い可", "kinds": ["現金", "クレジットカード", "PayPay", "口座振替", "分割・ローン"]}
        o["rental"] = {"text": "ウェア無料レンタル（タオルは設備情報に記載・料金の記載なし）", "items": {"ウェア": "無料"}}
    o["plans"] = PL
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/exeed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", [(q["count"], q["price"]) for q in o["plans"]])
