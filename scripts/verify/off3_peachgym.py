#!/usr/bin/env python3
"""ピーチジム（/gyms/peachgym/*）の公式の値を書き写す（区分③やり直し）。
公式：peach-gym.com。/stores/akihabara-kanda/（基本情報・コース料金）、/stores/（店舗一覧：秋葉原・神田店のみ）
・麻布十番店：/stores/azabujuban/ は the-personal-gym.com/studio/azabujuban-annex/ へ301転送（THE PERSONAL GYM 麻布十番店ANNEX、住所は当サイトと同じ麻布十番3-2-7 リゾーム麻布十番201）。店舗一覧に無い
・料金は税別と税込の併記 → 税込を採る。各プランの1回の時間は記載なし（体験は55分）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://peach-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
s = rd("peach-gym_com_stores_akihabara-kanda_.html"); lst = rd("peach-gym_com_stores_.html"); az = rd("peach-gym_com_stores_azabujuban_.html")
def n(x): return int(x.replace(",", "").replace("¥", "").replace("￥", ""))
cp = s[s.find("COURSES&PRICE"):s.find("簡単3STEP")]
PL = []
for lab, a, b in re.findall(r"(\d+回コース\(月?\S+のペース\)) \| ([\d,]+)円（([\d,]+)円 税込）", cp):
    PL.append({"label": f"月額プラン {lab} {b}円（税込）", "count": int(re.match(r"\d+", lab).group()), "minutes": None, "price": n(b)})
tk = cp[cp.find("回数券コース"):cp.find("食事指導コース")]
for c, b in re.findall(r"\| (\d+)回 \| (?:[\d,]+円/月（36回払い 税込） \| )?[\d,]+円 \| （?([\d,]+)円[（ ]税込）", tk):
    PL.append({"label": f"回数券コース {c}回 {b}円（税込）", "count": int(c), "minutes": None, "price": n(b)})
fd = cp[cp.find("食事指導コース"):]
for c, mo, b in re.findall(r"(\d+)回/(\d+)ヶ月 \| \(週\dペース\) \| [\d,]+円 \| （([\d,]+)円 税込）", fd):
    PL.append({"label": f"食事指導コース {c}回/{mo}ヶ月 {b}円（税込）", "count": int(c), "minutes": None, "price": n(b)})
assert len(PL) == 3 + 5 + 5, len(PL)
assert "体験レッスン | (1回のみ) | ¥5,000 | 1回(55分)(税込:¥5,500)" in cp and "入会金 | (1回のみ) | 今だけ限定 | ¥30,000 | →¥0 | (税込:￥33,000)" in cp
m = re.search(r"住所 \| 〒[\d\-]+\s+(.+?) \| アクセス \| (.+?) \| 電話番号 .+? \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| Instagram .+? \| 支払い方法 \| (.+?) \|", s)
ad, ac, hr, cl, pay = m.groups()
assert "半袖ウェア" in s and "トレーニングシューズ | (22~25cm) | レンタルタオル" in s and "トレーニングに必要なアイテムは全て無料レンタル" in s
out = {"brand": "peachgym", "list_url": B + "stores/", "common": {}, "stores": {}}
out["stores"]["/gyms/peachgym/akihabara"] = {"src": B + "stores/akihabara-kanda/", "name": "ピーチジム秋葉原・神田店", "address": ad.replace("  ", " "),
    "access": "／".join(x.lstrip("・").replace("　", " ") for x in ac.split(" | ")), "hours": hr, "closed": cl, "price_src": B + "stores/akihabara-kanda/", "plans": PL,
    "fee": {"text": "入会金 ¥30,000（税込:￥33,000）→今だけ限定¥0（体験プラン後に即入会で無料）", "prices": [33000, 0]},
    "trial": {"text": "体験レッスン（1回のみ）1回(55分) ¥5,000（税込:¥5,500）", "prices": [5500], "src": B + "stores/akihabara-kanda/"},
    "payment": {"text": pay, "kinds": ["現金", "クレジットカード", "銀行振込", "分割・ローン"]},
    "rental": {"text": "トレーニングに必要なアイテムは全て無料レンタル（半袖ウェア・レギンス・インナーブラ・靴下・トレーニングシューズ・レンタルタオル）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}},
    "campaign": {"text": "入会金 今だけ限定 ¥30,000（税込:￥33,000）→¥0", "src": B + "stores/akihabara-kanda/", "until": None}}
assert "THE PERSONAL GYM 麻布十番店ANNEXの" in az and "麻布十番３丁目２−７ リゾーム麻布十番 201" in az
LIST = "・".join(re.findall(r"\| (ピーチジム\S+店) \| 〒", lst))
out["stores"]["/gyms/peachgym/azabujuban"] = {"status": "closed", "src": B + "stores/", "evidence": "公式の店舗一覧：" + LIST,
    "memo": "公式の店舗一覧（/stores/）に麻布十番店が無い（2026-12-25確認）。旧店舗ページ https://peach-gym.com/stores/azabujuban/ は https://the-personal-gym.com/studio/azabujuban-annex/ へ301転送され、転送先は別ブランド「THE PERSONAL GYM 麻布十番店ANNEX」（住所は当サイトと同じ 港区麻布十番3-2-7 リゾーム麻布十番201）。peach-gym.com/azabu-juban-gym/ は周辺ジムの紹介記事"}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/peachgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), o.get("evidence", ""))
print([(q["label"], q["price"]) for q in PL])
