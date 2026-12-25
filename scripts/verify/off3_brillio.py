#!/usr/bin/env python3
"""Brillio（/gyms/brillio/*）の公式の値を書き写す（区分③やり直し）。
公式：brillio-gym.com。店舗ページ /<店>（住所・営業時間・定休日・交通）、トップ・/plan の「各店舗のアクセス情報」（店舗一覧）、/plan（料金・体験・入会金・支払い・アメニティ）
・公式の店舗は 西川口・川口・大宮・所沢・南浦和 の5店。浦和店は無い（「東仲町」の文字もサイト内に無い）
・当サイト /gyms/brillio/kawaguchi は店名「西川口店」・住所 西川口1-20-21 なので公式 /nishikawaguchi と突き合わせる（公式 /kawaguchi は幸町の川口店で別店）
・月額コース：月8回66,000円・月6回52,800円・月4回37,400円・月2回19,800円（税込・1回50分）。体験レッスン 通常5,500円→無料、入会金 通常33,000円→無料
・支払い：クレジットカード・現金払い・口座振替。ウェア・シューズ・タオル等の無料レンタル
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://brillio-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pl = rd("brillio-gym_com_plan.html"); top = rd("brillio-gym_com_.html")
def P(label, cnt, price, needle):
    assert needle in pl, needle
    return {"label": label, "count": cnt, "minutes": 50, "price": price}
assert "50分 | マンツーマン指導" in pl
PL = [P("月8回コース 合計66,000円（1回7,500円・税込8,250円）", 8, 66000, "月8回コース | 短期間で | 結果を出したい人に | 1回 | 7,500 | 円 | （税込8,250円） | 合計66,000円"),
      P("月6回コース 合計52,800円（1回8,000円・税込8,800円）", 6, 52800, "月6回コース | 無理なく身体を | 変えたい方に | 1回 | 8,000 | 円 | （税込8,800円） | 合計52,800円"),
      P("月4回コース 合計37,400円（1回8,500円・税込9,350円）", 4, 37400, "月4回コース | ゆっくり痩せたい方に | おすすめ | 1回 | 8,500 | 円 | （税込9,350円） | 合計37,400円"),
      P("月2回コース 合計19,800円（1回9,000円・税込9,900円）", 2, 19800, "月2回コース | 運動習慣を | 身につけたい方に | 1回 | 9,000 | 円 | （税込9,900円） | 合計19,800円")]
assert "体験レッスン | 通常5,500円(税込) | 無料 | 入会金 | 通常33,000円(税込) | 無料" in pl
assert "ご利用いただけるお支払い方法 | check_circle | クレジットカード | check_circle | 現金払い | check_circle | 口座振替" in pl
assert "手ぶらで通える | ウェアレンタルすべて無料 | ウェア | ハーフパンツ | ソックス | シューズ | タオル" in pl and "3点すべて無料 | ウェア・シューズ・タオル" in pl
acc = top[top.find("ACCESS | Brillio各店舗のアクセス情報"):top.find("Brillioの店舗一覧", top.find("ACCESS | Brillio各店舗のアクセス情報"))]
LS = {m.group(1): {"address": m.group(2).replace(" | ", " "), "closed": m.group(3)} for m in re.finditer(r"Brillio\s(\S+店) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| .+? \| 定休日 \| (.+?) \| アクセス", acc)}
LIST = "・".join(LS)
out = {"brand": "brillio", "list_url": B, "common": {"price_src": B + "plan", "plans": PL,
    "fee": {"text": "入会金 通常33,000円(税込)→無料（無料キャンペーン実施中）", "prices": [33000, 0], "fix": "通常33,000円を主にし、「無料キャンペーン実施中」を添える"},
    "trial": {"text": "体験レッスン 通常5,500円(税込)→無料（無料キャンペーン実施中）", "prices": [5500, 0], "src": B + "plan", "fix": "通常5,500円を主にし、「無料キャンペーン実施中」を添える"}, "trial_src": B + "plan",
    "payment": {"text": "クレジットカード・現金払い・口座振替", "kinds": ["クレジットカード", "現金", "口座振替"], "src": B + "plan"}, "payment_src": B + "plan",
    "rental": {"text": "ウェアレンタルすべて無料（ウェア・ハーフパンツ・ソックス・シューズ・タオル）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "plan"}, "rental_src": B + "plan",
    "campaign": {"text": "入会金 通常33,000円→無料・体験レッスン 通常5,500円→無料（無料キャンペーン実施中）", "src": B + "plan", "until": None}},
    "stores": {}}
PG = {"omiya": "oomiya", "tokorozawa": "tokorozawa", "kawaguchi": "nishikawaguchi"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/brillio.json"), encoding="utf-8"))["stores"]):
    k = p.split("/")[-1]
    if k not in PG:
        out["stores"][p] = {"status": "closed", "src": B, "evidence": "公式の店舗一覧：" + LIST,
                            "memo": "公式トップ・/plan の店舗一覧（" + LIST + "）とメニューに浦和店が無い。当サイトの住所（東仲町25-11）も公式サイト内に無い。閉店の告知は保存したページに無い（2026-12-25確認）"}; continue
    s = rd(f"brillio-gym_com_{PG[k]}.html")
    m = re.search(r"のアクセス情報 \| .+? \| (\S+店) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 交通 \| (.+?) \| 駐車場", s)
    nm, ad, hr, cl, ac = m.groups()
    o = {"src": B + PG[k], "name": nm, "address": ad.replace(" | ", " "), "hours": hr, "closed": cl, "access": ac}
    if LS[nm]["closed"] != cl:
        o["hours_memo"] = f"定休日は店舗ページの「{cl}」を採った。公式トップ・/plan の店舗一覧では「{LS[nm]['closed']}」で、公式の中で食い違う"
    if k == "kawaguchi":
        o["name_memo"] = "当サイトの店名「西川口店」・住所（西川口1-20-21）は公式の西川口店（/nishikawaguchi）。公式には別に川口店（幸町2-15-2・/kawaguchi）がある。当サイトのURLスラッグ kawaguchi は西川口店を指す"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/brillio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), "|", o.get("evidence", ""), o.get("hours_memo", ""))
