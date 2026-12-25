#!/usr/bin/env python3
"""BEYOND（区分①広告リンクあり・179店）の公式の値を書き写す（区分①やり直し・2026-12-25）。
③の掛川店は official3/beyond_g3.json（照合済み）で、ここには入れない。
公式：beyond-gym.com（店舗ページ /gym/gym-<店>/ に店舗情報・料金表・入会金・体験・レンタル・分割払いが載る。
      料金ページ /price/ に支払い方法・カード会社の画像・全店共通の料金の説明）
・店名：店舗ページのパンくず「BEYOND <店名> | パーソナルジム」
・住所／アクセス／TEL／営業時間／定休日：店舗ページの「店舗情報」表（アクセスの行は「／」でつなぐ）
・料金：店舗ページの「詳細料金」（回数券・ライフプランニング・マンスリー）。店ごとに書き写す（マンスリーの無い店がある）
・入会金・体験・レンタルウェア/タオル：店舗ページ「料金の目安」の 0円 表示
・支払い方法：/price/「お支払い方法について」の文字＋カード会社の画像（目で読んで書き写し）
・公式の店舗一覧（/gym/）に無い店は status "closed"
使い方：python3 scripts/verify/off1_beyond.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://beyond-gym.com"; LIST = f"{B}/gym/"; PR = f"{B}/price/"
CHECKED = "2026-12-25"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/beyond_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u):
    return " | ".join(l for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n") if l.strip())
def num(x): return int(x.replace(",", ""))

# ---- 料金ページ（支払い方法・公式内の店舗一覧の住所）
P = page(PR)
pay_m = re.search(r"お支払い方法について \| 分割払いに対応しております。 \| (BEYONDでは、クレジットカードを用いた分割払いをご利用いただけます。) \| (お支払い回数は一括〜26回払いと幅広くお選びいいただけるため、計画的にご入会いただけます。)", P)
assert pay_m, "支払い方法の文が見つからない"
for w in ("※クレジットカード払いは、1ヶ月以内に回数を終えるコースに限りご利用いただけます。", "※月額制のコースの場合、分割払いはご利用いただけません。",
          "北海道の店舗のみ | 一部料金形態が異なります。", "※靴の貸し出しは行なっておりません。必ずご持参ください。", "全コース入会金無料"):
    assert w in P, w
CARD_IMG = f"{B}/wp/wp-content/themes/beyond/assets/images/top/price_card.png"
PAYMENT = {"text": "クレジットカード（VISA・Mastercard・JCB・American Express・Diners Club）。クレジットカードを用いた分割払い（一括〜26回払い・当社指定の信販会社）に対応。"
                   "※クレジットカード払いは、1ヶ月以内に回数を終えるコースに限りご利用いただけます。※月額制のコースの場合、分割払いはご利用いただけません。",
           "kinds": ["クレジットカード", "分割・ローン"], "src": PR,
           "memo": f"カード会社名は画像から書き写し：{CARD_IMG}"}
# 料金ページ下部の店舗一覧（「BEYOND<店名> | 詳細情報 | お問い合わせ | <住所> | …」）
PLIST = {}
for nm, ad in re.findall(r"BEYOND(\S+?店) \| 詳細情報 \| お問い合わせ \| (.+?) \| ", P): PLIST.setdefault(nm, ad)
SHOE_PRICE = "料金ページ（/price/）には「※靴の貸し出しは行なっておりません。必ずご持参ください。」とあり、店舗ページ（レンタルシューズあり）と公式の中で食い違う"
HOKKAIDO = "公式の料金ページに「北海道の店舗のみ一部料金形態が異なります」とあるが、北海道の料金詳細ページ（/price/price-sapporo/）は404で読めない。店舗ページの料金表を書き写した"

# ---- 店舗一覧（画面に出る店名とリンク）
LH = open(os.path.join(SRC, "pages", fn(LIST) + ".html"), encoding="utf-8", errors="ignore").read()
listed = set(re.findall(r"https://beyond-gym\.com/gym/(gym-[^/\"#?]+)/", strip_hidden(LH)))

def akey2(x):
    import unicodedata
    x = unicodedata.normalize("NFKC", x); x = re.sub(r"〒?\s*\d{3}-?\d{4}", "", x)
    for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目")
    n = norm(x); m = re.search(r"(\d+(?:-\d+)*)", n)
    return m.group(1) if m else n

out = {"brand": "beyond", "checked": CHECKED, "list_url": LIST, "common": {}, "stores": {}}
S = stores()
NOTES = {
 "/gyms/beyond/omotesando": {"address_memo": "tomomi-2 確認の「渋谷2丁目10-9 210野村ビル B1F」と店舗ページの表記が同じ（210 は部屋番号ではなくビル名「210野村ビル」）"},
 "/gyms/beyond/kawaguchi": {"name_mismatch": True, "name_memo": "公式の店名は「川口店」（東口の表記なし）。住所は当サイトの川口東口店と同じ本町4-1-4 川口イーストビル2階"},
 "/gyms/beyond/wako": {"name_memo": "公式の店名は「和光市店」"},
}
CLOSED = {
 "/gyms/beyond/kakuozan": ("公式の店舗一覧（/gym/ 愛知）：名古屋栄店・名古屋駅前店・金山店・豊橋店・岡崎店・春日井店・刈谷店・豊田店（覚王山の店舗なし）",
                           "公式の店舗一覧に覚王山の店舗が無い。/gym/gym-kakuozan/ は404。閉店の告知はお知らせ（/news/）に見当たらない"),
 "/gyms/beyond/kawaguchinishi": ("公式の店舗一覧（/gym/ 埼玉）の川口の店舗は「川口店」（本町4-1-4 川口イーストビル2階＝当サイトの川口東口店の住所）のみ",
                                 "公式の店舗一覧に川口西口店（川口4丁目5-9）が無い。閉店の告知はお知らせ（/news/）に見当たらない"),
 "/gyms/beyond/tokorozawa": ("公式の店舗一覧（/gym/ 埼玉）の所沢の店舗は「所沢店」（埼玉県所沢市くすのき台1-2-1 エーワンビル4階）のみ",
                             "公式の店舗一覧に所沢プロペ通り店（日吉町10-18）が無い。公式の所沢店は住所が違う（くすのき台1-2-1）。閉店の告知はお知らせ（/news/）に見当たらない"),
 "/gyms/beyond/tokorozawaaki": ("公式の店舗一覧（/gym/ 東京）：…国分寺店・聖蹟桜ヶ丘店・多摩センター店（所沢秋津店なし）。埼玉の「所沢店」はくすのき台1-2-1 エーワンビル4階",
                                "公式の店舗一覧に所沢秋津店（東村山市秋津町）が無い。旧店舗ページのURL /gym/gym-tokorozawa/ は今は「所沢店（くすのき台）」の店舗ページになっており、移転の可能性もある（公式に移転の告知は見当たらない）"),
}
for p, u in CFG["stores"].items():
    if u is None:
        ev, memo = CLOSED[p]
        out["stores"][p] = {"status": "closed", "src": LIST, "evidence": ev, "memo": memo}
        continue
    key = re.search(r"/gym/(gym-[^/]+)/", u).group(1)
    assert key in listed, (p, key)  # 画面に出る店舗一覧にリンクがある店だけ
    out["stores"][p] = {"_u": u}
for p in list(out["stores"]):
    o = out["stores"][p]
    if "_u" not in o: continue
    u = o["_u"]; s = page(u)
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
    if "北海道" in addr:
        for q in PL: q["memo"] = HOKKAIDO
    shoe = ("レンタルシューズもございます" in s) or bool(re.search(r"設備情報 \|((?:(?! \| BEYOND).)*?)レンタルシューズ", s))
    first = "初回のみ" in s
    r = {"src": u, "price_src": u, "trial_src": u, "name": nm, "address": addr, "access": acc.replace(" | ", "／"), "hours": hrs, "closed": cl,
         "plans": PL,
         "fee": {"text": "入会金0円（全コース入会金無料）", "prices": [0]},
         "trial": {"text": "体験0円（無料カウンセリング・体験トレーニング50分" + ("・初回のみ" if first else "") + "）", "prices": [0], "src": u},
         "payment": PAYMENT,
         "rental": {"text": "レンタルウェア・タオル0円" + ("。レンタルシューズあり（店舗に問い合わせ）※" + SHOE_PRICE if shoe else ""), "items": {"ウェア": "無料", "タオル": "無料"}}}
    if not (tel or "").strip(): r["tel_memo"] = "店舗ページの TEL 欄が空"
    if len(PL) == 5: r["price_memo"] = "この店の店舗ページにはマンスリープラン（継続コース）の表が無い"
    la = PLIST.get(nm)
    if la and akey2(la) != akey2(addr):
        r["address_memo"] = f"公式の中で住所が食い違う：店舗ページ「{addr}」／料金ページの店舗一覧「{la}」"
    r.update(NOTES.get(p, {}))
    out["stores"][p] = r
# 北海道6店：料金ページに「北海道の店舗のみ一部料金形態が異なります」とあるがリンク先 /price/price-sapporo/ は 404、店舗ページは全国共通の料金表 → 公式の中で食い違うので決めない（saburo-2 2026-12-25）
for _k in ("hakodate", "maruyama", "oodouri", "sapporo", "sapporoekimae", "toyohira"):
    _o = out["stores"].get(f"/gyms/beyond/{_k}")
    if _o and _o.get("status", "ok") == "ok":
        _o["plans_ask"] = "料金が公式の中で食い違う：料金ページは「北海道の店舗のみ一部料金形態が異なります」（リンク先 /price/price-sapporo/ は 404）、店舗ページは全国共通の料金表。料金欄は空にし店舗ページへ案内（tomomi-2 1585970217631227985）"
# シューズ：料金ページ「靴の貸し出しは行なっておりません」と店舗ページ「レンタルシューズあり」が食い違う → 店舗に要確認にそろえる（tomomi-2 1585970217631227985）
for _o in [out["common"]] + list(out["stores"].values()):
    if _o.get("rental"):
        _o["rental"]["items"]["シューズ"] = "店舗に要確認"
        _o["rental"]["fix"] = "レンタルを「ウェア:無料・タオル:無料・シューズ:店舗に要確認」にそろえる（シューズは公式の料金ページと店舗ページで食い違う）"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/beyond.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out["stores"]), Counter(v.get("status", "ok") for v in out["stores"].values()))
for p, v in out["stores"].items():
    if v.get("address_memo") or v.get("price_memo") or v.get("tel_memo"): print(p, v.get("address_memo", ""), v.get("price_memo", ""), v.get("tel_memo", ""))
