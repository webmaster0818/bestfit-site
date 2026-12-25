#!/usr/bin/env python3
"""REP UP GYM 区分②（10店）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：www.repgym.jp（店舗ページ /<店>/ に 住所・アクセス・営業時間。料金・入会金・体験・特典はトップの「コースについて」）
・店舗ページの住所が <span> の途中で切れている店（両国「東京都墨｜田区…」）があるので、span を外してから text() に通す
・アクセス欄が「※詳細はお問い合わせください」の店は access を空（公式に記載なし）にして access_memo に原文。目黒店はアクセス欄そのものが無い
・料金：コミットプラスコース(16回/2ヶ月) 281,600円・フルコミットプラスコース(24回/3ヶ月) 345,600円（税込）
  1回の時間が公式の中で食い違う（表「16回 / 2ヶ月（1回50分）」／その下「※時間は1回60分(トレーニング等)」）→ minutes は書かず memo に両方、hold（g2 の決まり）
・サブスク4・6・8コース（画像 special_price.png）とモニタープラン（画像 monitor_plan.jpg）は画像を目で読んだが金額の記載なし（「詳しくはお問い合わせください」）
・入会金 39,800円（税込）／体験 初回無料／支払い：「分割払い可能」だけ（手段の記載なし）／特典：レンタルウェア・レンタルタオル・シャワー（シューズの記載なし）
・利用規約（クリックで開く）の「新規体験の当日キャンセル費用 1万1000円」は使わない
使い方：python3 scripts/verify/off2_repupgym.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; TOP = "https://www.repgym.jp/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/repupgym_g2.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u, nospan=False):
    h = open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()
    if nospan: h = re.sub(r"</?span[^>]*>", "", h)  # 店舗ページの住所が span の途中で切れているため（両国）
    return " | ".join(text(h).split("\n"))
top = page(TOP)
blk = re.search(r"COURSE \| コースについて \|(.+?)無料体験予約", top).group(1)
PL = []
for nm, c, mo, price, c2, mo2, mi in re.findall(r"\| ((?:フル)?コミットプラスコース)\((\d+)回/(\d)ヶ月\) \| ([\d,]+) \| \(税込\) \| 分割払い可能 \| 体験 \| 初回無料 \| 回数 \| (\d+)回 / (\d)ヶ月（1回(\d+)分）", blk):
    PL.append({"label": f"{nm}（{c}回/{mo}ヶ月）{price}円（税込）", "count": int(c), "minutes": None, "price": int(price.replace(",", "")),
               "memo": f"1回の時間が公式の中で食い違う：コース表は「{c2}回 / {mo2}ヶ月（1回{mi}分）」、その下に「※時間は1回60分(トレーニング等)」"})
assert len(PL) == 2, blk[:500]
for w in ("入会金　39,800円 | (税込) | ※時間は1回60分(トレーニング等)", "特典 | LINE食事管理 / 体重・体型測定 / 体型撮影 / ミネラルウォーター / レンタルウェア / レンタルタオル / シャワー"):
    assert w in blk, w
HOLD = "公式の中で1回の時間が食い違う（コース表「1回50分」／注記「※時間は1回60分(トレーニング等)」）"
out = {"brand": "repupgym", "checked": "2026-12-25", "list_url": TOP, "common": {
    "price_src": TOP, "trial_src": TOP, "plans": PL,
    "plans_note": "3ヶ月目以降はコース加入者限定のサブスク4・6・8コースあり（金額は公式に記載なし・「詳しくはお問い合わせください」）",
    "fee": {"text": "入会金 39,800円（税込）", "prices": [39800]},
    "trial": {"text": "体験 初回無料", "prices": [0], "src": TOP},
    "payment": {"text": "分割払い可能（支払い手段の記載なし）", "kinds": ["分割・ローン"], "src": TOP},
    "rental": {"text": "コースの特典にレンタルウェア・レンタルタオル・シャワー（シューズの記載なし）", "items": {"ウェア": "あり", "タオル": "あり"}, "src": TOP}}, "stores": {}}
listed = re.search(r"Access \| 店舗案内 \| (.+?) \| プライバシーポリシー", top).group(1).split(" | ")
for p, u in sorted(cfg["stores"].items()):
    s = page(u, nospan=True)
    m = re.match(r".+? \| (\S+?店) \| \1の住所 \| (.+?) \| (?:アクセス \| (.+?) \| )?営業時間 \| (.+?) \| (?:マップ|\S*周辺のマップ)", s)
    nm, addr, acc, hrs = m.groups()
    assert nm in listed, (nm, listed)
    addr = re.sub(r"^〒[\d-]+ \| ", "", addr).replace(" | ", " ")
    hm = re.match(r"(.+?)（(年中無休)）$", hrs)
    o = {"src": u, "name": nm, "address": addr, "hours": hm.group(1), "closed": hm.group(2), "hold": HOLD}
    if acc is None:
        o["access"] = ""; o["access_memo"] = "店舗ページに「アクセス」欄が無い（HTMLコメント内の駅・徒歩分数は画面に出ないため採らない）"
    elif "お問い合わせ" in acc and "駅" not in acc:
        o["access"] = ""; o["access_memo"] = f"店舗ページのアクセス欄は「{acc}」（駅・徒歩分数の記載なし）"
    else: o["access"] = acc.replace(" | ", "／")
    if p.split("/")[-1] in ("gotanda", "meguro", "nakameguro", "shinjuku", "shinsaibashi"): o["address_memo"] = "公式は番地以下を記載していない（丁目・町名まで）"
    out["stores"][p] = o
# 1回の時間だけの食い違い → アスピと同じく分数は書かずに公開候補（tomomi-2 1585972849712046132 のアスピの決め方と同じ形）
for _o in out["stores"].values():
    if (_o.get("hold") or "").startswith("公式の中で1回の時間が食い違う"):
        _o["minutes_omit_memo"] = _o.pop("hold"); _o["minutes_omit_re"] = "."
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/repupgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], o["closed"], "|", o.get("access_memo", ""), o.get("address_memo", ""))
