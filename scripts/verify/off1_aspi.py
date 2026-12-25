#!/usr/bin/env python3
"""ASPI（/gyms/aspi/*）の公式の値を書き写す（区分①やり直し）。
公式：aspirest.com。店舗ページ /access/<都道府県>/<店>/ に 店名・住所・最寄駅・営業時間・料金（シェイプアップ3プラン・マンスリー月2〜24回・入会金）・よくある質問（支払い）。
店舗一覧：/access/（全店の店名のみ。住所は店舗ページだけ）。料金の詳細：/course（シェイプアップ）・/course_monthly（マンスリー）・/trial（無料体験）・/plan（料金一覧）。
・店舗ページの料金は全45ページで同じ（2026-12-25 確認）→ 店舗ページの値を店ごとに書き写す（全店同じになる）
・公式の中の食い違い（どちらかに決めない → memo に両方・hold）
  ① マンスリーの金額：店舗ページ・/course_monthly は 月2回8,840円・月4回17,680円・月8回32,960円、/plan は 7,600円・15,200円・28,000円
  ② シェイプアップの1回の時間：/course の上段は「全7回(60分)」、同じページの料金表と /plan は「1回50分 / 全7回」（店舗ページは回数のみ）
・関内店・上野店・六本木店は公式の店舗一覧に無い（関内馬車道店・上野御徒町店は別住所。/access/tokyo/roppongi/ は南青山店へ転送）→ status closed
使い方：python3 scripts/verify/off1_aspi.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; B = "https://aspirest.com/"; LIST = B + "access/"
C1, C2, TR, PL = B + "course/", B + "course_monthly/", B + "trial/", B + "plan/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/aspi_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def num(x): return int(x.replace(",", ""))
def seg(L, a, b):
    i = L.index(a); j = L.index(b, i); return L[i + 1:j]

# --- 料金の詳細ページ（食い違いの確認用） ---
LC1, LC2, LPL = lines(C1), lines(C2), lines(PL)
c1_min = sorted(set(re.findall(r"全\d+回\((\d+)分\)", "\n".join(LC1))) | set(re.findall(r"1回(\d+)分 / 全\d+回", "\n".join(LC1))))
c2 = {int(n): num(LC2[i + 4]) for i, l in enumerate(LC2) for n in re.findall(r"^1回30分 / 月(\d+)回$", l) if LC2[i + 3] == "月額制"}
pl = {int(n): num(LPL[i + 4]) for i, l in enumerate(LPL) for n in re.findall(r"^1回30分 / 月(\d+)回$", l) if LPL[i + 3] == "月額"}
CONF = []
d = {n: (c2.get(n), pl[n]) for n in pl if c2.get(n) != pl[n]}
if d:
    CONF.append("マンスリーの金額が公式の中で食い違う：店舗ページ・/course_monthly は " + "・".join(f"月{n}回{a:,}円" for n, (a, b) in sorted(d.items()) if a) +
                "、料金一覧 /plan は " + "・".join(f"月{n}回{b:,}円" for n, (a, b) in sorted(d.items())) + "（どちらが正しいかは決めていない）")
if len(c1_min) > 1:
    CONF.append("シェイプアップの1回の時間が公式の中で食い違う：/course の上段は「全7回(60分)」、同じページの料金表と /plan は「1回50分 / 全7回」（店舗ページは回数のみ。分数は入れていない）")

# --- 店舗一覧（店名のみ） ---
LL = lines(LIST)
a = LL.index("店舗情報 & アクセス"); b = LL.index("東京", a)
names = []
for l in LL[b:b + 120]:
    if l in ("ASPIについて",) or "のパーソナル" in l: break
    names.append(l)

def store(u):
    L = lines(u); o = {"src": u, "price_src": u, "trial_src": TR}
    i = L.index("住所")
    o["name"] = L[i - 1].replace("パーソナルジムASPI", "").strip()
    ad = L[i + 1]
    if re.fullmatch(r"〒[\d\-−ー‐]+", ad): ad = L[i + 2]
    o["address"] = re.sub(r"\s+", " ", re.sub(r"^〒[\d\-−ー‐]+\s*", "", ad)).strip()
    o["access"] = "／".join(seg(L, "最寄駅", "営業時間"))
    o["hours"] = " / ".join(seg(L, "営業時間", "電話番号"))
    o["closed"] = None  # 店舗ページに定休日の記載なし
    pr = L[L.index("Price"):L.index("Compare")]
    s = " | ".join(pr)
    plans = []
    for lab, cnt, day, p in re.findall(r"(シェイプアップ30プラン|シェイプアップ60プラン|パーフェクトプラン) \| トレーニング：(\d+)回 \| 食事アドバイス：(\d+)日 \|(?: 約\d+万円 \| お得！ \|)? ([\d,]+) \| 円\(税込\)", s):
        plans.append({"label": f"シェイプアップ・プラン {lab}（トレーニング{cnt}回・食事アドバイス{day}日）{p}円（税込）", "count": int(cnt), "minutes": None, "price": num(p)})
    for n, p in re.findall(r"\| 月(\d+)回 \| ([\d,]+) \| 円", s):
        n = int(n)
        q = {"label": f"マンスリー・プラン 月{n}回 {p}円（税込・月額）", "count": n, "minutes": 30 if n in c2 else None, "price": num(p)}
        if n in c2: q["memo"] = f"1回30分は /course_monthly の記載（1回30分 / 月{n}回、または1回60分 / 月{n // 2}回）"
        else: q["memo"] = "1回の時間は店舗ページ・/course_monthly に記載なし（/course_monthly に無い回数）"
        q["src"] = u
        plans.append(q)
    o["plans"] = plans
    ok_fee = "入会金 | 55,000 | 円 | (税込) | 当日入会で | 0 | 円!!" in s and "当日 月8回以上の入会で | 0 | 円!! | ※〜月6回の当日入会は入会金80%OFF特典あり" in s
    o["fee"] = {"text": "入会金 55,000円（税込）。シェイプアップ：当日入会で0円／マンスリー：当日 月8回以上の入会で0円、〜月6回の当日入会は入会金80%OFF特典あり（/course_monthly：無料体験当日にご入会された場合11,000円、さらに月8回コース以上のご入会で無料）。アスピのプランがはじめての方のみ必要",
                "prices": [55000, 11000, 0]} if ok_fee else None
    if not ok_fee: o["fee_memo"] = "店舗ページの入会金の表記が他店と違う（要確認）"
    o["trial"] = {"text": "無料体験プラン：アスピのご利用がはじめての方に向けて「無料体験トレーニング」をご用意（内容：カウンセリング/姿勢分析/体組成分析/トレーニング...etc・所要時間90分）。アスピのご利用がはじめての方限定", "prices": [0], "src": TR}
    fq = [L[k + 2] for k, l in enumerate(L) if l == "お支払いはどんな方法がありますか？"]
    o["payment"] = {"text": "店舗ページ：" + (fq[0] if fq else "（記載なし）") + "／シェイプアップ（/course）：各種クレジットカード・一括払いに限り現金・3~60回の分割（弊社指定の信販会社による審査）／マンスリー（/course_monthly）：各種クレジットカード・銀行口座振替",
                    "kinds": ["クレジットカード", "口座振替", "現金", "分割・ローン"], "src": u + " ／ " + C1 + " ／ " + C2}
    o["rental"] = {"text": "レンタルウェア・レンタルシューズ（店舗ページ・/course のシェイプアップに含まれるサービス。/plan は「レンタルシューズ（無料）」「レンタルウエア(無料)」）。マンスリーはレンタルシューズのみ記載。無料体験は動きやすい服装（無料レンタル有）・室内用シューズ（レンタル有）",
                   "items": {"ウェア": "無料", "シューズ": "無料"}, "src": u + " ／ " + C1 + " ／ " + PL}
    if CONF:
        o["plans_memo"] = "　".join(CONF)
        o["hold"] = "公式の中で料金の値が食い違う（" + "／".join(c.split("：")[0] for c in CONF) + "）"
        for q in plans:
            if q["label"].startswith("マンスリー") and q["count"] in pl and pl[q["count"]] != q["price"]:
                q["memo"] = (q.get("memo", "") + f"　⚠料金一覧 /plan は月{q['count']}回{pl[q['count']]:,}円（公式の中で食い違う）").strip()
            if q["label"].startswith("シェイプアップ") and len(c1_min) > 1:
                q["memo"] = "1回の時間は /course の上段「60分」と料金表「1回50分」で食い違うため入れていない"
    return o

S = {k: v for k, v in stores().items() if k.startswith("/gyms/aspi/")}
ALLADDR = {}
for u_ in sorted(set(re.findall(r"https://aspirest\.com/access/[a-z_-]+/[a-z0-9_-]+/", open(os.path.join(SRC, "pages", fn(LIST) + ".html"), encoding="utf-8").read()))):
    try: o_ = store(u_); ALLADDR[o_["name"]] = o_["address"]
    except Exception: pass
out = {"brand": "aspi", "checked": "2026-12-25", "list_url": LIST, "common": {}, "stores": {}}
NOTE = {
    "kannai": ("関内馬車道", "公式の店舗一覧に「関内」の店は無く「関内馬車道」のみ。関内馬車道店の店舗ページ（/access/kanagawa/kannai/）の住所は「{a}」で、当サイトの関内店の住所（扇町3-8-6）と違う。移転か別店舗かは公式から判断できない"),
    "ueno": ("上野御徒町", "公式の店舗一覧に「上野」の店は無く「上野御徒町」のみ。上野御徒町店の店舗ページ（/access/tokyo/ueno/）の住所は「{a}」で、当サイトの上野店の住所（上野6丁目7-16）と違う。移転か別店舗かは公式から判断できない"),
    "roppongi": ("南青山", "公式の店舗一覧に「六本木」の店は無い。/access/tokyo/roppongi/ は南青山店のページ（/access/tokyo/minami-aoyama/）へ転送される（2026-12-25 curl で301を確認）。移転か閉店かは公式から判断できない"),
}
for p, u in sorted(CFG["stores"].items()):
    slug = p.split("/")[-1]
    if slug in NOTE:
        nm, memo = NOTE[slug]
        a_ = store(u)["address"] if u else ""
        out["stores"][p] = {"status": "closed", "src": u or LIST, "evidence": "公式の店舗一覧（/access/）：" + "・".join(names),
                            "memo": memo.format(a=a_)}
        continue
    o = store(u)
    ours = S.get(p, {}).get("address", "")
    if ours and addr_core(ours) != addr_core(o["address"]):
        hit = [k for k, a_ in ALLADDR.items() if addr_core(a_) == addr_core(ours)]
        o["address_memo"] = f"店舗ページの住所は「{o['address']}」で当サイトの「{ours}」と番地が違う。" + (
            "当サイトの住所は公式の " + "・".join(hit) + " のもの" if hit else f"公式の店舗ページ{len(ALLADDR)}件（/access/ の全店）に当サイトの住所は見当たらない")
    if o["name"].replace("店", "") not in names: o["name_memo"] = "店舗一覧（/access/）に同じ店名が無い"
    out["stores"][p] = o

# tomomi-2 1585972849712046132：料金だけの食い違い → マンスリーは欄ごと「店舗にご確認ください」、シェイプアップは金額と回数だけ（分数は書かない）→ 公開候補
for _o in out["stores"].values():
    if _o.get("hold", "").startswith("公式の中で料金の値が食い違う"):
        _o.pop("hold")
        _o["plans_ask_re"] = "マンスリー"
        _o["plans_ask_memo"] = "マンスリーの金額が公式の中で食い違う：店舗ページと /course_monthly は月2回8,840円・月4回17,680円・月8回32,960円、料金一覧 /plan は7,600円・15,200円・28,000円"
        _o["minutes_omit_re"] = "シェイプアップ|パーフェクト"
        _o["minutes_omit_memo"] = "シェイプアップの1回の時間が公式の中で食い違う：/course の上段は「全7回(60分)」、料金表と /plan は「1回50分」"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/aspi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("CONF:", CONF)
for p, o in out["stores"].items():
    if o.get("status"): print(p.split("/")[-1], "|", o["status"], "|", o["memo"][:120]); continue
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", len(o["plans"]), "|", bool(o["fee"]), o.get("name_memo", ""))
