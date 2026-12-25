#!/usr/bin/env python3
"""Body Hackers Lab 区分②（福津・福間店／大江・水前寺店）の公式の値を書き写す（区分②やり直し・2026-12-25）。
書き方は off3_bodyhl.py（③）に合わせる。店ごとの値は各店舗ページから書き写す。
・店名：店舗ページ冒頭「<店名> のご案内」／住所：店舗ページ下部の店舗一覧【住所】／アクセス：冒頭「アクセス：」＋店舗一覧【アクセス】
・営業時間・定休日：記載なし
・料金：福津・福間店の店舗ページに月2回・1回60分の月会費（最低7か月 21,890円／最低3か月 26,290円／継続条件なし 32,890円・税込）と「入会金は別途」。
  大江・水前寺店の店舗ページは「パーソナルトレーニング料金（60分マンツーマン）」の見出しだけで料金表が無い（HTMLにも無い）。
  返金保証も「ご希望の店舗の契約書面でご確認ください」と福岡の店と書き方が違うため、トップの料金を当てはめない
・体験：通常体験 60分×1回無料＋レビューモニター体験 3回無料（条件つき）
・支払い・レンタル：福津・福間店の店舗ページ「入会前に確認したいこと」「体験当日の服装・持ち物」。大江・水前寺店の店舗ページには無い
・「12/31申し込みまで！限定キャンペーン」は見出しだけで中身（割引額など）が無く、下の表は「2026年12月の通常月会費」なので campaign に入れない
使い方：python3 scripts/verify/off2_bodyhl.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; TOP = "https://bodyhackerslab.com/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bodyhl_g2.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u): return " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
PL = [{"label": "月2回・1回60分 最低7か月 月会費 21,890円（税込・税別19,900円）", "count": 2, "minutes": 60, "price": 21890},
      {"label": "月2回・1回60分 最低3か月 月会費 26,290円（税込・税別23,900円）", "count": 2, "minutes": 60, "price": 26290},
      {"label": "月2回・1回60分 継続条件なし 月会費 32,890円（税込・税別29,900円）", "count": 2, "minutes": 60, "price": 32890}]
TRIAL = "通常体験 60分×1回無料（初回は相談と体験で90〜120分が目安）。ほかにレビューモニター体験 3回無料（完全新規・各店舗月5名限定・面談審査あり・1回60分）"
PAY = {"text": "月会費は初月は回数に応じて計算し、翌月から自動引き落とし。店頭での現金払い・銀行振込にも対応。各種クレジットカード（Visa・Mastercard・JCB・American Express・Diners Club・Discover）とPayPay",
       "kinds": ["口座振替", "現金", "銀行振込", "クレジットカード", "PayPay"]}
RENT = {"text": "持ち物：室内シューズ（有料レンタルは事前にサイズを連絡）。ウェア・タオルのレンタルの記載なし（店内の更衣室で着替え可・シャワー室なし）", "items": {"シューズ": "有料"}}
out = {"brand": "bodyhl", "checked": "2026-12-25", "list_url": TOP, "common": {}, "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    s = page(u)
    nm = re.search(r"\| (\S+?店) \| のご案内 \|", s).group(1)
    LIST = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r"(\S+店(?:（[^）]*）)?) \| 【住所】 \| (.+?) \| 【アクセス】 \| (.+?) \| 【", s)}
    key = [k for k in LIST if re.sub(r"（.*?）", "", k) in nm or nm.endswith(re.sub(r"（.*?）", "", k))]
    assert len(key) == 1, (nm, list(LIST))
    a, acc_list = LIST[key[0]]
    acc = re.search(r"アクセス： \| (.+?) \| 指導", s).group(1)
    o = {"src": u, "name": nm, "address": a.replace("\u3000", " "), "access": acc + "／（公式の店舗一覧）" + acc_list.strip().replace("、", "／"),
         "hours": "", "closed": None, "trial": {"text": TRIAL, "prices": [0], "src": u}, "trial_src": u}
    if key[0] != nm: o["name_memo"] = f"公式の店舗一覧の表記は「{key[0]}」"
    assert "通常体験は60分×1回無料" in s and "レビューモニター" in s
    if "税込21,890円" in s:
        assert "税込26,290円" in s and "税込32,890円" in s and "入会金は別途です" in s and "2026年12月の通常月会費" in s
        o.update({"price_src": u, "plans": PL, "fee": None, "fee_memo": "「入会金は別途です」（金額の記載なし）"})
    else:
        assert "パーソナルトレーニング料金（60分マンツーマン）" in s and "21,890" not in s
        o.update({"price_src": u, "plans": [], "fee": None,
                  "plans_unlisted": "大江・水前寺店の店舗ページは「パーソナルトレーニング料金（60分マンツーマン）」の見出しだけで料金表が無い。トップの料金表（月2回コース）が熊本の店に当てはまるかの記載が無く、返金保証も「店舗の契約書面でご確認ください」と福岡の店と書き方が違うため当てはめない"})
    if "対応カードはVisa、Mastercard、JCB、American Express、Diners Club、Discoverです。" in s and "翌月から自動引き落としです。店頭での現金払い・銀行振込にも対応しています。" in s:
        o["payment"] = dict(PAY, src=u)
    else: o["payment"] = None; o["payment_memo"] = "この店の店舗ページに支払い方法の記載なし（トップの記載は福岡の店舗ページと同じ文。熊本の店に当てはまるかの記載なし）"
    if "有料レンタルは事前にサイズをお知らせください" in s: o["rental"] = dict(RENT, src=u)
    else: o["rental"] = None
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/bodyhl.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p, o["name"], "|", o["address"], "|", o["access"], "|", len(o["plans"]), o["payment"] is not None, o["rental"] is not None)
