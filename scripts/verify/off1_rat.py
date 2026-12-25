#!/usr/bin/env python3
"""Rat（/gyms/rat/*）の公式の値を書き写す（区分①やり直し）。
公式：ratgym.jp。店舗ページ /shop/<県>/<店>/（店名・アクセス・住所・営業時間・定休日・支払方法・設備）、料金 /service/。
・料金ページの8回コース（シェイプアップ・美ボディメイク 131,150円／短期ダイエット集中 147,780円）は
  「12月25日までの当日入会・各店先着10名」の10%OFF適用後の価格。通常価格は公式に記載なし → plans は [] とし、キャンペーン欄に書く
・入会金 通常29,800円（税込）、当日入会・各店先着10名は0円
使い方：python3 scripts/verify/off1_rat.py <保存先>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://ratgym.jp"; SV = f"{B}/service/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def rd(u): return " | ".join(l.strip() for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n") if l.strip())

sv = rd(SV)
camp = re.findall(r"(シェイプアップ|美ボディメイク|短期ダイエット集中) \| [^|]+ \| 分割例 \| 月々 \| ([\d,]+) \| 円〜 \| 8回分（税込） \| ([\d,]+) \| 円", sv)
assert [c[0] for c in camp] == ["シェイプアップ", "美ボディメイク", "短期ダイエット集中"], camp
assert "12月25日までの当日入会で、各店先着10名 | 入会金が無料、コース料金が10%OFFに。 | 表示は割引後の税込価格です。" in sv
assert "入会金　通常29,800円（税込） | 当日入会・各店舗先着10名様は | 0円" in sv
assert "料金や取扱コースは店舗により異なります。" in sv
faq_pay = re.search(r"振込や分割払いもできますか？ \| ([^|]+)", sv).group(1)
assert "ウェア上下・シューズ・タオルは無料レンタル" in sv
ctext = "12月25日までの当日入会・各店先着10名：入会金無料・コース料金10%OFF。割引後の税込価格 " + "／".join(f"{n} 1回50分×8回 {p}円" for n, _, p in camp)

common = {
    "price_src": SV, "plans": [],
    "plans_unlisted": "料金ページの8回コースの金額は「12月25日までの当日入会・各店先着10名」の10%OFF適用後の価格のみ。通常価格は公式に記載なし（料金や取扱コースは店舗により異なると記載）",
    "campaign": {"text": ctext, "src": SV, "until": "2026-12-25"},
    "fee": {"text": "入会金　通常29,800円（税込）。当日入会・各店舗先着10名様は0円（12月25日まで）", "prices": [29800, 0], "src": SV},
    "trial": {"text": "無料相談・見学　0円／約60分。トレーニング体験を含めると合計約90分。体験の実施・料金は店舗により異なります（事前に問い合わせ）", "prices": [0], "src": SV,
              "memo": "0円は無料相談・見学。トレーニング体験の料金は公式に記載なし"},
    "rental": {"text": "ウェア上下・シューズ・タオルは無料レンタル", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": SV},
}
MAP = {"/gyms/rat/shinjuku": "tokyo/shinjukuminami", "/gyms/rat/nakano": "tokyo/nakano", "/gyms/rat/kasukabe": "saitama/kasukabe"}
lst = rd(f"{B}/shop/")
out = {"brand": "rat", "checked": "2026-12-25", "list_url": f"{B}/shop/", "common": common, "stores": {}}
for p, k in MAP.items():
    u = f"{B}/shop/{k}/"; s = rd(u)
    m = re.search(r"パーソナルジムRat \| (\S+店) \| (?:ピラティスのご案内 \| )?(.+?) \| 営業時間　(\S+)", s)
    a = re.search(r"アクセス \| 〒[\d\-]+ \| (.+?) \| ", s)
    c = re.search(r"営業時間 \| (\S+) \| 定休日 \| (.+?) \| 電話番号", s)
    pay = re.search(r"支払方法 \| (.+?) \| ご利用いただけます。 \| 回数・手数料は無料相談でご確認ください。.*?(現金でのお支払いをご希望の方は、事前に店舗へご相談ください。)", s)
    kinds = pay.group(1).split(" | ")
    assert m.group(1) in lst, m.group(1)
    o = {"src": u, "name": m.group(1), "address": a.group(1), "access": m.group(2), "hours": c.group(1), "closed": c.group(2),
         "payment": {"text": "支払方法：" + "・".join(kinds) + "（回数・手数料は無料相談で確認）。" + pay.group(2), "src": u,
                     "kinds": [{"分割払い": "分割・ローン"}.get(x, x) for x in kinds],
                     "memo": "料金ページのよくある質問は「" + faq_pay + "」で、交通系IC・PayPay は店舗ページに記載なし（公式の中で記載が違う）"}}
    out["stores"][p] = o
out["common"]["plans_note"] = "料金や取扱コースは店舗により異なります"  # 公式の記載（tomomi-2 1585978165166211174：注記を料金表に添える）
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/rat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(ctext)
for p, o in out["stores"].items(): print(p, o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", o["payment"]["text"])
