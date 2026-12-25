#!/usr/bin/env python3
"""LAMUA ラムア（/gyms/lamua/*）の公式の値を書き写す（区分③やり直し）。
公式：lamua-fit.com/<店>/（店舗ごとの1ページ：料金・支払い・アクセス・店舗情報・店舗一覧）
・料金は店舗ページの「〇〇店の料金」：セミパーソナル（月4回¥11,880・月8回¥19,800・月10回¥22,000）、マンツーマン（月4回¥15,840・月8回¥31,680・月10回¥35,200）、入会金（初回のみ）¥11,000、すべて税込
・チケット1枚で30分予約（60分は2枚）。無料体験。支払い：クレジットカード・銀行口座振替（VISA・MasterCard・JCB・American Express・Diners Club・Discover）
・定休日は上通店のみ「不定休」の記載。ほかの3店は記載なし
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://lamua-fit.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
PG = {"kasugahara": "kasuga", "kamitori": "kamitori", "hikarinomori": "hikarinomori", "takamiya": "takamiya"}
out = {"brand": "lamua", "list_url": B, "common": {
    "trial": {"text": "無料体験", "prices": [0]},
    "payment": {"text": "クレジットカード・銀行口座振替（VISA・MasterCard・JCB・American Express・Diners Club・Discover）", "kinds": ["クレジットカード", "口座振替"]},
    "rental": None}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/lamua.json"), encoding="utf-8"))["stores"]):
    k = PG[p.split("/")[-1]]; s = rd(f"lamua-fit_com_{k}_.html"); u = B + k + "/"
    pr = re.search(r"\| ((?:福岡|熊本)?\s?\S+店)の料金 \| (.+?) \| PAYMENT \| お支払い方法 \| (.+?) \| ご不明点は", s)
    seg, pay = pr.group(2), pr.group(3)
    assert "※表示価格はすべて税込です。" in seg and "チケット1枚で | 30分予約" in s and "30分も、60分も | 選べます | 短時間 | 30分集中 | 1枚 | しっかり | 60分じっくり | 2枚" in s
    assert pay == "クレジットカード・銀行口座振替がご利用いただけます。 | VISA | MasterCard | JCB | American Express | Diners Club | Discover", pay
    semi, mtm = seg.split("完全個別で丁寧にサポート・月額制")
    mx = re.search(r"女性限定／(最大\d名まで)", semi).group(1)
    PL = []
    for kind, part, nre in (("セミパーソナル", semi, "セミ"), ("マンツーマン", mtm, None)):
        for c, yen in re.findall(r"月(\d+)回プラン \| [^|]+ \| ¥([\d,]+) \| （税込）", part):
            q = {"label": f"{kind}（{mx}）月{c}回プラン ¥{yen}（税込・月額制・チケット1枚30分）" if kind == "セミパーソナル" else f"マンツーマン 月{c}回プラン ¥{yen}（税込・月額制・チケット1枚30分）",
                 "count": int(c), "minutes": 30, "price": int(yen.replace(",", ""))}
            if nre: q["name_re"] = nre
            PL.append(q)
    assert len(PL) == 6, PL
    fee = re.search(r"入会金 \| 初回のみ \| ¥([\d,]+) \| （税込）", seg).group(1)
    o = {"src": u, "price_src": u, "trial_src": u, "plans": PL, "fee": {"text": f"入会金（初回のみ）¥{fee}（税込）", "prices": [int(fee.replace(",", ""))]}}
    o["trial"] = {"text": "無料体験", "prices": [0], "src": u}; o["payment"] = {"text": out["common"]["payment"]["text"], "kinds": ["クレジットカード", "口座振替"], "src": u}
    if k == "kamitori":
        m = re.search(r"\| LAMUA (\S+店) \| .+? \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 無料体験", s)
        nm, ac, hr, cl = m.groups()
        assert "持ち物 | 初回体験は手ぶらでOK | レンタルウェア無料・シューズ不要" in s
        o["rental"] = {"text": "初回体験は手ぶらでOK・レンタルウェア無料・シューズ不要", "items": {"ウェア": "無料"}, "src": u}
        o["name_memo"] = "店舗ページのQ&Aでは「上通り店」の表記もある"
    else:
        m = re.search(r"アクセス・店舗情報 \| \S+?の営業時間・アクセス情報です。 \| (?:福岡|熊本) (\S+店) \| (.+?) \| 営業時間 \| (.+?) \| 駐車場", s)
        nm, ac, hr = m.groups(); cl = None
        assert "動きやすい服装・タオルをご用意ください。 | 室内シューズ不要・体験時のお水は無料です。" in s
        o["rental_memo"] = "レンタルの記載なし（無料体験の案内に「動きやすい服装・タオルをご用意ください」「室内シューズ不要」）"
    ad = re.search(r"\| 住所 \| (.+?) \| (.+?) \| Google Mapで場所を見る", s)
    o.update({"name": nm, "address": ad.group(1) + " " + ad.group(2), "access": re.sub(r"(?<=分)・", "／", ac), "hours": hr, "closed": cl})
    o["campaign"] = None
    out["stores"][p] = o
LIST = re.findall(r"\| (\S+店)(?= \|)", s[s.find("店舗一覧 | OUR STUDIOS"):s.find("公式Instagram")])
out["common"]["list_memo"] = "公式の店舗一覧（店舗ページ下部 OUR STUDIOS）：" + "・".join(LIST)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lamua.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(LIST)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", o["fee"]["text"], [q["price"] for q in o["plans"]])
