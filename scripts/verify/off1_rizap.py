#!/usr/bin/env python3
"""ライザップ（/gyms/rizap/*・区分①）の公式の値を書き写す（①やり直し）。
公式：www.rizap.jp。robots.txt は /errors/500.html 以外許可（2026-12-25 確認）。
・店舗ページ /studios/studioNNN（サイトマップ掲載97件）：店名・住所・営業時間・最寄駅。定休日の欄は無い（→ closed None）
・/plan：BASICプラン（2〜12ヶ月）・PRIMEプラン（月8回77,000円・登録料440,000円）・入会金55,000円（いずれも税込）
・/guide/payment：支払い方法（一括・分割）、例「シェイプアッププログラム(1回50分×16回／2ヶ月)」、ウェア・タオル貸出
・/guide/flow：無料カウンセリング 約60分〜90分
使い方：python3 scripts/verify/off1_rizap.py <保存先>
"""
import sys, os, re, json, glob, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.rizap.jp"
def rd(n): return text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read())
def nf(s): return unicodedata.normalize("NFKC", s or "")

# ---- 料金（/plan の表から書き写す）----
pl = rd("www_rizap_jp_plan.html").split("\n")
def row(after, label, n):
    i = pl.index(label, pl.index(after)); return pl[i + 1:i + 1 + n]
b_cnt = row("BASICプラン料金表", "トレーニング回数", 11); b_pr = row("BASICプラン料金表", "BASICプラン料金(税込)", 11)
b_mon = row("BASICプラン料金表", "プログラム期間(ヶ月)", 11)
assert b_cnt[0] == "16回" and b_pr[0] == "327,800円", (b_cnt, b_pr)
PLANS = []
for m, c, p in zip(b_mon, b_cnt, b_pr):
    q = {"label": f"BASICプラン {m}ヶ月・{c} {p}（税込）", "count": int(c[:-1]), "minutes": None, "price": int(p[:-1].replace(",", ""))}
    if c == "16回":
        q["minutes"] = 50; q["memo"] = "1回50分は /guide/payment の例「シェイプアッププログラム (1回50分×16回／2ヶ月) コース料金：327,800円 (税込)」。/plan に時間の記載なし"
    PLANS.append(q)
pt = "\n".join(pl)
assert "月8回77,000円" in pt and "登録料440,000円" in pt
PLANS.append({"label": "PRIMEプラン 月8回 77,000円（税込）（PRIMEプラン初期費用：登録料440,000円（税込）＋入会金55,000円（税込））", "count": 8, "minutes": None, "price": 77000,
              "memo": "/plan の PRIMEプラン料金表は2ヶ月16回154,000円〜30ヶ月240回2,310,000円（月8回77,000円の積み上げ）"})
assert "RIZAP入会金(税込)" in pt and "55,000円" in row("BASICプラン料金表", "RIZAP入会金(税込)", 1)

pay = rd("www_rizap_jp_guide_payment.html")
for s in ("銀行お振込み (前払い)", "Jデビットカードをご使用いただくことが可能です。", "※クレジットデビットカードはご使用いただけません。",
          "※クレジットカード払いは、物販・トレーニングオプション（1回）のお支払いのみご利用いただけます。", "最大60回払い", "銀行引落とし／\n口座引落とし\n(月ごと)",
          "(1回50分×16回／2ヶ月) の場合", "トレーニングウェア・タオル貸出"):
    assert s in pay, s
flow = rd("www_rizap_jp_guide_flow.html"); assert "無料カウンセリングの流れ\n約60分〜90分" in flow

COMMON = {
    "price_src": B + "/plan", "plans": PLANS,
    "fee": {"text": "RIZAP入会金 55,000円（税込）（入会金 50,000円（税込55,000円））", "prices": [55000]},
    "trial": {"text": "無料カウンセリング（約60分〜90分）", "prices": [0], "src": B + "/guide/flow"}, "trial_src": B + "/guide/flow",
    "payment": {"text": "一括お支払い：銀行お振込み (前払い)・デビットカード支払い（Jデビットカードをご使用いただくことが可能です。※クレジットデビットカードはご使用いただけません。）"
                        "※クレジットカード払いは、物販・トレーニングオプション（1回）のお支払いのみご利用いただけます。"
                        "／分割お支払い：最大60回払い。銀行引落とし／口座引落とし (月ごと)・デビットカード支払い（Jデビットカード。※クレジットデビットカードはご使用いただけません。）",
                "kinds": ["銀行振込", "デビットカード", "口座振替", "分割・ローン"], "src": B + "/guide/payment"},
    "payment_src": B + "/guide/payment",
    "rental": {"text": "料金に含まれるもの：トレーニングウェア・タオル貸出（/guide/payment）", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "/guide/payment"},
    "rental_src": B + "/guide/payment",
}

