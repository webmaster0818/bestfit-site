#!/usr/bin/env python3
"""BODIENCE（/gyms/bodience/*）の公式の値を書き写す（区分③やり直し）。
公式：www.bodience.com（Web検索・ドメイン確認で特定。店舗名・住所が当サイトと一致）。/store/（3店の住所・アクセス・営業時間・定休日・支払い方法）、/course/（料金）、/faq/
・料金は個別料金（加圧トレーニング・フリーウェイトトレーニング 各7,700円、バーチャル・コアはたまプラーザ店のみ7,700円）とおまとめコース（ポイント制）。税込・税別の表記なし、1回の時間の記載なし
・入会金・体験料金の記載なし。支払い方法は /store/ に記載。レンタルの記載なし（FAQに「全てサロンに用意」＝持ち物不要とあるのみ）
・センター南店の住所は公式で茅ヶ崎中央15-2 都筑大藤ビル1F（当サイトの48-11 ミオカステーロセンター南2Fは公式のどのページにも無い）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.bodience.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
st = rd("www_bodience_com_store_.html"); co = rd("www_bodience_com_course_.html"); fq = rd("www_bodience_com_faq_.html")
allp = " ".join(rd(f) for f in os.listdir(os.path.join(SRC, "pages")))
assert "48-11" not in allp and "ミオカステーロ" not in allp
assert "加圧トレーニング | 7,700円 | バーチャル・コア | ※こちらのメニューはたまプラーザ店のみとなります。 | 7,700円 | フリーウェイトトレーニング | 7,700円" in co
assert "1P = 1,100円 | 100P = 110,000円 | 60分コース1回プレゼント | 200P = 220,000円 | 60分コース2回プレゼント | 300P = 330,000円 | 60分コース3回プレゼント" in co
assert "全てサロンに用意しておりますので、手ぶらでお越しください。" in fq
NOTAX = "（税込・税別の表記なし）"
PL = [{"label": "加圧トレーニング 7,700円" + NOTAX, "count": 1, "minutes": None, "price": 7700, "memo": "個別料金。1回の時間の記載なし"},
      {"label": "フリーウェイトトレーニング 7,700円" + NOTAX, "count": 1, "minutes": None, "price": 7700, "memo": "個別料金。1回の時間の記載なし"}]
for pt, pr, g in (("100P", 110000, 1), ("200P", 220000, 2), ("300P", 330000, 3)):
    PL.append({"label": f"おまとめコース {pt} = {pr:,}円（60分コース{g}回プレゼント）" + NOTAX, "count": None, "minutes": None, "price": pr,
               "memo": "ポイント制（1P=1,100円分）のまとめ払い"})
VC = {"label": "バーチャル・コア 7,700円（たまプラーザ店のみ）" + NOTAX, "count": 1, "minutes": None, "price": 7700, "memo": "たまプラーザ店のみのメニュー"}
pay = re.search(r"お支払い方法 \| (現金、クレジットカード（Visa / Mastercard / JCB / American Express / Diners \| Club / Discover）など) \| (※その他のお支払い方法[^|]+)", st)
out = {"brand": "bodience", "list_url": B + "store/", "common": {"price_src": B + "course/", "plans": PL,
    "fee": None, "trial": None, "trial_src": B + "store/",
    "trial_memo": "「プログラム体験やジムの内覧（見学）は、こちらのお問い合わせフォームより承っております」とあるのみで体験料金の記載なし",
    "payment": {"text": pay.group(1).replace(" | ", " ") + "。" + pay.group(2).strip(), "kinds": ["現金", "クレジットカード"], "src": B + "store/"}, "payment_src": B + "store/",
    "rental": None, "rental_src": B + "faq/", "rental_memo": "レンタルの記載なし（FAQに「全てサロンに用意しておりますので、手ぶらでお越しください。」のみ）"},
    "stores": {}}
# /store/ の店舗ブロック（見出し「BODIENCE ○○店 | アクセス」から次の店まで）
blocks = {}
for m in re.finditer(r"(BODIENCE (?:α )?\S+店) \| (?:横浜市の[^|]+ \| ジムの内装[^|]+ \| )?アクセス \| (.+?)(?= \| BODIENCE (?:α )?\S+店 \| | \| TEL \| )", st):
    blocks[m.group(1)] = m.group(2)
MAP = {"/gyms/bodience/yokohama": "BODIENCE センター南店", "/gyms/bodience/tamapura": "BODIENCE たまプラーザ店", "/gyms/bodience/aoba": "BODIENCE α 青葉台店"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/bodience.json"), encoding="utf-8"))["stores"]):
    nm = MAP[p]; s = blocks[nm]
    m = re.match(r"〒([\d\-]+) \| (.+?) \| 【公共交通機関をご利用の方へ】 \| (.+?) \| Google \|? ?MAPで見る \| 営業時間・定休日 \| 営業時間： \| (.+?) \| 定休日： \| ([^|]+)", s)
    zp, addr, acc, hrs, cl = m.groups()
    o = {"src": B + "store/", "name": nm, "address": addr, "access": acc.replace(" | ", " "), "hours": hrs.replace(" | ", " "), "closed": cl.strip()}
    o["hours_memo"] = "店舗欄は「日曜日」、全ページ共通の営業時間欄は「日曜日・祝日 9:00～19:00（最終受付 18:00）」"
    if nm == "BODIENCE α 青葉台店": o["name_memo"] = "公式の店名は「BODIENCE α 青葉台店」（フッターの店舗欄は「青葉台店」）"
    if nm == "BODIENCE センター南店":
        o["address_memo"] = "公式（/store/・全ページ共通フッター）は〒224-0032 茅ヶ崎中央15-2 都筑大藤ビル1F（フッターは「茅ケ崎中央」表記）。当サイトの茅ヶ崎中央48-11 ミオカステーロセンター南2Fは公式の保存ページのどこにも無い（移転の告知も見当たらない）"
        o["access_memo"] = "公式は「市営地下鉄 センター南駅1番出口より徒歩7分」（当サイトは徒歩2分）"
    if nm == "BODIENCE たまプラーザ店":
        o["plans"] = PL + [VC]
        o["address_memo"] = "公式の中で郵便番号が食い違う：/store/ の店舗欄は〒227-0003、全ページ共通フッターは〒225-0003（番地・建物名は同じ 新石川3-15-27 フロースたまプラーザ1F）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/bodience.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
