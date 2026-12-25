#!/usr/bin/env python3
"""GO'S GYM ゴーズジム（/gyms/gos/*）の公式の値を書き写す（区分③やり直し）。
公式：gos-gym.com。店舗ページ /<店>/ の「アクセス方法」（営業時間・住所・アクセス）、/course/（料金・入会金・支払い・レンタル・体験）、店舗ページのQ&A（支払い・レンタル）
・コース料金は「通常￥198,000」等（税表記なし。期間限定キャンペーン価格￥150,000に「（税込￥165,000）」とあり、通常価格は税別とみられる）と
  「期間限定 特別キャンペーン料金（コース料金￥48,000（税込¥52,800）割引き）」の2本立て。通常価格は税込が無いので price は None、キャンペーン価格は税込で記録
・入会金 通常￥30,000→￥0（期間限定）。契約事務手数料3,300円（税込）。無料トレーニング体験
・定休日の記載は公式に無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://gos-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
co = rd("gos-gym_com_course_.html")
def seg(a, b): i = co.find(a); j = co.find(b, i + 1) if b else len(co); assert i >= 0 and j > i, (a, b); return co[i:j]
SEC = {"bm": seg("ボディメイキング | コース | 人気No.1", "整体・ボディ | メンテナンスコース | 整体"), "sb": seg("整体・ボディ | メンテナンスコース | 整体", "ロングコース | じっくり"),
       "lg": seg("ロングコース | じっくり", "レディスプラン | 美しく"), "ld": seg("レディスプラン | 美しく", "ブライダルコース | 挙式"),
       "br": seg("ブライダルコース | 挙式", "シニアコース | いつまでも"), "sn": seg("シニアコース | いつまでも", "無料トレーニング | 体験予約")}
for v in SEC.values(): assert "期間限定 | 特別キャンペーン料金 | コース料金 | ￥48,000 | （税込¥52,800） | 割引き | 入会金 | ￥30,000 | ￥0" in v
PL = []
def add(sec, course, head, cnt, mn, reg, camp, incl, nre=None):
    nd = f"{head} | ￥{reg:,} | ￥ | {camp:,} | （税込￥{incl:,}）"
    assert nd in SEC[sec], nd
    base = {"count": cnt, "minutes": mn}
    if nre: base["name_re"] = nre
    PL.append({"label": f"{course} 期間限定特別キャンペーン料金 ￥{camp:,}（税込￥{incl:,}）", "price": incl, **base,
               "memo": f"期間限定の特別キャンペーン料金（通常￥{reg:,}・税表記なし）"})
    PL.append({"label": f"{course} 通常￥{reg:,}（税表記なし・税込の記載なし）", "price": None, **base, "memo": "通常価格は税込の記載なし（price は空）"})
add("bm", "ボディメイキングコース DNA検査なし 16回（1回50分・目安3か月）", "DNA検査なし | 16回 | コース | 目安期間：3か月", 16, 50, 198000, 150000, 165000)
add("bm", "ボディメイキングコース DNA検査あり 16回（1回50分・目安3か月）", "DNA検査あり | 16回 | コース | 目安期間：3か月", 16, 50, 228000, 180000, 198000)
add("bm", "ボディメイキングコース DNA検査あり 32回（1回50分・目安6か月）", "DNA検査あり | 32回 | コース | 目安期間：6か月", 32, 50, 358000, 310000, 341000)
add("sb", "整体・ボディメンテナンスコース DNA検査なし 16回（トレーニング50分＋ボディケア70分の組み合わせ・目安3か月）", "DNA検査なし | 16回 | コース | 目安期間：3か月 | （例：トレーニング50分12回＋ボディーケア（整体）70分4回＝16回）", 16, None, 198000, 150000, 165000, "整体|メンテ")
add("sb", "整体・ボディメンテナンスコース DNA検査あり 16回（トレーニング50分＋ボディケア70分の組み合わせ・目安3か月）", "DNA検査あり | 16回 | コース | 目安期間：3か月 | （例：トレーニング50分12回＋ボディーケア（整体）70分4回＝16回）", 16, None, 228000, 180000, 198000, "整体|メンテ")
add("sb", "整体・ボディメンテナンスコース DNA検査あり 32回（目安6か月）", "DNA検査あり | 32回 | コース | 目安期間：6か月", 32, None, 358000, 310000, 341000, "整体|メンテ")
add("lg", "ロングコース DNA検査なし 16回（ストレッチ30分＆トレーニング50分＝80分/1回・目安3か月）", "DNA検査なし | 16回 | コース | 目安期間：3か月", 16, 80, 298000, 250000, 275000)
add("lg", "ロングコース DNA検査あり 16回（80分/1回・目安3か月）", "DNA検査あり | 16回 | コース | 目安期間：3か月", 16, 80, 328000, 280000, 308000)
add("lg", "ロングコース DNA検査あり 32回（80分/1回・目安6か月）", "DNA検査あり | 32回 | コース | 目安期間：6か月", 32, 80, 580000, 532000, 585200)
add("ld", "レディスプラン 16回（例：トレーニング50分13回＋エステ70分3回・目安3か月・女性限定）", "16回 | コース | 目安期間：3か月 | （例：トレーニング50分13回＋エステ70分3回＝16回）", 16, None, 198000, 150000, 165000, "レディ")
add("br", "ブライダルコース トレーニング12回＋エステ4回（例：トレーニング50分12回＋ブライダルエステ70分4回・目安3か月・女性限定）", "トレーニング | 12回 | ＋エステ | 4回 | 目安期間：3か月 | （例：トレーニング50分12回＋ブライダルエステ70分4回＝16回）", 16, None, 198000, 150000, 165000, "ブライダル")
for mn, rows in ((40, ((8, 112000, 64000, 70400), (12, 132000, 84000, 92400), (16, 152000, 104000, 114400), (24, 192000, 144000, 158400))),
                 (60, ((8, 168000, 120000, 132000), (12, 192000, 144000, 158400), (16, 208000, 160000, 176000), (24, 264000, 216000, 237600)))):
    for c, r, cp, ic in rows:
        add("sn", f"シニアコース {mn}分コース {c}回（60歳以上）", f"{c}回 | コース", c, mn, r, cp, ic, "シニア")
assert "40分 | コース | 8回 | コース | ￥112,000" in SEC["sn"] and "60分 | コース | 8回 | コース | ￥168,000" in SEC["sn"]
PAY = "※分割払いもOK！VISA、MASTER、JCB、AMEX、Diners、銀聯カードがご利用可能で、最大24分割まで可能です。 | その他にペイペイ、LINEペイ、auペイ、アリペイ、メルペイがご利用可能です。"
assert PAY in co and "※ご入会時に、契約事務手数料3,300円（税込）を頂戴しております。" in co
assert "すべてのコースで | ウェアレンタル・ドリンク無料 | ウェア | フェイス | タオル | バスタオル | シューズ | ドリンク" in co
assert "無料トレーニング体験・ | 無料カウンセリング & ボディースキャン実施中" in co
out = {"brand": "gos", "list_url": B + "course/", "common": {"price_src": B + "course/", "plans": PL,
    "fee": {"text": "入会金 通常￥30,000→期間限定特別キャンペーンで￥0（税表記なし）。別途、契約事務手数料3,300円（税込）", "prices": [30000, 0],
            "memo": "入会金は税込・税別の表記なし", "fix": "通常￥30,000を主にし、「期間限定キャンペーンで￥0」と契約事務手数料3,300円（税込）を添える"},
    "trial": {"text": "無料トレーニング体験・無料カウンセリング & ボディースキャン", "prices": [0], "src": B + "course/"}, "trial_src": B + "course/",
    "payment": {"text": "クレジットカード（VISA、MASTER、JCB、AMEX、Diners、銀聯カード・最大24分割）、ペイペイ、LINEペイ、auペイ、アリペイ、メルペイ。店舗ページQ&A：提携銀行によるローン・現金の分割もあり",
                "kinds": ["クレジットカード", "分割・ローン", "PayPay", "LINE Pay", "au PAY", "Alipay", "メルペイ", "現金"], "src": B + "course/"}, "payment_src": B + "course/",
    "rental": {"text": "すべてのコースでウェアレンタル・ドリンク無料（ウェア・フェイスタオル・バスタオル・シューズ・ドリンク）。Q&A：ウェア・フェイスタオル・バスタオル・靴下・シューズを無料でレンタル",
               "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": B + "course/"}, "rental_src": B + "course/",
    "campaign": {"text": "期間限定 特別キャンペーン料金：コース料金￥48,000（税込¥52,800）割引き・入会金 通常￥30,000→￥0", "src": B + "course/", "until": None}},
    "stores": {}}
PG = {"yokohamahonkan": "motomachi", "shinagawa": "shinagawa", "nakameguro": "nakameguro", "ginza": "ginza"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/gos.json"), encoding="utf-8"))["stores"]):
    k = PG[p.split("/")[-1]]; s = rd(f"gos-gym_com_{k}_.html")
    m = re.search(r"ゴーズジム(\S+店)へのアクセス方法 \| 営業時間 \| (.+?) \| (?:(※[^|]+) \| )?住所 \| (.+?) \| 〒[\d\-]+ \| (.+?) \| ＜ 駐車場完備.+? \| アクセス \| (.+?) \| 電話番号", s)
    nm, hr, hn, lab, ad, ac = m.groups()
    acc = "／".join(x for x in ac.split(" | ") if "徒歩" in x)
    o = {"src": B + k + "/", "name": nm, "address": ad.replace(" | ", " "), "access": acc, "hours": hr + (f"（{hn}）" if hn else ""), "closed": None}
    if lab != nm: o["name_memo"] = f"店舗ページの住所欄の見出しは「{lab}」"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/gos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(PL))
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], o.get("name_memo", ""))
