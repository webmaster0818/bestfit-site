#!/usr/bin/env python3
"""EAGLE BASE（/gyms/eaglebase/*）の公式の値を書き写す（区分③やり直し）。
公式：gym.eaglebase-gym.com/access/<店>/（所在地・営業時間・最寄り駅）、/price/（全店共通の料金）、/faq/
・料金：月4回プラン 31,900円（60分×4）／トライアルコース 77,000円（8回）／スタンダードコース 149,600円（16回）（いずれも税込・「〜」付き）。高回数のプランは「詳細は店頭にて」で金額の記載なし
・入会金 33,000円（当日入会で半額）。体験トレーニング 5,500円→今なら0円（入会キャンペーン実施中・期限の記載なし）
・支払い方法：FAQに「当日入会でクレジットカードでお支払いされる方はカードをお持ちください」のみ（ほかの手段は記載なし）。レンタルの記載なし（体験時はシューズ等を持参）
使い方：python3 scripts/verify/off3_eaglebase.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; PR = "https://gym.eaglebase-gym.com/price/"; FAQ = "https://gym.eaglebase-gym.com/faq/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/eaglebase.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
out = {"brand": "eaglebase", "list_url": cfg.get("list_url", ""), "common": {
    "price_src": PR,
    "plans": [{"label": "月4回プラン 31,900円〜（税込・60分×月4回）", "count": 4, "minutes": 60, "price": 31900},
              {"label": "トライアルコース 77,000円〜（税込・60分×8回）", "count": 8, "minutes": 60, "price": 77000},
              {"label": "スタンダードコース 149,600円〜（税込・60分×16回）", "count": 16, "minutes": 60, "price": 149600}],
    "plans_unlisted": "公式は「その他、高回数のプランもございますので、詳細は店頭にてご確認ください」とし、金額を載せていない",
    "fee": {"text": "入会金 33,000円（税込）。当日入会で半額", "prices": [33000], "src": PR},
    "trial": {"text": "体験トレーニング 5,500円（税込）。入会キャンペーンで今なら0円（期限の記載なし）", "prices": [5500, 0], "fix": "通常5,500円を主にし、「今なら0円（キャンペーン中・2026-12-25確認・期限の記載なし）」を添える", "src": PR},
    "payment": {"text": "クレジットカード（FAQに当日入会時のカード払いの記載。ほかの手段は記載なし）", "kinds": ["クレジットカード"], "partial": True, "src": FAQ},
    "rental": None, "rental_src": FAQ},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    f = os.path.join(SRC, "pages", fn(u) + ".html") if u else ""
    if not u or not os.path.exists(f) or os.path.getsize(f) < 500:
        out["stores"][p] = {"status": "nostore", "src": u or cfg.get("list_url", ""), "memo": "公式の店舗一覧に該当する店舗ページが無い"}; continue
    s = " | ".join(text(open(f, encoding="utf-8", errors="ignore").read()).split("\n"))
    o = {"src": u}
    m = re.search(r"access \| (?:EAGLE ?BASE ?)?(\S+?店)(?:へのアクセス|への行き方)\S* \| 【所在地】 \| (?:〒[\d\-]+ \| )?(.+?) \| 【(?:営業時間|最寄り駅)】", s)
    if not m: o["status"] = "nostore"; o["memo"] = "店舗ページの店舗情報欄を読めない"; out["stores"][p] = o; continue
    o["name"], o["address"] = m.group(1), m.group(2).replace(" | ", " ")
    mh = re.search(r"【営業時間】 \| (.+?) \| 【", s); h = mh.group(1).replace(" | ", "／") if mh else ""
    mc = re.search(r"／?定休日[：:](.+)$", h); o["closed"] = mc.group(1) if mc else None
    o["hours"] = re.sub(r"／?定休日[：:].+$", "", h)
    ma = re.search(r"【最寄り駅】 \| (.+?) \| Google", s); o["access"] = ma.group(1).replace(" | ", "／") if ma else ""
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/eaglebase.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), o.get("closed"))
