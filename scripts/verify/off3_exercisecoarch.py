#!/usr/bin/env python3
"""エクササイズコーチ（当サイトのスラッグ綴り違い exercisecoarch＝横浜店のみ。off3_exercisecoach.py と同じ読み方）（/gyms/exercisecoarch/*）の公式の値を書き写す（区分③やり直し）。
公式：exercisecoach.co.jp/store/<店>/（住所・アクセス・営業時間・定休日・店舗別の料金表）
共通：/program（入会金19,800円・レンタルウェア/シューズ完備〔フリープランは別途1,100円〕）、/faq（会費はクレジットカードまたは口座引き落とし。入会時の前払いはクレジットカードか現金）
・料金表は店舗ページの「パーソナル（コーチと1対1）」スタンダード／デイプラン。パートナーコースは /program に説明はあるが金額の記載なし
使い方：python3 scripts/verify/off3_exercisecoach.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; PG = "https://exercisecoach.co.jp/program"; FAQ = "https://exercisecoach.co.jp/faq"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/exercisecoarch.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
out = {"brand": "exercisecoarch", "list_url": cfg.get("list_url", ""), "common": {
    "fee": {"text": "入会金 19,800円（税込）", "prices": [19800], "src": PG},
    "trial": {"text": "無料体験（20分のAIフィットネス体験・所要60分程度）", "price": 0, "src": FAQ},
    "payment": {"text": "会費はクレジットカード決済または口座引き落とし（入会時の前払いはクレジットカードまたは現金）", "kinds": ["クレジットカード", "口座振替", "現金"], "src": FAQ},
    "rental": {"text": "レンタルウェア・シューズ完備（フリープランは別途1,100円）。タオルの記載なし", "items": {"ウェア": "無料", "シューズ": "無料"}, "src": PG}},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    f = os.path.join(SRC, "pages", fn(u) + ".html") if u else ""
    if not u or not os.path.exists(f) or os.path.getsize(f) < 500:
        out["stores"][p] = {"status": "nostore", "src": u or cfg.get("list_url", ""), "memo": cfg.get("store_memo", {}).get(p) or "公式の店舗一覧に該当する店舗ページが無い"}; continue
    s = " | ".join(text(open(f, encoding="utf-8", errors="ignore").read()).split("\n"))
    o = {"src": u, "price_src": u}
    m = re.search(r"店舗一覧 \| (\S+店) \| \1 \| (.+?) \| アクセス \| (.+?) \| TEL \| [\d\-]+ \| 営業時間 \| (.+?) \| (?=※予約|定休日|支払い方法)", s)
    if not m: o["status"] = "nostore"; o["memo"] = "店舗ページの店舗情報欄を読めない"; out["stores"][p] = o; continue
    o["name"], o["address"], o["access"], o["hours"] = m.group(1), m.group(2), m.group(3).replace(" | ", "／"), m.group(4).replace(" | ", "／")
    mc = re.search(r"定休日：(.+?) \| ", s[m.end() - 2:m.end() + 300]); o["closed"] = mc.group(1) if mc else None
    i = s.find("PRICE & PLAN"); j = s.find("COACH", i); T = [x.strip() for x in s[i:j].split(" | ")]
    plans = []; course = "パーソナル"; sub = "スタンダード（全営業時間）"
    for k, t in enumerate(T):
        if t.startswith("友人・家族と通うパートナーコース"): course = "パートナー"; sub = "スタンダード（全営業時間）"
        elif t == "スタンダード": sub = "スタンダード（全営業時間）"
        elif t == "デイプラン" and k + 2 < len(T): sub = f"デイプラン（{T[k + 2]}）" if re.search(r"\d+:\d+", T[k + 2]) else "デイプラン"
        elif t == "回/月額" and re.fullmatch(r"\d+", T[k - 1]) and k + 3 < len(T) and T[k + 2] in ("¥", "￥"):
            c, pr = int(T[k - 1]), int(T[k + 3].replace(",", ""))
            DAY = r"(デイ|ディ(?![ヴビ]))"
            if course == "パートナー": nre = r"パートナー" + (rf".*{DAY}" if sub.startswith("デイ") else rf"(?!.*{DAY})")
            else: nre = r"^(?!.*パートナー)" + (rf".*{DAY}" if sub.startswith("デイ") else rf"(?!.*{DAY})")
            plans.append({"label": f"{course}（{'コーチ1名に2名' if course == 'パートナー' else 'コーチと1対1'}）{sub} 月{c}回 {pr:,}円（税込）", "count": c, "minutes": None, "price": pr, "name_re": nre})
    o["plans"] = plans
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/exercisecoarch.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", (o.get("access") or "")[:40], "|", o.get("hours"), o.get("closed"), "|", [q["price"] for q in o.get("plans") or []])
