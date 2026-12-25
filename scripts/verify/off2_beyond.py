#!/usr/bin/env python3
"""BEYOND 倉敷店（区分②・/gyms/beyond/kurashiki）の公式の値を書き写す（区分②やり直し・2026-12-25）。
書き方は off1_beyond.py（①・全店共通の料金）に合わせる：
・店名：店舗ページのパンくず／住所・アクセス・営業時間・定休日：店舗ページ「店舗情報」表
・料金：店舗ページ「詳細料金」（回数券・ライフプランニング・マンスリー）
・入会金・体験・レンタルウェア/タオル：店舗ページ「料金の目安」の 0円 表示
・支払い方法：/price/「お支払い方法について」＋カード会社の画像（①と同じ text・kinds）
・シューズ：料金ページ「靴の貸し出しは行なっておりません」と店舗ページ「レンタルシューズ」が食い違う → 店舗に要確認
・広告リンクの話は書かない（A8 提携終了。tomomi-2 決定）
使い方：python3 scripts/verify/off2_beyond.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://beyond-gym.com"; LIST = f"{B}/gym/"; PR = f"{B}/price/"
CHECKED = "2026-12-25"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/beyond_g2.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u):
    return " | ".join(l for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n") if l.strip())
def num(x): return int(x.replace(",", ""))

P = page(PR)
assert re.search(r"お支払い方法について \| 分割払いに対応しております。 \| BEYONDでは、クレジットカードを用いた分割払いをご利用いただけます。 \| お支払い回数は一括〜26回払い", P), "支払い方法の文が見つからない"
for w in ("※クレジットカード払いは、1ヶ月以内に回数を終えるコースに限りご利用いただけます。", "※月額制のコースの場合、分割払いはご利用いただけません。",
          "※靴の貸し出しは行なっておりません。必ずご持参ください。", "全コース入会金無料"):
    assert w in P, w
CARD_IMG = f"{B}/wp/wp-content/themes/beyond/assets/images/top/price_card.png"
PAYMENT = {"text": "クレジットカード（VISA・Mastercard・JCB・American Express・Diners Club）。クレジットカードを用いた分割払い（一括〜26回払い・当社指定の信販会社）に対応。"
                   "※クレジットカード払いは、1ヶ月以内に回数を終えるコースに限りご利用いただけます。※月額制のコースの場合、分割払いはご利用いただけません。",
           "kinds": ["クレジットカード", "分割・ローン"], "src": PR,
           "memo": f"カード会社名は画像から書き写し：{CARD_IMG}"}
PLIST = {}
for nm, ad in re.findall(r"BEYOND(\S+?店) \| 詳細情報 \| お問い合わせ \| (.+?) \| ", P): PLIST.setdefault(nm, ad)
SHOE_PRICE = "料金ページ（/price/）には「※靴の貸し出しは行なっておりません。必ずご持参ください。」とあり、店舗ページ（レンタルシューズあり）と公式の中で食い違う"

LH = open(os.path.join(SRC, "pages", fn(LIST) + ".html"), encoding="utf-8", errors="ignore").read()
listed = set(re.findall(r"https://beyond-gym\.com/gym/(gym-[^/\"#?]+)/", strip_hidden(LH)))
def akey2(x):
    import unicodedata
    x = unicodedata.normalize("NFKC", x); x = re.sub(r"〒?\s*\d{3}-?\d{4}", "", x)
    n = norm(x); m = re.search(r"(\d+(?:-\d+)*)", n)
    return m.group(1) if m else n

out = {"brand": "beyond", "checked": CHECKED, "list_url": LIST, "common": {}, "stores": {}}
for p, u in CFG["stores"].items():
    key = re.search(r"/gym/(gym-[^/]+)/", u).group(1)
    assert key in listed, (p, key)
    s = page(u)
    nm = re.search(r"\| BEYOND\s*(\S+?店[^|]*?) \| パーソナルジム \|", s).group(1).strip()
    m = re.search(r"店舗情報 \| 住所 \| (.+?) \| アクセス \| (.+?) \| TEL \|(?: (.*?) \|)? 営業時間 \| (.+?) \| 定休日 \| (.+?) \| ", s)
    addr, acc, tel, hrs, cl = m.groups()
    blk = re.search(r"詳細料金 \| (.+?)その他のプランもご用意", s).group(1)
    PL = []
    for n, c, pr in re.findall(r"(STANDARD 10|ACHIEVE 20|BEYOND 30) \| (\d+)回 \| ([\d,]+)円 \| （税込）", blk):
        PL.append({"label": f"回数券 {n} {c}回 {pr}円（税込・1回50分）", "count": int(c), "minutes": 50, "price": num(pr)})
    for n, c, mo, pr in re.findall(r"(ライフプランニング\d+) \| (\d+)回/(\d+ヶ月) \| ([\d,]+)円 \| （税込）", blk):
        PL.append({"label": f"{n}（{c}回/{mo}・パーソナル食事管理{mo}）{pr}円（税込・1回50分）", "count": int(c), "minutes": 50, "price": num(pr)})
    for n, c, pr in re.findall(r"(マンスリー\d+) \| (\d+)回/月 \| ([\d,]+)円 \| （税込）", blk):
        PL.append({"label": f"{n}（月{c}回）{pr}円（税込・回数券orライフプランニング終了後の継続コース）", "count": int(c), "minutes": 50, "price": num(pr)})
    assert len(PL) in (5, 8), (u, PL)
    assert "マンツーマン指導（50分）" in s and "料金の目安 | 入会金 | 0 | 円 | 体験 | 0 | 円 | レンタルウェア・タオル | 0 | 円" in s, u
    shoe = ("レンタルシューズもございます" in s) or bool(re.search(r"設備情報 \|((?:(?! \| BEYOND).)*?)レンタルシューズ", s))
    first = "初回のみ" in s
    r = {"src": u, "price_src": u, "trial_src": u, "name": nm, "address": addr, "access": acc.replace(" | ", "／"), "hours": hrs, "closed": cl,
         "plans": PL,
         "fee": {"text": "入会金0円（全コース入会金無料）", "prices": [0]},
         "trial": {"text": "体験0円（無料カウンセリング・体験トレーニング50分" + ("・初回のみ" if first else "") + "）", "prices": [0], "src": u},
         "payment": PAYMENT,
         "rental": {"text": "レンタルウェア・タオル0円" + ("。レンタルシューズあり（店舗に問い合わせ）※" + SHOE_PRICE if shoe else ""),
                    "items": {"ウェア": "無料", "タオル": "無料", "シューズ": "店舗に要確認"},
                    "fix": "レンタルを「ウェア:無料・タオル:無料・シューズ:店舗に要確認」にそろえる（シューズは公式の料金ページと店舗ページで食い違う）"}}
    if not (tel or "").strip(): r["tel_memo"] = "店舗ページの TEL 欄が空"
    if len(PL) == 5: r["price_memo"] = "この店の店舗ページにはマンスリープラン（継続コース）の表が無い"
    la = PLIST.get(nm)
    if la and akey2(la) != akey2(addr):
        r["address_memo"] = f"公式の中で住所が食い違う：店舗ページ「{addr}」／料金ページの店舗一覧「{la}」"
    out["stores"][p] = r
os.makedirs(os.path.join(ROOT, "docs/verify-2026/official2"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/beyond.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, v in out["stores"].items(): print(p, v["name"], v["address"], v["access"], v["hours"], v["closed"], len(v["plans"]), PLIST.get(v["name"]), v.get("address_memo", ""))
