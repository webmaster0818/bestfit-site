#!/usr/bin/env python3
"""ALESCO（/gyms/alesco/*）の公式の値を書き写す（区分③やり直し）。
公式：alesco.fit。各店ページの「店舗情報」（所在地・営業時間・定休日・電車でのアクセス）と「コース料金」（全店共通）。
・コース：ボディメイク2ヶ月 176,000円（全16回）／3ヶ月 237,600円（24回）／4ヶ月 281,600円（32回）／6ヶ月 396,000円（48回）、各回50分・税込
・入会金 50,000円 → 1月10日まで無料（キャンペーン）。体験トレーニングは「希望者のみ」で料金の記載なし。支払いは「一括払い・分割払い」とだけあり手段（カード等）の記載なし → 空欄扱い
・レンタルウェア類はコース料金に含む
・住所の食い違い（2026-12-25確認）：
  名古屋駅前店：店舗ページ・トップの店舗一覧とも 名駅南1-20-16（2つの根拠が一致）。会社概要だけ旧住所 名駅3-4-18（当サイトと同じ）→ 店舗ページの住所を採用
  緑区店：店舗ページは 西神の倉2丁目213、トップ一覧・会社概要は 2丁目217（当サイトと同じ）→ 要確認
  四日市店：店舗ページは「西新地西13-13」、トップ一覧・会社概要は「西新地13-13」（当サイトと同じ）→ 要確認
・久屋大通店：会社概要にだけ載り、トップの店舗一覧（名古屋駅前・金山・緑区徳重・一宮・四日市・蒲田）と申込フォームの店舗選択肢に無い → 閉店の疑い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://alesco.fit/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("alesco_fit_.html"); pl = rd("alesco_fit_plice_.html")
LIST = re.findall(r"\| (\S+店)\((?:愛知|三重|東京)[都県]\)", top)
FORM = re.search(r"カウンセリング希望店 \| 【必須】 \| 選択してください \| (.+?) \| カウンセリング希望日時", pl).group(1).replace(" | ", "・")
PL = [{"label": f"ボディメイク{m}（全{c}回・1回50分）税込{t}円", "count": int(c), "minutes": 50, "price": int(t.replace(",", ""))}
      for m, t, c in re.findall(r"【 ボディメイク(\d+ヶ月) 】 \| [\d,]+ \| 円 \| \(税込([\d,]+)円\) \| 全(\d+)回", pl)]
PL = list({q["price"]: q for q in PL}.values())
out = {"brand": "alesco", "list_url": B, "common": {"price_src": B + "plice/", "plans": PL,
    "fee": {"text": "入会金50,000円 → 1月10日まで無料（キャンペーン）", "prices": [50000, 0], "fix": "通常50,000円を主にし、「キャンペーン中：1月10日まで無料（2026-12-25確認）」を添える"},
    "trial": None, "trial_src": B + "plice/",
    "payment": None, "payment_src": B + "plice/",
    "campaign": {"text": "【8周年記念】入会金0円キャンペーン（2026.11.17 お知らせ）。料金ページは「1月10日まで無料」", "src": B}},
    "stores": {}}
MAP = {"ichinomiya": "ichinomiya", "yokkaichi": "yokkaichi", "midoriku": "midori-ku", "kanayama": "kanayama", "nagoya": "nagoya"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/alesco.json"), encoding="utf-8"))["stores"]):
    k = p.split("/")[-1]
    if k not in MAP:
        out["stores"][p] = {"status": "closed", "src": B, "evidence": "公式トップの店舗一覧：" + "・".join(LIST) + "／申込フォームの店舗選択肢：" + FORM,
                            "memo": "久屋大通店は会社概要（/outline/）の店舗欄にだけ載り、トップの店舗一覧・申込フォームの選択肢に無い（2026-12-25確認）"}; continue
    s = rd(f"alesco_fit_{MAP[k]}_.html"); u = B + MAP[k] + "/"
    m = re.search(r"\| (\S+店) \| 所在地 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \|( 定休日 \| (.+?) \|)?", s)
    acc = re.search(r"電車での(?: \|)? ?アクセス \| (.+?) \| 近隣の駐車場", s)
    o = {"src": u, "name": m.group(1), "address": m.group(2) + " " + m.group(3), "hours": m.group(4), "closed": m.group(6) if m.group(6) not in (None, "なし") else None,
         "access": acc.group(1).replace(" | ", "／") if acc else None}
    seg = s[s.find("料金に含まれるサービス"):][:300]
    o["rental"] = {"text": "コース料金に「レンタルウェア類」を含む" + ("（店舗紹介に「トレーニングウェア・タオル・ドリンクなど、すべてコース料金に含まれ」）" if "タオル・ドリンクなど、すべてコース料金に含まれ" in s else ""),
                   "items": {"ウェア": "無料", **({"タオル": "無料"} if "タオル・ドリンクなど、すべてコース料金に含まれ" in s else {})}} if "レンタルウェア類" in seg else None
    if k == "nagoya":
        o["address_resolved"] = True
        o["address_memo"] = "店舗ページとトップの店舗一覧がともに名駅南1-20-16（根拠2つが一致）。当サイトの名駅3-4-18 は会社概要（/outline/）の店舗欄だけに残る旧住所"
    if k == "midoriku":
        o["address_fix"] = "要確認（公開しない）：公式の中で住所が食い違う。地図・道順・予約ページ・お知らせで2つ以上の根拠がそろった住所を採用する"
        o["address_memo"] = "店舗ページは2丁目213、トップの店舗一覧・会社概要は2丁目217（当サイトと同じ）"
        o["hold"] = "公式の中で住所が食い違う：店舗ページは西神の倉2丁目213、トップの店舗一覧・会社概要は2丁目217（当サイトと同じ）"
    if k == "yokkaichi":
        o["hold"] = "公式の中で住所が食い違う：店舗ページは「西新地西13-13」、トップの店舗一覧・会社概要は「西新地13-13」（当サイトと同じ）"
        o["address"] = "三重県四日市市西新地13-13 伊達ビル3階南号"; o["address_memo"] = "店舗ページは「西新地西13-13」と表記。トップの店舗一覧・会社概要は「西新地13-13」"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/alesco.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(LIST, FORM, [(q["count"], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), o.get("closed"), (o.get("rental") or {}).get("items"))
