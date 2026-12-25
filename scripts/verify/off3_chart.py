#!/usr/bin/env python3
"""パーソナルジムCHART（/gyms/chart/*）の公式の値を書き写す（区分③やり直し）。
公式：chart-happiness.com/<店>/（アクセス欄の住所・営業時間・定休日・最寄り駅、料金表、FAQ）
・料金は店舗ページの「整体✕トレーニングプラン」から店ごとに書き写す（「※月額費は店舗により異なります」）。通常の月4・月8プランと、2人で入会した場合のペア割り（永年10%OFF）
・入会金：通常 40,000円（税込44,000円）。体験の料金は記載なし
・支払い：FAQ「現金払い、クレジットカード決済」。レンタル：「ウェア・シューズ・タオルは全てレンタル可能」「全て無料で貸出」
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/chart.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def num(x): return int(x.replace(",", ""))
out = {"brand": "chart", "list_url": cfg.get("list_url", ""), "common": {
    "trial": None,
    "payment": {"text": "現金払い・クレジットカード決済（Visa/Mastercard/Amex/JCB/Diners Club/Discover）", "kinds": ["現金", "クレジットカード"]},
    "rental": {"text": "ウェア・シューズ・タオルは全て無料でレンタル可能", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}}},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    s = " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
    o = {"src": u, "price_src": u, "trial_src": u}
    m = re.search(r"アクセス \| パーソナルジムCHART \| (\S+店) \| 〒 \| [\d\-]+ \| (.+?) \| (.+?) \| (?:※.+? \| )?(?:定休日： \| (.+?) \| )?[\d\-]+(?:（全店舗共通）)? \| (.+?) \| (?:\S+駅? \| からパーソナルジムCHART|\S+の補足情報)", s)
    if not m: o["status"] = "nostore"; o["memo"] = "店舗ページのアクセス欄を読めない"; out["stores"][p] = o; continue
    o["name"], o["address"], o["hours"], o["closed"] = m.group(1), m.group(2), m.group(3).replace("\u3000", "／"), m.group(4)
    o["access"] = re.sub(r"(線|ライン|ライナー) \| ", r"\1 ", m.group(5)).replace(" | ", "／")
    t = s[s.find("整体✕トレーニングプラン | プラン料金"):]
    A = re.findall(r"月(\d+)プラン \| (?:オススメ \| プラン \| )?1回あたり \| ([\d,]+) \| 円 \| （税込 \| ([\d,]+) \| 円） \| (?:00 \| )?合計 \| ([\d,]+) \| 円 \| （税込 \| ([\d,]+) \| 円）", t)
    k = t.find("永年10%OFF")
    PL = []
    for c, a, b, tot, tt in A:
        pair = k >= 0 and t.find(f"合計 | {tot} |") > k
        PL.append({"label": ("ペア割り（2人で入会・永年10%OFF）" if pair else "整体×トレーニング") + f" 月{c}回 月額 {tt}円（税込・1回 {b}円）", "count": int(c), "price": num(tt), **({"hide": True} if pair else {})})
    o["plans"] = PL
    m = re.search(r"入会金 \| ([\d,]+) \| 円 \| （税込 \| ([\d,]+) \| 円）", t)
    o["fee"] = {"text": f"入会金 {m.group(2)}円（税込・税別{m.group(1)}円）", "prices": [num(m.group(2))]} if m else None
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/chart.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status",""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), o.get("closed"), "|", [(q["count"], q["price"], bool(q.get("hide"))) for q in o.get("plans", [])], (o.get("fee") or {}).get("prices"))
