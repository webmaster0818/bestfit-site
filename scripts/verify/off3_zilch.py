#!/usr/bin/env python3
"""パーソナルジムZilch（/gyms/zilch/*）の公式の値を書き写す（区分③やり直し）。
公式：zilch-ebina.com（Web検索で特定。海老名・中央林間・上野の住所が当サイトと一致）。/store/<店>/（営業時間・定休日・最寄駅・住所・設備・支払い）、/price/（料金・税抜と税込の併記）、トップ（体験費用・支払い方法）、/law（特商法：支払い方法）
・料金：月額会員コース（月4回/8回・50分、ペア）、ビューティーボディメンテナンスコース BBM16〜32（60分）、トータルボディチェンジコース TBC16〜32（70分）。税込を採る。オプション（栄養士食事指導・ファスティング）は除外
・入会金の記載なし。体験：トップに「トレーニング体験：通常5,500円 → 無料 / 1回（期間限定）」
・定休日は店舗ページ（海老名・中央林間「不定休」、上野「定休日なし」）とトップの店舗欄（3店とも「年中無休」）で食い違う。店舗ページの値を採り memo に両方
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://zilch-ebina.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
pr = rd("zilch-ebina_com_price_.html"); tp = rd("zilch-ebina_com_.html"); lw = rd("zilch-ebina_com_law.html"); fq = rd("zilch-ebina_com_faq_.html")
def num(x): return int(x.replace(",", ""))
PL = []
for lab, c, mi, ex, inc in re.findall(r"(ペア料金 )?月(\d)回(?: \| | ?)（(\d+)分） \| ([\d,]+)円（税抜） \| ([\d,]+)円（税込）", pr):
    PL.append({"label": f"月額会員コース {lab or ''}月{c}回（{mi}分）{inc}円（税込）" + ("・2人分" if lab else ""), "count": int(c), "minutes": int(mi), "price": num(inc)})
for code, c, per, ex, inc in re.findall(r"(BBM|TBC)\d+  (\d+)回( / \d+ヶ月)? \| ([\d,]+)円（税抜） \| ([\d,]+)円（税込）", pr):
    nm = "ビューティーボディメンテナンスコース" if code == "BBM" else "トータルボディチェンジコース"
    PL.append({"label": f"{nm} {code}{c} {c}回{per.replace(' / ', '/') if per else ''}（{60 if code == 'BBM' else 70}分）{inc}円（税込）", "count": int(c), "minutes": 60 if code == "BBM" else 70, "price": num(inc)})
assert len(PL) == 10, PL
assert "※最低3ヶ月契約" in pr and "【特典】＋30,000円(税抜)でペア利用が可能です。" in pr
tr = re.search(r"トレーニング体験：(通常5,500円 → 無料 / 1回（期間限定）)", tp).group(1)
pt = re.search(r"お支払い方法について \| (銀行振込) \| (※お振込み口座は各店舗にてご案内いたします。) \| (クレジットカード) \| (キャッシュレス決済) \| ([^|]+) \| (分割払い) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", tp).groups()
lpay = re.search(r"支払い方法 \| ・(現金) \| ・(クレジットカード決済) \| ・(銀行振込) \| 支払い時期", lw).groups()
assert "最大12回無利息の分割支払いが可能です。 | ※各店舗毎月2名まで。" in fq
out = {"brand": "zilch", "list_url": B + "store/", "common": {"price_src": B + "price/", "plans": PL,
    "plans_memo": "月額会員コースは最低3ヶ月契約（トップは「最低2ヶ月契約」と表記・食い違い）。BBM・TBCは＋30,000円(税抜)でペア利用可",
    "fee": None, "fee_memo": "入会金の記載なし",
    "trial": {"text": "カウンセリング：無料。トレーニング体験：" + tr, "prices": [5500, 0], "src": B}, "trial_src": B,
    "payment": {"text": f"{pt[0]}（{pt[1]}）・{pt[2]}・{pt[3]}（{pt[4]}）・{pt[5]}（{pt[6]}／{pt[7]}／{pt[8]}）。特商法表記：{'・'.join(lpay)}。FAQ：最大12回無利息の分割支払いが可能（各店舗毎月2名まで）",
                "kinds": ["銀行振込", "クレジットカード", "現金", "PayPay", "QUICPay", "LINEPay", "auPay", "楽天Pay", "交通系IC", "分割・ローン"], "src": B},
    "payment_src": B,
    "campaign": {"text": "期間限定・無料体験キャンペーン（先着10名様限定）：トレーニング体験 通常5,500円→無料", "src": B, "until": None}},
    "stores": {}}
TOPCL = {}
for k, pat in (("ebina", r"海老名店 \| 小田急線／相鉄線[^|]+ \| [^|]+ \| [^|]+ \| [\d\-]+ \| 営業時間 \| [^|]+ \| 早朝 \| [^|]+ \| 定休日 \| ([^|]+)"),
               ("chuuorinkan", r"中央林間店 \| 小田急線／田園都市線[^|]+ \| [^|]+ \| [^|]+ \| [\d\-]+ \| 営業時間 \| [^|]+ \| 定休日 \| ([^|]+)"),
               ("ueno", r"上野店 \| 銀座線[^|]+ \| [^|]+ \| 住所 \| [^|]+ \| [^|]+ \| 営業時間 \| [^|]+ \| 早朝 \| [^|]+ \| 定休日 \| ([^|]+)")):
    TOPCL[k] = re.search(pat, tp).group(1).strip()
MAP = {"/gyms/zilch/ebina": "ebina", "/gyms/zilch/chuourinkan": "chuuorinkan", "/gyms/zilch/ueno": "ueno"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/zilch.json"), encoding="utf-8"))["stores"]):
    k = MAP[p]; s = rd(f"zilch-ebina_com_store_{k}_.html")
    m = re.search(r"店舗情報・アクセス \| (\S+店) \| OPEN \| ([^|]+) \| CLOSE \| ([^|]+) \| (?:早朝 \| ([^|]+) \| )?(.+?) \| (?:046-244-3559|稲荷町駅からの行き方)", s)
    nm, op, cl, early, rest = m.groups()
    parts = rest.split(" | ")
    if k == "ueno": addr, acc = parts[0], parts[1]
    else: acc, addr = parts[0], parts[1]
    hrs = op + (f"／早朝 {early}" if early else "")
    o = {"src": B + f"store/{k}/", "name": nm, "address": addr, "access": re.sub(r"\s+", " ", acc), "hours": hrs, "closed": cl,
         "closed_memo": f"店舗ページは「{cl}」、トップの店舗欄は「{TOPCL[k]}」（公式の中で食い違い）"}
    tpl = tp[tp.find({"ebina": "Zilch海老名店の設備・サービス", "chuuorinkan": "Zilch中央林間店の設備・サービス"}.get(k, "@@")):][:300] if k != "ueno" else ""
    TBC = "トータルボディチェンジコースは「レンタルウェアとレンタルシューズ無料」（料金ページ）。ほかは料金の記載なし"
    if k == "ueno":
        assert "| 水素水 | レンタルウェア | レンタルシューズ | レンタルタオル |" in s
        rt, rsrc = "店舗ページの設備欄：レンタルウェア・レンタルシューズ・レンタルタオル。" + TBC, B + "store/ueno/"
    else:
        assert "| タオル | レンタルウエア | レンタルシューズ |" in tpl
        rt, rsrc = "トップの店舗欄の設備：タオル・レンタルウエア・レンタルシューズ。" + TBC, B
        if k == "chuuorinkan":
            assert "レンタルウェア、レンタルシューズがございますので、手ぶらでお越しいただいて問題ございません。" in s
            rt = rt.replace("。トータル", "。店舗ページFAQ「レンタルウェア、レンタルシューズがございますので、手ぶらでお越しいただいて問題ございません。」。トータル")
    o["rental"] = {"text": rt, "items": {"ウェア": "あり", "シューズ": "あり", "タオル": "あり"}, "src": rsrc}
    if k == "ueno":
        o["plans_memo"] = "上野店の店舗ページの料金欄は月額会員コースが月4回・ペア月4回のみ（月8回の記載なし）。料金ページ（全店共通）の表を採った"
        o["access_memo"] = "公式は「徒歩の方：稲荷町駅より5分・上野駅・浅草駅より8分」"
    out["stores"][p] = o
out["common"]["plans_note"] = "月額会員コースの最低契約期間は店舗にご確認ください（公式の中で「最低3ヶ月」と「最低2ヶ月」の表記がある）"  # tomomi-2 1585978165166211174
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/zilch.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"], "|", o["closed_memo"], "|", o["rental"])
