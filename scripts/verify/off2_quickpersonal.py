#!/usr/bin/env python3
"""QUICK PERSONAL 千葉駅前店（区分②）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：quick-personal.jp（1店舗のみ。トップ／料金 /price/／店舗情報 /gym/／FAQ /faq/）
・店名・住所・アクセス・営業時間：/gym/ の店舗情報表（トップの店舗情報も同じ）。定休日の記載なし（「GW・年末年始・施設休館日等は別途案内」）
・料金：/price/ の通常コース（都度利用・回数券は別途月会費550円／サブスク・通い放題は月会費込み／コース型）と Englishコース限定の月3回
  （Englishコースのほかの料金は「通常60分プランと同料金」）
・入会金：トップ「お得なキャンペーン」の画像（12月入会キャンペーン 入会金 通常33,000円→11,000円）を目で読んで書き写し
・通い放題：同じ画像に「満員御礼・現在、新規受付を停止しています」→ notice
・体験：トップ「体験料金0円」「12月の初回体験は0円／通常の単発利用料金（30分）4,400円」「トレーニング体験30分・総所要時間約50分」
・レンタル：トップ「トレーニングウェア、シューズ、フェイスタオル、バスタオルを無料でご用意」
・支払い方法：記載なし
使い方：python3 scripts/verify/off2_quickpersonal.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://quick-personal.jp"; TOP = f"{B}/"; PR = f"{B}/price/"; GYM = f"{B}/gym/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u): return " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def yen(x): return int(x.replace(",", ""))
top, pr, gym = page(TOP), page(PR), page(GYM)
m = re.search(r"店舗名 \| (.+?) \| 住所 \| 〒[\d-]+ \| (.+?) \| アクセス \| (.+?) \| 電話番号 \| .+? \| 営業時間 \| (.+?) \| (※GW.+?ご了承くださいませ。)", gym)
nm, addr, acc, hrs, hnote = m.groups()
assert addr in top and "平日 10:00〜22:00 / 土日祝 10:00〜20:00" in top
std = pr.split("ENGLISH COURSE")[0]; eng = pr.split("ENGLISH COURSE")[1]
PL = []
for mi, blk in re.findall(r"(30|60) MINUTE \| \1分プラン \| .+? \| 月会費 \| 550円 \| (.+?)(?= \| (?:60 MINUTE|月会費込み))", std):
    for lab, p_ in re.findall(r"(単発利用|4回券|8回券) \| ([\d,]+)円", blk):
        n = 1 if lab == "単発利用" else int(lab[0])
        PL.append({"label": f"{mi}分プラン {lab} {p_}円（税込・別途月会費550円）", "count": n, "minutes": int(mi), "price": yen(p_), "name_re": "^(?!.*(サブスク|月\\d回))"})
for mi, c, p_ in re.findall(r"\| (30|60) MIN \| \1分 月(\d)回 \| ([\d,]+)円", std):
    PL.append({"label": f"サブスク {mi}分 月{c}回 {p_}円（税込・月会費込み）", "count": int(c), "minutes": int(mi), "price": yen(p_), "name_re": "サブスク|月\\d回"})
for kind, mi, p_, cond in re.findall(r"\| (平日昼割|UNLIMITED) \| (?:平日昼割 )?(?:\1 )?(30|60)分(?: 通い放題)? \| ([\d,]+)円 \| 月16回利用時 \| [^|]+ \| (平日10:00〜16:00限定|1日1回まで利用OK)", std.replace("WEEKDAY | 平日昼割", "| 平日昼割 | 平日昼割")):
    nm2 = f"平日昼割 {mi}分" if kind == "平日昼割" else f"{mi}分 通い放題"
    PL.append({"label": f"通い放題 {nm2} {p_}円（税込・月会費込み・{cond}）※現在、新規受付を停止", "count": None, "minutes": int(mi), "price": yen(p_), "name_re": "通い放題|平日昼割"})
for mo, p_, mi, c in re.findall(r"\| (\d) MONTH \| \1ヶ月コース \| ([\d,]+)円 \| (60)分 × (\d+)回", std):
    PL.append({"label": f"{mo}ヶ月コース {p_}円（税込・60分×{c}回・食事指導付き）", "count": int(c), "minutes": 60, "price": yen(p_)})
e3 = re.search(r"\| 60 MIN \| 60分 月3回 \| ([\d,]+)円", eng).group(1)
PL.append({"label": f"Englishコース 60分 月3回 {e3}円（税込・月会費込み・Englishコース限定追加プラン）", "count": 3, "minutes": 60, "price": yen(e3)})
assert len(PL) == 6 + 4 + 4 + 3 + 1, [q["label"] for q in PL]
assert "※表示価格は税込です。" in pr and "料金は通常の60分プランと同じ。" in pr
for w in ("体験料金0円", "12月の初回体験は0円 | 通常の単発利用料金（30分） 4,400円 | トレーニング体験 | 30分 | ／ | カウンセリング等を含む総所要時間は | 約50分",
          "トレーニングウェア、シューズ、フェイスタオル、バスタオルを無料でご用意。", "※キャンペーンは定員に達し次第終了となります。"):
    assert w in top, w
IMG = "https://quick-personal.jp/wp-content/uploads/2026/12/F98D07C7-90CF-48D3-A806-1C4134E3CA74.webp"
assert IMG in open(os.path.join(SRC, "pages", fn(TOP) + ".html"), encoding="utf-8").read()
o = {"src": GYM, "price_src": PR, "trial_src": TOP, "name": nm, "address": addr, "access": acc, "hours": hrs.replace(" | ", "／"), "closed": None,
     "hours_memo": hnote + "（お知らせ：2026年12月30日は13:00〜22:00の短縮営業、12月31日〜1月3日は休館日、1月4日10:00から通常営業）",
     "plans": PL,
     "plans_note": "都度利用・回数券は別途月会費550円（毎月1回以上の利用が必須。入会月の月会費は日割り）。Englishコース（60分）の単発・回数券・サブスク月4回/月8回・通い放題は通常の60分プランと同じ料金",
     "fee": {"text": "入会金 通常33,000円（12月入会キャンペーン：11,000円・22,000円OFF・12月入会枠 残り合計10名様）", "prices": [33000, 11000], "memo": f"画像から書き写し：{IMG}"},
     "trial": {"text": "トレーニング体験30分（カウンセリング等を含む総所要時間 約50分）。体験料金0円（12月の初回体験は0円。通常の単発利用料金（30分）4,400円）。キャンペーンは定員に達し次第終了", "prices": [0], "src": TOP},
     "payment": None,
     "rental": {"text": "トレーニングウェア、シューズ、フェイスタオル、バスタオルを無料で用意（体験当日も無料）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": TOP},
     "campaign": {"text": "12月入会キャンペーン：入会金 通常33,000円→11,000円（12月入会枠 残り合計10名様）。12月の初回体験は0円（定員に達し次第終了）", "src": TOP, "until": None, "memo": f"「12月入会キャンペーン」（終了日の記載なし）。入会金は画像から書き写し：{IMG}"},
     "notice": {"text": "通い放題（30分・60分・平日昼割）は満員御礼のため、現在、新規受付を停止しています", "src": TOP}}
out = {"brand": "quickpersonal", "checked": "2026-12-25", "list_url": TOP, "common": {}, "stores": {"/gyms/quickpersonal/chiba": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/quickpersonal.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(nm, addr, acc, hrs); [print(q["label"]) for q in PL]
