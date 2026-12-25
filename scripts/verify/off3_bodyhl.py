#!/usr/bin/env python3
"""Body Hackers Lab（/gyms/bodyhl/*）の公式の値を書き写す（区分③やり直し）。
公式：bodyhackerslab.com/<店>/（店舗ページ冒頭の「アクセス：」と店舗一覧の【住所】【アクセス】）、トップ（料金）
・料金（全店共通・トップと各店舗ページ）：月2回・1回60分の月会費 最低7か月 21,890円／最低3か月 26,290円／継続条件なし 32,890円（税込）。入会金は別途（金額の記載なし）
  ※高宮店・博多駅南（美野島）店の店舗ページは料金表が画面に出ていないため、トップの料金を出典にする
・体験：レビューモニター体験3回無料（完全新規・各店舗月5名・面談審査あり）
・支払い：月会費は初月回数に応じて計算・翌月から自動引き落とし。店頭現金・銀行振込可。クレジットカード（Visa/Mastercard/JCB/Amex/Diners/Discover）・PayPay
・レンタル：室内シューズは有料レンタル（ウェア・タオルの記載なし）。営業時間の記載なし
使い方：python3 scripts/verify/off3_bodyhl.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; TOP = "https://bodyhackerslab.com/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bodyhl.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
NAME = {"chihaya": "千早・香椎店", "efukuoka": "箱崎店", "fujisaki": "藤崎・室見店", "kasugahara": "春日原・大野城店", "kurume": "久留米店", "meinohama": "姪浜店", "ohashi": "大橋店", "ohori": "赤坂・大濠公園店", "ropponmatsu": "六本松店", "sumiyoshi": "博多駅南・美野島店", "takamiya": "高宮店", "yakuin": "薬院大通店"}
top = " | ".join(text(open(os.path.join(SRC, "pages", "bodyhackerslab_com_.html"), encoding="utf-8").read()).split("\n"))
LIST = {re.sub(r"（.*?）", "", m.group(1)): (m.group(2), m.group(3)) for m in re.finditer(r"(\S+店(?:（[^）]*）)?) \| 【住所】 \| (.+?) \| 【アクセス】 \| (.+?) \| 【", top)}
PL = [{"label": "月2回・1回60分 最低7か月 月会費 21,890円（税込・税別19,900円）", "count": 2, "minutes": 60, "price": 21890},
      {"label": "月2回・1回60分 最低3か月 月会費 26,290円（税込・税別23,900円）", "count": 2, "minutes": 60, "price": 26290},
      {"label": "月2回・1回60分 継続条件なし 月会費 32,890円（税込・税別29,900円）", "count": 2, "minutes": 60, "price": 32890}]
out = {"brand": "bodyhl", "list_url": TOP, "common": {
    "price_src": TOP, "plans": PL,
    "fee": None,
    "trial": {"text": "レビューモニター体験 3回無料（完全新規・各店舗月5名限定・面談審査あり・1回60分）", "price": 0, "fix": "体験の補足に条件（完全新規のレビューモニター限定・月5名・審査あり）を明記"},
    "payment": {"text": "月会費は翌月から自動引き落とし。店頭現金・銀行振込可。クレジットカード（Visa・Mastercard・JCB・American Express・Diners Club・Discover）・PayPay", "kinds": ["口座振替", "現金", "銀行振込", "クレジットカード", "PayPay"]},
    "rental": {"text": "室内シューズは有料レンタル（事前にサイズ連絡）。ウェア・タオルの記載なし", "items": {"シューズ": "有料"}}},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    k = p.split("/")[-1]; f = os.path.join(SRC, "pages", fn(u) + ".html")
    s = " | ".join(text(open(f, encoding="utf-8", errors="ignore").read()).split("\n"))
    o = {"src": u, "name": NAME[k]}
    a, acc_list = LIST.get(NAME[k], ("", ""))
    o["address"] = a.replace("\u3000", " ")
    m = re.search(r"アクセス： \| (.+?) \| 指導", s); acc = m.group(1) if m else ""
    o["access"] = acc
    def pairs(x): return {st: int(mm) for st, mm in re.findall(r"([^\s「」、。／]+?)駅」?\s*(?:徒歩)?(\d+)分", x.replace("「", ""))}
    A, L2 = pairs(acc), pairs(acc_list)
    conf = [st for st in A for st2 in L2 if (st.endswith(st2) or st2.endswith(st)) and A[st] != L2[st2]]
    if conf: o["access_memo"] = f"公式の店舗一覧では「{acc_list.strip()}」とあり、店舗ページ冒頭と分数が違う（公式内の食い違い）"
    if acc_list: o["access"] = acc + "／（公式の店舗一覧）" + acc_list.strip().replace("、", "／")
    o["hours"] = ""
    if "21,890" not in s: o["price_src"] = TOP + "（店舗ページの料金表は画面に出ていない）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bodyhl.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o.get("access_memo", ""), o.get("price_src", ""))
