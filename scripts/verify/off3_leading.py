#!/usr/bin/env python3
"""LEADING リーディング（/gyms/leading/*）の公式の値を書き写す（区分③やり直し）。
公式：leading-tbc.com（Web検索で特定。大泉学園店・石神井公園店の住所が当サイトと一致）。/location/（店舗一覧）、/location/<店>/（住所・営業時間・定休日・アクセス・設備）、/menu/（料金・入会金）
・料金は月額プラン（月4回/8回×45分/60分）とペアプラン。税抜と（税込）の併記で、税込を採る
・入会金 11,000円（税込）。初回無料体験当日の入会で入会金・事務手数料が無料。体験は初回無料
・練馬店（練馬1-20-3 Nビル301）は公式の店舗一覧（大泉学園店・石神井公園店の2店）に無い
・支払い方法の記載なし。レンタルウェア・レンタルシューズは店舗ページの設備欄にあり（料金の記載なし）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://leading-tbc.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
lst = rd("leading-tbc_com_location_.html"); mn = rd("leading-tbc_com_menu_.html")
allp = " ".join(rd(f) for f in os.listdir(os.path.join(SRC, "pages")))
assert "練馬1-20" not in allp and "Nビル" not in allp and "練馬店" not in allp
def num(x): return int(x.replace(",", ""))
PL = []
nor = mn[mn.find("通常プラン料金 | ペアプラン料金"):]; pair_i = nor.find("表示していない回数もございます")
for seg, lab in ((nor[:pair_i], "通常"), (nor[pair_i:nor.find("表示していない回数もございます", pair_i + 10)], "ペア")):
    for name, c, mi, tot, inc in re.findall(r"(おすすめ|しっかり|お手軽|標準) \| プラン \| 月(\d+)回 \| 1回 \| (\d+)分 \| (?:1人)?あたり \| [\d,]+ \| 円 \| \(税込[\d,]+円\) \| 合計 \| ([\d,]+) \| 円 \| \(税込([\d,]+)円\)", seg):
        PL.append({"label": f"{lab}プラン {name}プラン 月{c}回（1回{mi}分）合計{tot}円（税込{inc}円）" + ("・2人分" if lab == "ペア" else ""),
                   "count": int(c), "minutes": int(mi), "price": num(inc)})
assert len(PL) == 8, PL
for q in PL:
    if q["label"].startswith("ペア") and "月8回（1回45分）" in q["label"]: q["memo"] = "公式の1人あたり表示は「4,200円(税込3,818円)」と税抜・税込が逆転して見える（合計は61,091円(税込67,200円)）"
fee = re.search(r"入会金 \| 10,000 \| 円 \| （税込11,000円）", mn); assert fee
assert "初回無料体験当日のご入会で、入会金・事務手数料が無料になります。" in mn
out = {"brand": "leading", "list_url": B + "location/", "common": {"price_src": B + "menu/", "plans": PL,
    "fee": {"text": "入会金 10,000円（税込11,000円）。初回無料体験当日のご入会で入会金・事務手数料が無料", "prices": [11000, 0]},
    "trial": {"text": "初回無料体験（カウンセリング・身体の検査・体験トレーニング約40分）", "prices": [0], "src": B + "location/oizumigakuen/"}, "trial_src": B + "location/oizumigakuen/",
    "payment": None, "payment_src": B + "menu/",
    "rental": {"text": "店舗ページの設備欄に「レンタルウェア」「レンタルシューズ」（料金の記載なし）", "items": {"ウェア": "あり", "シューズ": "あり"}}},
    "stores": {}}
MAP = {"/gyms/leading/oizumigakuen": "oizumigakuen", "/gyms/leading/shakuzii": "shakujiikouen"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/leading.json"), encoding="utf-8"))["stores"]):
    if p not in MAP:
        out["stores"][p] = {"status": "closed", "src": B + "location/", "evidence": "公式の店舗一覧：" + "・".join(re.findall(r"リーディング (\S+店) \| 〒", lst)),
                            "memo": "公式の店舗一覧（/location/・全ページ共通のメニュー・フッター）は大泉学園店・石神井公園店の2店のみ。当サイトの練馬店（練馬1-20-3 Nビル301）は公式の保存ページのどこにも無い（閉店の告知も見当たらない。2026-12-25確認）"}
        continue
    k = MAP[p]; s = rd(f"leading-tbc_com_location_{k}_.html")
    m = re.search(r"店舗詳細 \| 所在地 \| 〒[\d\-]+ \| (.+?) \| MAP \| TEL \| [\d\-]+ \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| アクセス \| (.+?) \| SNS", s)
    addr, hrs, cl, acc = m.groups()
    nm = re.search(r"パーソナルトレーニングジム リーディング ?(\S+店) \|", s).group(1)
    o = {"src": B + f"location/{k}/", "name": nm, "address": addr, "hours": hrs.replace(" | ", "／"), "closed": cl, "access": acc.replace(" | ", "／")}
    assert "レンタルウェア | レンタルシューズ" in s
    o["rental"] = dict(out["common"]["rental"], src=o["src"])
    if k == "oizumigakuen": o["name_memo"] = "公式の店名は「大泉学園店」（「本店」の表記なし）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/leading.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), o.get("evidence", ""))