# ---- 店舗ページ ----
OFF = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages", "www_rizap_jp_studios_studio*.html"))):
    sid = re.search(r"(studio\d+)\.html$", f).group(1); L = rd(os.path.basename(f)).split("\n")
    i = L.index("住所"); j = L.index("アクセス", i); blk = L[i:j]
    k = blk.index("営業時間"); e = blk.index("電話番号")
    adr = [x for x in blk[1:k] if not re.fullmatch(r"\d{3}-\d{4}", x)]
    note = blk[blk.index("備考") + 1:] if "備考" in blk else []
    a0 = L.index("最寄駅", j); acc = []
    for x in L[a0 + 1:]:
        if "駅" in x and len(x) < 60 and not x.startswith(("【", "※")) and not re.search(r"[、。]", x): acc.append(x)
        else: break
    dirs = L[a0 + 1 + len(acc)]
    nm = L[L.index("完全個室のパーソナルジム") - 1]
    OFF[sid] = {"src": f"{B}/studios/{sid}", "name": nm, "address": " ".join(adr), "access": "／".join(acc), "hours": " ".join(blk[k + 1:e]), "closed": None, "_note": note,
                "_dirs": dirs}
    if acc and not any("徒歩" in x for x in acc): OFF[sid]["access_memo"] = "公式の最寄駅欄は駅名のみ。道順の案内：" + dirs + " " + L[a0 + 2 + len(acc)]

S = {k: v for k, v in stores().items() if k.startswith("/gyms/rizap/")}
import csv
G1 = [r["店舗URL"] for r in csv.DictReader(open(os.path.join(ROOT, "docs/verify-2026/stores-groups-20261225.csv"), encoding="utf-8-sig")) if r["区分"] == "①広告リンクあり" and r["ブランドslug"] == "rizap"]
def akey(x):
    """(町名の末尾2字, 番地)：redo3.py の akey と同じ作り"""
    x = re.sub(r"〒?\s*\d{3}-?\d{4}", "", nf(x).replace("⻄", "西")); x = re.sub(r"(\d)\s+(\d)", r"\1-\2", x)
    for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目")
    n = norm(x); m = re.search(r"([^\d-]{1,3})(\d+(?:-\d+)*)", n)
    return (m.group(1)[-2:], m.group(2)) if m else (n, "")
def asame(a, b):
    ka, ko = akey(a), akey(b)
    return ka[0] == ko[0] and (ka[1] == ko[1] or ka[1].startswith(ko[1] + "-") or ko[1].startswith(ka[1] + "-"))
by_addr = {}; by_name = {}
for sid, o in OFF.items():
    by_addr.setdefault(akey(o["address"]), []).append(sid); by_name.setdefault(nf(o["name"]).replace("ライザップ", ""), []).append(sid)
out = {"checked": "2026-12-25", "brand": "rizap", "list_url": B + "/studios/search/area", "common": COMMON, "stores": {}}
MANUAL = json.load(open(os.path.join(os.path.dirname(__file__), "off1_rizap_map.json"), encoding="utf-8")) if os.path.exists(os.path.join(os.path.dirname(__file__), "off1_rizap_map.json")) else {}
unmatched = []
for p in G1:
    v = S[p]; un = nf(v["name"])
    cand = by_name.get(un, []) or by_addr.get(akey(v.get("address", "")), [])
    if p in MANUAL: cand = [MANUAL[p]] if MANUAL[p] else []
    if len(cand) != 1: unmatched.append((p, v["name"], v.get("address"), cand)); continue
    o = dict(OFF[cand[0]]); note = o.pop("_note"); o.pop("_dirs")
    out["stores"][p] = o
    nt = " ".join(note)
    if "移転" in nt: o["address_memo"] = "店舗ページ備考：" + nt[:200]
    elif "リニューアルOPEN" in nt: o["address_memo"] = "店舗ページ備考：" + re.sub(r"\s*店内が新しく.*$", "", nt)
