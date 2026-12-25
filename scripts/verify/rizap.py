#!/usr/bin/env python3
"""ライザップ（/gyms/rizap/*）の公式照合。
公式：店舗ページ www.rizap.jp/studios/studioNNN（サイトマップ掲載97件）、料金 /plan、支払い /guide/payment、流れ /guide/flow、よくある質問 /qa
規約：rizap.co.jp/term（閲覧可・著作物の無断複製不可 → 事実だけ記録し、文章は写さない）、robots.txt は /errors/500.html 以外許可（2026-12-25 確認）
使い方：python3 scripts/verify/rizap.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]
DATE = "2026-12-25"
B = "https://www.rizap.jp"
W = Writer("rizap", DATE)

# ---- 公式（店舗ページ）----
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/studio*.html"))):
    h = open(f, encoding="utf-8").read(); sid = os.path.basename(f)[:-5]
    m = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S); title = re.sub(r"<[^>]+>", " ", m.group(1)).split()[0] if m else ""
    def field(lbl):
        m = re.search(r">\s*" + lbl + r"\s*</div>\s*<div[^>]*>(.*?)</div></div>", h, re.S)
        return " ".join(re.sub(r"<[^>]+>", "\n", m.group(1)).split()) if m else ""
    t = text(h)
    acc = []
    if "最寄駅" in t:
        seg = t.split("最寄駅", 1)[1].split("\n")
        for l in seg[1:15]:
            if "徒歩" in l and "駅" in l: acc.append(l)
            elif acc: break
    i = h.find("の施設情報"); j = h.find("</section>", i)
    fac = re.findall(r'alt="([^"]+)"', h[i:j]) if i > 0 else []
    addr = field("住所"); addr = re.sub(r"^\d{3}-\d{4}\s*", "", addr)
    off[sid] = {"url": f"{B}/studios/{sid}", "name": title, "address": addr, "hours": field("営業時間"), "access": acc, "facility": fac}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/rizap.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 全店共通（公式ページで確認した事実・2026-12-25）
PLAN = f"{B}/plan"; PAY = f"{B}/guide/payment"; FLOW = f"{B}/guide/flow"; QA = f"{B}/qa"
BRAND = {
    "入会金": ("55,000円（税込）", PLAN),
    "BASIC 2ヶ月16回": ("327,800円（税込）・1回50分・週2回", PLAN + " / " + QA),
    "支払い方法": ("一括：銀行振込（前払い）・Jデビットカード／分割（最大60回）：口座引落とし・Jデビットカード。クレジットカードは物販・トレーニングオプション（1回）のみ", PAY),
    "カウンセリング": ("無料・約60分〜90分", FLOW),
    "レンタル": ("ウェア・タオル：無料貸出／シューズ：各自で用意", QA + " / " + PAY),
}
# 特徴タグ：公式で確かめられたものだけ「一致」。表記が違う・公式に無いものは「公式に記載なし」
TAG_OK = {
    "完全個室": ("完全個室トレーニングルーム", PLAN), "シャワー": ("施設情報にシャワールーム", "店舗ページ"),
    "シューズ預かり": ("施設情報にシューズお預かり", "店舗ページ"), "マシン": ("施設情報にマルチマシーン", "店舗ページ"),
    "食事指導": ("毎日の食事・栄養アドバイス", PLAN), "食事報告必須": ("食事内容はLINEで毎日報告", PLAN),
    "トレーナー担当制": ("専属トレーナー", PLAN), "管理栄養士": ("管理栄養士常駐のコールセンター（電話栄養サポート相談）", "店舗ページ（よくある質問）"),
    "月額制": ("PRIMEプランは月8回77,000円（税込）の月額", PLAN), "ダイエット": ("プログラム「ダイエット・脂肪燃焼」", f"{B}/program"),
    "ボディシェイプ": ("プログラム「ボディメイク・スタイルアップ」", f"{B}/program"), "健康診断の数値改善": ("プログラム「健康数値改善・動ける身体づくり」", f"{B}/program"),
    "脱・リバウンド": ("リバウンドしにくい（店舗ページのよくある質問）", "店舗ページ"),
}
TAG_NG = {"手ぶらOK": ("トレーニングシューズは各自で用意", QA)}

def pm_names(v): return [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]

S = {k: v for k, v in stores().items() if k.startswith("/gyms/rizap/")}
by_core = {}
for sid, o in off.items(): by_core.setdefault(addr_core(o["address"]), []).append(sid)
used = set(); summary = {}
for path, v in sorted(S.items()):
    nm = v.get("name", ""); K = "①広告リンクあり"
    cand = by_core.get(addr_core(v.get("address", "")), [])
    if not cand:  # 店名で探す
        cand = [sid for sid, o in off.items() if o["name"].replace("ライザップ", "") == nm]
    if len(cand) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/studios/search/area", "公式の店舗ページ（サイトマップ掲載97件）に住所・店名が一致する店舗が見つからない（閉店・移転の可能性）" if not cand else "候補が複数")
        summary[path] = "照合できない"; continue
    sid = cand[0]; o = off[sid]; used.add(sid); src = o["url"]
    on = o["name"].replace("ライザップ", "")
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if on == nm else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "" if a1 == a2 else "番地は一致・建物名や階の表記が異なる")
    op = access_parts(" ".join(o["access"])); ou = access_parts(v.get("access", ""))
    if not op:
        W.add(path, nm, K, "アクセス", v.get("access", ""), "", "公式に記載なし", src, "公式の店舗ページに最寄駅の記載が無い")
    elif not ou:
        W.add(path, nm, K, "アクセス", v.get("access", ""), " / ".join(o["access"]), "照合できない" if v.get("access") else "公式に記載なし", src, "当サイトの表記から駅と徒歩分数を読み取れない")
    else:
        same = [(s1, m1) for s1, m1 in ou if any(s1 == s2 for s2, _ in op)]
        if not same: j = "公式に記載なし"
        else: j = "一致" if all(any(s1 == s2 and m1 == m2 for s2, m2 in op) for s1, m1 in same) else "不一致"
        extra = [s1 for s1, _ in ou if (s1, _) not in same]
        W.add(path, nm, K, "アクセス", v.get("access", ""), " / ".join(o["access"]), j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    h1, h2 = norm(v.get("openingHours", "")), norm(o["hours"])
    W.add(path, nm, K, "営業時間", v.get("openingHours", ""), o["hours"], "一致" if h1 == h2 else "不一致", src)
    # 全店共通
    W.add(path, nm, K, "入会金", ",".join(sorted({str(p.get("membershipFee")) for p in v.get("pricePlans") or []})), BRAND["入会金"][0],
          "一致" if {p.get("membershipFee") for p in v.get("pricePlans") or []} == {55000} else "不一致", BRAND["入会金"][1])
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分・{p.get("days")}日'
        same = p["price"] == 327800 and str(p.get("sessionCount")) == "16" and p.get("minutes") == 50
        named = p["name"] in ("シェイプアッププログラム", "BASICプラン（月8回×2ヶ月）")
        W.add(path, nm, K, "料金プラン", ours, BRAND["BASIC 2ヶ月16回"][0] + ("" if named else "（プラン名は公式に記載なし）"),
              "一致" if same and named else ("公式に記載なし" if same else "不一致"), BRAND["BASIC 2ヶ月16回"][1] if named else PLAN + " / " + PAY,
              "" if named else "金額・回数・時間はBASICプランと同じ。公式の料金・支払いページにこのプラン名は無い（支払いページの例は「シェイプアッププログラム」）")
    pms = pm_names(v); cards = [x for x in pms if x in ("VISA", "JCB", "American Express", "Diners Club", "MasterCard", "Mastercard")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), BRAND["支払い方法"][0], "不一致" if cards or "Jデビット" not in "".join(pms) else "一致", PAY,
          "コース料金にクレジットカードは使えない。Jデビット・分割（口座引落とし）が当サイトのデータに無い" if cards else "")
    tp = v.get("trialPlan1Price"); tc = v.get("trialPlan1CounselingTime")
    W.add(path, nm, K, "体験（カウンセリング）", f"料金{tp}円・{tc}分", BRAND["カウンセリング"][0], "一致" if str(tp) == "0" and str(tc) in ("60", "90") else "不一致", FLOW)
    rr = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
    okr = rr.get("ウェア") == "無料" and rr.get("タオル") == "無料" and rr.get("シューズ") == "レンタル不可"
    W.add(path, nm, K, "レンタル", "・".join(f"{a}:{b}" for a, b in rr.items()), BRAND["レンタル"][0], "一致" if okr else "不一致", BRAND["レンタル"][1])
    for ft in v.get("features") or []:
        n2 = ft["name"]
        if n2 in TAG_OK:
            ev, s2 = TAG_OK[n2]
            if s2 == "店舗ページ": s2 = src
            if s2.startswith("店舗ページ（"): s2 = src
            okf = True
            if n2 == "シャワー": okf = "シャワールーム" in o["facility"]
            if n2 == "シューズ預かり": okf = "シューズお預かり" in o["facility"]
            if n2 == "マシン": okf = "マルチマシーン" in o["facility"]
            W.add(path, nm, K, "特徴タグ", n2, ev if okf else "", "一致" if okf else "公式に記載なし", s2)
        elif n2 in TAG_NG:
            W.add(path, nm, K, "特徴タグ", n2, TAG_NG[n2][0], "不一致", TAG_NG[n2][1])
        else:
            W.add(path, nm, K, "特徴タグ", n2, "", "公式に記載なし", "")
    # キャッチコピー・紹介文（書き換えない。食い違いだけ記録）
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "RIZAP会員は全国のchocoZAPを無料で利用可能", "一致", PLAN, "「24時間」の記載は料金ページに無い")
    if "セルフエステ" in (v.get("lead") or "") or "セルフ脱毛" in (v.get("lead") or ""):
        W.add(path, nm, K, "紹介文（書き換えない）", "「一部店舗には、無料で使えるセルフエステやセルフ脱毛マシンを完備」", "", "公式に記載なし", PLAN, "rizap.jp の料金ページ・店舗ページに記載が無い（chocoZAP の設備の説明と思われる）。食い違い一覧に入れる")
    summary[path] = "照合済み"

for sid, o in off.items():
    if sid not in used: W.add("", o["name"], "（公式のみ）", "掲載なし", "", o["address"], "公式に記載なし", o["url"], "公式にあり当サイトに無い店舗（参考）")
p = W.save()
json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/rizap.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), Counter(r[6] for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間")))
