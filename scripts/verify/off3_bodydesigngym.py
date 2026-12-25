#!/usr/bin/env python3
"""BodyDesignGYM（/gyms/bodydesigngym/*）の公式の値を書き写す（区分③やり直し）。
公式：bodydesigngym.com/gym/<店>/（住所・アクセス・営業時間・定休日・設備タグ）、/price/（全店共通の料金）
・料金（税込）：画像モニター・学生応援 各22,000円／クイック50分×10回 88,000・×20回 165,000・×30回 231,000／トライヤル8（75分×8回）92,400（入会金33,000）／
  スタンダード16（75分×16回）184,800／スタンダード24（75分×24回）277,200／シニア（50分×16回）135,520／ペア（75分×16回）116,600/1人
・入会金：トライヤル8のみ33,000円、ほかは0円。「全コースにて入会金キャンペーン適応中」「入会金・体験0円キャンペーン」（期限の記載なし）
・体験：料金の記載は「入会金・体験0円キャンペーン」のみ。決済：振込・クレジットカード・分割払い可。レンタル：店舗ページの設備タグに「レンタルウェア」
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; PR = "https://bodydesigngym.com/price/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bodydesigngym.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
PL = [("画像モニター（初回限定）", None, None, 22000), ("学生応援（初回限定）", None, None, 22000),
      ("クイックコース 50分×10回", 10, 50, 88000), ("クイックコース 50分×20回", 20, 50, 165000), ("クイックコース 50分×30回", 30, 50, 231000),
      ("スタンダードプラン トライヤル8 75分×8回（入会金33,000円）", 8, 75, 92400), ("スタンダード16 75分×16回", 16, 75, 184800),
      ("スタンダード24 75分×24回", 24, 75, 277200), ("シニアプラン 50分×16回", 16, 50, 135520), ("ペアプラン 75分×16回（お一人様）", 16, 75, 116600)]
out = {"brand": "bodydesigngym", "list_url": cfg.get("list_url", ""), "common": {
    "price_src": PR,
    "plans": [{"label": f"{a} {d:,}円（税込）", "count": b, "minutes": c, "price": d} for a, b, c, d in PL],
    "fee": {"text": "入会金：トライヤル8は33,000円（税込）、ほかのコースは0円。「全コースにて入会金キャンペーン適応中」", "prices": [33000, 0], "src": PR},
    "trial": None, "trial_src": PR,
    "payment": {"text": "振込・クレジットカード・分割払い可", "kinds": ["銀行振込", "クレジットカード", "分割・ローン"], "src": PR},
    "campaign": {"text": "入会金・体験0円キャンペーン（公式LINEでクーポン発行）。通常の体験料金は公式に記載なし", "src": PR}},
    "stores": {}}
for p, u in sorted(cfg["stores"].items()):
    s = " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
    o = {"src": u}
    m = re.search(r"BodyDesignGYM ?(\S+店) 情報", s) or re.search(r"BodyDesignGYM ?(\S+?店)", s); o["name"] = m.group(1) if m else None
    m = re.search(r"住所 \| (?:〒[\d\-]+ )?(.+?) \| (?:\((.+?)\) \| )?アクセス \| (.+?) \| TEL", s)
    o["address"] = (m.group(1) + (" " + m.group(2) if m.group(2) else "")) if m else ""; o["access"] = m.group(3).replace(" | ", "／") if m else ""
    m = re.search(r"営業時間 \| (.+?) \| 定休日 \| (.+?) \|", s); o["hours"] = m.group(1).replace(" | ", "／") if m else ""; o["closed"] = (m.group(2) if m else None)
    if o["closed"] and "無休" in o["closed"]: o["closed"] = "なし"
    tags = s[s.find("併設"):s.find("併設") + 300] if "併設" in s else s
    o["rental"] = {"text": "店舗ページの設備タグに「レンタルウェア」（料金の記載なし）", "items": {"ウェア": "あり"}} if "レンタルウェア" in s else None
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bodydesigngym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], o["closed"], "|", bool(o["rental"]))