# 公式の店舗一覧（都道府県ページ）に無い店
PREF = {"/gyms/rizap/kyotoshijo": 26, "/gyms/rizap/tenjin": 40, "/gyms/rizap/sasebo": 42}
for p, n, a, c in unmatched:
    L = rd(f"www_rizap_jp_studios_prefectures_{PREF[p]}.html").split("\n")
    lst = [f"{l}（{L[i + 3]}）" for i, l in enumerate(L) if l.startswith("ライザップ") and l.endswith("店") and L[i + 1] == "住所"]
    out["stores"][p] = {"status": "closed", "src": f"{B}/studios/prefectures/{PREF[p]}", "evidence": "公式の都道府県別店舗一覧の掲載店：" + "／".join(lst),
                        "memo": f"公式の店舗一覧（都道府県ページ）とサイトマップの店舗ページ97件に「{n}」も当サイトの住所（{a}）も無い"}
# 当サイトの番地が公式の店舗ページと違う店：当サイトの住所を公式の全店舗ページ（97件）から探す
ALLT = {sid: nf(rd(f"www_rizap_jp_studios_{sid}.html")) for sid in OFF}
for p, o in out["stores"].items():
    if o.get("status"): continue
    ua = S[p].get("address", "")
    if not asame(ua, o["address"]):
        core = "".join(akey(ua))
        hit = [OFF[sid]["name"] for sid, t in ALLT.items() if core in norm(t)]
        m = f"当サイトの住所（{ua}）の番地「{core}」は公式の全店舗ページ97件に無い" if not hit else f"当サイトの住所の番地「{core}」は公式の " + "・".join(hit) + " のページにある"
        o["address_memo"] = (o.get("address_memo", "") + "　" + m).strip()
# 公式の中で住所が食い違う（自分では決めない）
k = "/gyms/rizap/kawasaki"
if k in out["stores"] and "移転" in out["stores"][k].get("address_memo", ""):
    out["stores"][k]["address_memo"] = "公式の店舗ページの中で食い違う：住所欄は「" + out["stores"][k]["address"] + "」、備考は「ライザップ川崎店は、2026年9月24日（木）より下記へ移転いたします。〒221-0056 神奈川県横浜市神奈川区金港町７－１５ TKビル 4F・5F 現店舗は9月23日（水）をもって営業終了いたします。」"
    yk = [o2 for o2 in OFF.values() if "金港町7-15" in nf(o2["address"])]
    if yk: out["stores"][k]["address_memo"] += f"　移転先の金港町7-15 TKビル4F・5F は公式の{yk[0]['name']}（{yk[0]['src']}）の住所"
    out["stores"][k]["hold"] = "公式の中で住所が食い違う（住所欄は川崎区砂子2-6-2、備考は2026/9/24から横浜市神奈川区金港町7-15へ移転・現店舗は9/23営業終了）"
# tomomi-2 1585970217631227985：川崎は「現店舗は9/23で営業終了」。移転先は横浜東口店と同じ場所（別ページあり）→ 閉店・移転（公式で確認）、川崎のページは公開しない
_k = out["stores"].get("/gyms/rizap/kawasaki")
if _k:
    _k.pop("hold", None)
    _k.update({"status": "closed", "closed_confirmed": True, "evidence": "公式の店舗ページ備考：現店舗は2026/9/23で営業終了・9/24から横浜市神奈川区金港町7-15へ移転（横浜東口店と同じ場所）",
               "memo": "閉店・移転（公式で確認）。移転先は横浜東口店と同じ場所で、横浜東口店のページが別にあるため川崎のページは公開しない"})
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/rizap.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(OFF), "studios;", len(out["stores"]), "matched;", len(unmatched), "unmatched")
for u in unmatched: print("CLOSED?", u)
used = {o["src"] for o in out["stores"].values()}
for sid, o in OFF.items():
    if o["src"] not in used: print("OFFICIAL ONLY", sid, o["name"], o["address"])
