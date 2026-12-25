#!/usr/bin/env python3
"""パーソナルトレーニングジム ARCS（/gyms/arcs/*）の公式の値を書き写す（区分③やり直し）。
公式：arcs-trainingstudio.jp/studios/<店>/。店舗ページ自身には住所・営業時間の欄が無く、
他店ページ下部の「店舗一覧」に各店の住所・アクセス・営業時間・休館日がある（自店は一覧から外れる）ため、そこから写す。
・料金は店舗ページの料金表（店ごとに内容が違う：学園の森店は加圧・ピラティスなし、牛久店は加圧の金額が違う）
・料金表に税込・税別の表記なし（法人向けページのみ税込表記）。入会金・支払い方法・レンタルは個人向けの記載なし
・/studios/tsukuba/ は公式の店名「つくば学園の森店」（学園の森3-21-7）。公式には別に「つくば店」（梅園2-26-13）がある
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://arcs-trainingstudio.jp/"
def rd(k): return " | ".join(text(open(os.path.join(SRC, "pages", f"arcs-trainingstudio_jp_studios_{k}_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
T = {k: rd(k) for k in ("miraidaira", "tsukuba", "ushiku")}
num = lambda x: int(re.sub(r"[^\d]", "", x))
# 店舗一覧（各ページ下部）から各店の欄を集める
INFO = {}
for k, s in T.items():
    tail = s[s.rfind("BLOG | 店舗一覧"):]
    for m in re.finditer(r"\| (\S+店) \| (?:無料駐車場 \| )?(?:キッズスペース \| )?\S+ \| 住所 \| 〒([\d\-]+) \| (.+?) \| (?:アクセス|最寄り駅) \| (.+?) \| (?:TEL|電話番号) \| [\d\-]+ \| 営業時間 \| (.+?) \| (定休日|休館日) \| (.+?) \| \1の詳細へ", tail):
        nm, zp, ad, ac, hr, lab, cl = m.groups()
        INFO.setdefault(nm, []).append((k, re.sub(r"\s+", " ", ad), ac.replace(" | ", " "), hr.replace(" | ", " / "), cl))
for nm, v in INFO.items(): assert len({x[1:] for x in v}) == 1, (nm, v)
def plans(s):
    sg = s[s.find("| CAMPAIGN |"):s.find("| PRICE |")]
    sg = sg.replace("\xa0", " ")
    sg = re.sub(r"\| 1回あたり[ \d,|]*?円 (?=\|)", "", sg)  # 1回あたりの金額（「1回あたり 4,95 | 0 円」のように改行で分断されたものも）は除く
    sg = re.sub(r"\| [\d,]+円 / 回 (?=\|)", "", sg)
    out = []
    def monthly(title, mins, body, note=""):
        for m in re.finditer(r"(月(\d+)回(?:コース)?|都度払い) \| ([\d,]+) ?円 \| ([\d,]+) ?円", body):
            lab, c, full, day = m.groups(); c = int(c) if c else 1
            for kind, pr in (("フルタイム（全営業時間利用可）", full), ("デイタイム（平日12時～18時）", day)):
                out.append({"label": f"{title} {kind} {lab} {pr}円{note}", "count": c, "minutes": mins, "price": num(pr)})
    NOTE = "（公式に税込・税別の表記なし）"
    def blk(a, b):
        i = sg.find(a); j = sg.find(b, i + len(a)) if b else len(sg)
        return sg[i:j] if i >= 0 else None
    for title, mins, a, b in (("パーソナルトレーニング 50分コース", 50, "| パーソナルトレーニング 50分コース |", "| パーソナルトレーニング 25分コース |"),
                              ("パーソナルトレーニング 25分コース", 25, "| パーソナルトレーニング 25分コース |", "| ペアトレーニング 50分コース |"),
                              ("ペアトレーニング 50分コース", 50, "| ペアトレーニング 50分コース |", "| 加圧トレーニング" if "| 加圧トレーニング" in sg else "| 短期集中コース |"),
                              ("加圧トレーニング 25分コース", 25, "| 加圧トレーニング", "| 短期集中コース |"),
                              ("ピラティス50分 トレーニングコース", 50, "【ピラティス50分｜トレーニングコース】", None)):
        x = blk(a, b)
        if x: monthly(title, mins, x, NOTE)
    m = re.search(r"短期集中コース \| フルタイム .*?全16回&食事サポート\(3ヶ月\)付 \| 有効期間：4ヶ月 \| ([\d,]+)円 \| ([\d,]+)円", sg)
    out.append({"label": f"短期集中コース フルタイム パーソナルトレーニング全16回&食事サポート(3ヶ月)付 有効期間4ヶ月 {m.group(1)}円{NOTE}", "count": 16, "minutes": None, "price": num(m.group(1))})
    out.append({"label": f"短期集中コース デイタイム（平日12時～18時限定）全16回&食事サポート(3ヶ月)付 有効期間4ヶ月 {m.group(2)}円{NOTE}", "count": 16, "minutes": None, "price": num(m.group(2))})
    for pr, per, c in re.findall(r"([\d,]+)円【有効期間：(\dヶ月)】 \| ・ペアトレーニング全(\d+)回", sg):
        out.append({"label": f"ブライダルトレーニング【{per}コース】ペアトレーニング全{c}回・食事サポート付 {pr}円{NOTE}", "count": int(c), "minutes": None, "price": num(pr)})
    m = re.search(r"女性専用パーソナルトレーニング .*?☆2ヶ月で全8回のトレーニングを実施します \| ([\d,]+)円", sg)
    out.append({"label": f"女性専用パーソナルトレーニング 2ヶ月全8回・食事サポート付 {m.group(1)}円{NOTE}", "count": 8, "minutes": None, "price": num(m.group(1))})
    for nm, c, per, full, day in re.findall(r"(スタンダード|アドバンス|エリート)｜(\d+)回 \| (【[^】]+】) \| ([\d,]+) ?円 \| ([\d,]+) ?円", sg):
        out.append({"label": f"ピラティス50分 食事管理付コース {nm}｜{c}回{per} フルタイム {full}円{NOTE}", "count": int(c), "minutes": 50, "price": num(full)})
        out.append({"label": f"ピラティス50分 食事管理付コース {nm}｜{c}回{per} デイタイム（平日12時～18時） {day}円{NOTE}", "count": int(c), "minutes": 50, "price": num(day)})
    return out
out = {"brand": "arcs", "list_url": B, "common": {
    "fee": None, "payment": None, "payment_src": B + "course/kaatsu-training/",
    "payment_memo": "加圧トレーニングのFAQに「各種お支払い方法に対応しています。詳細はカウンセリング時にご案内します。」とあるのみで手段の記載なし（法人向けプランの振込・口座振替は個人向けではないため採らない）",
    "rental": None, "rental_memo": "FAQは「体験レッスンでは、動きやすい服装・タオル・お飲み物・室内シューズを持ってお越し下さい」。レンタルの記載なし",
    "fee_memo": "個人向けの入会金の記載なし（法人向けプランの入会金220,000円は対象外）"},
    "stores": {}}
MAP = {"/gyms/arcs/miraidaira": ("miraidaira", "みらい平店"), "/gyms/arcs/tsukuba": ("tsukuba", "つくば学園の森店"), "/gyms/arcs/ushiku": ("ushiku", "牛久店")}
for p, (k, nm) in MAP.items():
    s = T[k]; v = INFO[nm][0]
    assert "無料のカウンセリングや体験トレーニングをご用意しています" in s
    o = {"src": B + f"studios/{k}/", "price_src": B + f"studios/{k}/", "name": nm, "address": v[1], "access": v[2],
         "hours": v[3], "closed": v[4], "plans": plans(s),
         "trial": {"text": "無料のカウンセリングや体験トレーニングをご用意しています（店舗ページの「簡単予約」欄）", "prices": [0], "src": B + f"studios/{k}/",
                   "memo": "体験トレーニングの金額欄は無く、「無料のカウンセリングや体験トレーニング」の文言のみ"}, "trial_src": B + f"studios/{k}/",
         "hours_memo": f"他店ページ下部の店舗一覧（{'・'.join(x[0] for x in INFO[nm])}のページ）の{nm}の欄。各ページ上部にも「平日 10:00～22:00 土日・祝 9:00～21:00」",
         "address_memo": "店舗ページ自身に住所欄なし。他店ページ下部の店舗一覧とフッターの住所"}
    if k == "tsukuba":
        o["name_mismatch"] = True
        o["name_memo"] = "/studios/tsukuba/ の公式の店名は「つくば学園の森店」（学園の森3丁目21-7）。公式には別に「つくば店」（つくば市梅園2-26-13 AJテナント103・荒川沖駅より車で約10分）がある。当サイトの住所は学園の森店のもの"
        o["access_memo"] = "店舗一覧は「つくば駅より車で5分、研究学園駅より車で8分」、同じ店舗ページの本文は「研究学園駅・つくば駅より車で約6分」と書いており、公式の中で分数が食い違う"
    if k == "miraidaira":
        o["access_memo"] = "店舗一覧は「みらい平駅徒歩7分」。店舗ページ本文も「みらい平駅徒歩7分」"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/arcs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "| plans", len(o["plans"]))
    for q in o["plans"]: print("   ", q["label"], q["count"], q["minutes"], q["price"])
