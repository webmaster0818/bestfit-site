#!/usr/bin/env python3
"""BOSTY（/gyms/bosty/*）の公式の値を書き写す（区分③やり直し）。
公式：bosty.jp。/store/<店>/（営業時間・住所・アクセス）、/store/（店舗一覧：恵比寿・六本木・銀座の3店）、/price/（料金・入会金・体験・レンタル）、/qa/（支払い）
・大宮スタジオは公式の店舗一覧・トップの体験導線（六本木・恵比寿・銀座）に無く、サイト内に「大宮」の文字なし
・入会金33,000円→11,000円。体験トレーニング60分11,000円→キャンペーン中で無料（ピラティス体験6,600円）
・法人様向けプラン・オプション（ストレッチ単発・ピラティス単発）は料金プランから除く
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://bosty.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("bosty_jp_price_.html"); lst = rd("bosty_jp_store_.html"); qa = rd("bosty_jp_qa_.html")
def P(label, cnt, mn, price, needle, **kw):
    assert needle in pr, needle
    return {"label": label, "count": cnt, "minutes": mn, "price": price, **kw}
assert "パーソナル.ピラティスは各60分になります。" in pr
PL = [P("ボディメイクプラン 月4回 ¥49,800（税込・60分）", 4, 60, 49800, "ボディメイクプラン | 体験 | ¥11,000（税込） | →キャンペーンで無料 | 月4回 | ¥49,800（税込）"),
      P("ボディメイクプラン 月8回 ¥88,000（税込・60分）", 8, 60, 88000, "月8回 | ¥88,000（税込）"),
      P("ボディメイク×姿勢改善プラン 月4回＋ストレッチ2回（ストレッチ30分）¥66,000（税込）", 4, 60, 66000, "ボディメイク×姿勢改善プラン | 月4回＋ストレッチ2回（ストレッチ30分） | ¥66,000（税込）", name_re="姿勢"),
      P("ピラティスプラン 月4回 ¥66,000（税込・60分）", 4, 60, 66000, "ピラティスプラン | 体験 | ¥6,600（税込） | 月4回 | ¥66,000（税込）", name_re="ピラティス"),
      P("ピラティスプラン 月8回 ¥112,000（税込・60分）", 8, 60, 112000, "月8回 | ¥112,000（税込）"),
      P("回数券 4回券 ¥55,000（税込）", 4, 60, 55000, "回数券 | 4回券 | ¥55,000（税込）", memo="回数券はピラティスプランの下に掲載（どのプランの回数券かの明記なし）"),
      P("回数券 8回券 ¥110,000（税込）", 8, 60, 110000, "8回券 | ¥110,000 （税込）", memo="回数券はピラティスプランの下に掲載（どのプランの回数券かの明記なし）"),
      P("回数券 16回券 ¥207,500（税込）", 16, 60, 207500, "16回券 | ¥207,500 （税込）", memo="回数券はピラティスプランの下に掲載（どのプランの回数券かの明記なし）"),
      P("回数券 24回券 ¥288,200（税込）", 24, 60, 288200, "24回券 | ¥288,200 （税込）", memo="回数券はピラティスプランの下に掲載（どのプランの回数券かの明記なし）")]
assert "入会金 | 33,000円（税込） | → 11,000円（税込）" in pr and "体験トレーニング60分 | 11,000円 | （税込） | →キャンペーン中で無料" in pr
assert "全てのプランに服上下レンタル、お水付いております。" in pr and "①クレジット払いをご利用頂き" in qa and "②当社提携ローン会社にて２～60回" in qa
LIST = re.findall(r"\| ([^|]+?) \| 営業時間 \| ：", lst)
out = {"brand": "bosty", "list_url": B + "store/", "common": {"price_src": B + "price/", "plans": PL,
    "fee": {"text": "入会金33,000円（税込）→11,000円（税込）", "prices": [33000, 11000], "fix": "通常33,000円を主にし、「→11,000円」を添える"},
    "trial": {"text": "無料カウンセリング30分・体験トレーニング60分11,000円（税込）→キャンペーン中で無料（ピラティス体験¥6,600）", "prices": [11000, 0], "src": B + "price/"}, "trial_src": B + "price/",
    "payment": {"text": "①クレジット払い（クレジット会社で分割手続き可）②当社提携ローン（2～60回）③2ヶ月以上のプランはご来店月数での分割対応", "kinds": ["クレジットカード", "分割・ローン"], "src": B + "qa/"}, "payment_src": B + "qa/",
    "rental": {"text": "全てのプランに服上下レンタル、お水付き", "items": {"ウェア": "無料"}, "src": B + "price/"}, "rental_src": B + "price/",
    "campaign": {"text": "体験トレーニング60分 11,000円→キャンペーン中で無料／入会金33,000円→11,000円", "src": B + "price/", "until": None}},
    "stores": {}}
PG = {"roppongi": "roppongi", "ginza2": "ginza", "ebisu": "ebisu"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bosty.json"), encoding="utf-8"))["stores"]):
    k = p.split("/")[-1]
    if k not in PG:
        out["stores"][p] = {"status": "closed", "src": B + "store/", "evidence": "公式の店舗一覧：" + "・".join(LIST),
                            "memo": "公式の店舗一覧（/store/）とトップの体験導線（六本木・恵比寿・銀座）に大宮スタジオが無い。保存した公式ページに「大宮」の文字なし。閉店の告知も見当たらない（2026-12-25確認）"}; continue
    s = rd(f"bosty_jp_store_{PG[k]}_.html")
    nm = re.search(r"HOME \| > \| 店舗 \| > \| (.+?) \|", s).group(1)
    m = re.search(r"営業時間 \| ： \| (.+?) \| 住所 \| ： \| (?:〒[\d\-]+ )?(.+?) \| アクセス \| ： \| (.+?) \| (?:LINE@友だち追加)", s)
    hr, ad, rest = m.groups()
    acc = list(dict.fromkeys(x.replace("　", " ") for x in rest.split(" | ") if re.search(r"駅.*徒歩\d+分", x) and not x.startswith(("①", "②", "③", "＊"))))
    out["stores"][p] = {"src": B + f"store/{PG[k]}/", "name": nm, "address": ad, "access": "／".join(acc), "hours": hr, "closed": None}
    if k == "roppongi": out["stores"][p]["name_memo"] = "公式の店舗ページ・一覧とも「BOSTYジム 六本木」（トップの体験導線は「六本木スタジオを体験する」）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bosty.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("evidence", ""))
