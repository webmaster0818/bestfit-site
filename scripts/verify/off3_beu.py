#!/usr/bin/env python3
"""ビーユー（/gyms/beu/*）の公式の値を書き写す（区分③やり直し）。
公式：beu.co.jp。各店ページの「アクセス」（住所・営業時間・アクセス）、/plan-fee/（料金・入会金・レンタル）。
・月額コース 月1回11,000円／月2回19,800円／月3回28,000円／月4回35,000円、チケット8 75,000円／チケット16 140,000円（各60分・税込）。整体マッサージは除外
・入会金・事務手数料 0円。レンタル一式（ウェア・シューズ・水・タオル）すべて無料
・体験：画像バナー「初回限定体験コース（90分）通常価格11,000円 → 初回限定3,000円（税込）・初回体験後の入会で無料に」（画像の文字を書き写し、2026-12-25）
・支払い：画像「ご利用可能なクレジットカード一覧」＝VISA・Mastercard・JCB・American Express（画像の文字を書き写し）。他の手段の記載なし
・田町三田店は田町店ページ（/tamachi/）の2店目として案内
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://beu.co.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pf = rd("beu_co_jp_plan-fee_.html"); seg = pf[pf.find("※全て税込表記"):pf.find("整体マッサージ")]
PL = [{"label": f"{n} 60分×{c}回 {p}円（税込）", "count": int(c), "minutes": 60, "price": int(p.replace(",", ""))} for n, c, p in re.findall(r"(月\d回|チケット\d+) \| 60分×(\d+)回 \| ¥([\d,]+)", seg)]
out = {"brand": "beu", "list_url": B, "common": {"price_src": B + "plan-fee/", "plans": PL,
    "fee": {"text": "入会金・事務手数料 0円", "prices": [0]},
    "trial": {"text": "初回限定体験コース（90分）初回限定3,000円（税込・通常価格11,000円）。初回体験後の入会で無料（料金ページのバナー画像の表記）", "prices": [3000, 0], "fix": "初回限定3,000円（通常11,000円）を主にし、「体験後の入会で無料」を添える"},
    "payment": {"text": "クレジットカード（VISA・Mastercard・JCB・American Express）※料金ページの画像「ご利用可能なクレジットカード一覧」", "kinds": ["クレジットカード"]},
    "rental": {"text": "レンタル一式（ウェア・シューズ・水・タオル）すべて無料", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}}},
    "stores": {}}
MAP = {"tamachi": ("tamachi", "ビーユー田町芝浦店"), "mita": ("tamachi", "ビーユー田町三田店"), "ginza": ("ginzatsukiji", None), "uehara": ("yoyogi-uehara", None), "kannai": ("kannai", None)}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/beu.json"), encoding="utf-8"))["stores"]):
    pg, want = MAP[p.split("/")[-1]]; s = rd(f"beu_co_jp_{pg}_.html")
    ms = list(re.finditer(r"\| ([^|]+店[^|]*) \| Google MAPで確認する \| 住所 \| (?:〒[\d\-]+ \| |〒[\d\-]+ )?(.+?) \| 営業時間 \| (.+?) \| アクセス \| (.+?)(?= \| (?:[^|]*店 \| Google MAP|トレーナー紹介|よくある))", s))
    ms = [m for m in ms if not want or m.group(1) == want]
    if not ms: print("NG", p); continue
    m = ms[0]
    out["stores"][p] = {"src": B + pg + "/", "name": m.group(1), "address": m.group(2).replace("&;", "&").replace("K&R;", "K&R"), "hours": re.sub(r" \| (定休日：.+)$", "", m.group(3)).replace(" | ", " "), "closed": (re.search(r"定休日：(.+)$", m.group(3)) or [None, None])[1], "access": m.group(4).replace(" | ", "／")}
if "/gyms/beu/mita" in out["stores"]:
    out["stores"]["/gyms/beu/mita"].update({"name_mismatch": True, "address_resolved": True,
        "name_memo": "公式の店舗一覧で田町の店は「田町芝浦店」「田町三田店」の2つだけ（tomomi-2 確認 1585949039445155912）。当サイトの「三田店」は「田町三田店」に直す"})
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/beu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["count"], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"])
