#!/usr/bin/env python3
"""①・②の照合結果に tomomi-2 の決まり4・5（1585949039445155912）をさかのぼって当てる追加判定。
4. 営業時間と定休日を分けて判定する。公式に定休日の記載が無いのに当サイトに「年中無休」「不定休」「定休日○曜」などがあれば
   「不一致：定休日の記載を外す（公式に記載なし）」。両方にあれば曜日（不定休は別扱い）で比べる。
5. 支払い方法は欄を丸ごと公式の内容に差し替える案（tomomi-2 1585950166869868609）。使える範囲の条件（RIZAP のカードは物販・オプションのみ等）も公式どおり書き、
   公式にカード名がある店は公式のカード名だけを載せる。対象：公式にないカード名・公式にない手段（銀行振込など）がある行と、元の判定が不一致の行。
元の results/*.csv・redo/group2.csv は書き換えず、追加判定だけを docs/verify-2026/redo/rule45-g12.csv に出す。
公式の値が取れていない行（照合できない・掲載なし等）は対象外。
"""
import os, re, csv, glob, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
from shortval import short_pay
import unicodedata
def nf(s): return unicodedata.normalize("NFKC", s or "")
V = os.path.join(ROOT, "docs/verify-2026")
DOW = "月火水木金土日祝"
CL_RE = r"(定休日?[:：]?\s*[^\n/／|]*|年中無休|無休|不定休|休館日?[:：]?[^\n/／|]*|休業日?[:：]?[^\n/／|]*|休み[:：]?[^\n/／|]*)"
def cl_of(s):
    """定休日の記載を行単位で取り出す。「月曜・木曜・祝日定休日」のように後ろに付く形と、「定休日」の次の行に曜日がある形も拾う"""
    L = [x.strip() for x in re.split(r"[\n|]|\s[/／]\s|／", nf(s))]
    for i, x in enumerate(L):
        if re.search(r"定休|無休|不定休|休館|休業|休み", x):
            x = re.sub(r"\d{1,2}:\d{2}\s*[~〜～\-]\s*\d{1,2}:\d{2}", "", x).strip(" :：")
            if re.fullmatch(r"(定休日?|休館日?|休業日?|休み)[:：]?", x) and i + 1 < len(L): x = x + " " + L[i + 1]
            return x
    return ""
def days(s):
    s = nf(s)
    if not s: return None
    if "不定" in s:  # 曜日も書いてあれば曜日と「不定休」の両方で比べる
        rest = re.sub(r"不定休?日?|(定休|休館|休業|お休み|休み)日?", "", s).replace("平日", "月火水木金").replace("曜日", "").replace("曜", "")
        return {"不定休"} | {c for c in rest if c in DOW}
    if re.search(r"なし|無休|無し", s): return set()
    s = re.sub(r"(定休日?|休館日?|休業日?|休み)[:：]?", "", s).replace("平日", "月火水木金").replace("曜日", "").replace("曜", "")
    return {c for c in s if c in DOW}
BRANDS = {"visa": ["visa"], "mast": ["master"], "jcb": ["jcb"], "amer": ["amex", "american", "アメックス", "アメリカン"],
          "amex": ["amex", "american", "アメックス", "アメリカン"], "dine": ["diners", "ダイナース"]}
def brand_names(our):
    return [n for n in re.split(r"[・、,/／\n]", nf(our)) if n.strip() and n.strip().lower().replace(" ", "")[:4] in BRANDS]

def concise(t):
    """店舗ページに載せる値は事実だけに短く（tomomi-2 1585959540984258611）：宣伝文・参照ページ名・感嘆符を外す"""
    t = re.sub(r"[（(](?:/[^）)]*/|よくある質問|店舗ページ|料金ページ|トップ|特商法[^）)]*)[）)]", "", t)
    t = re.sub(r"ミニマムで|、?\s*月々[\d,]+円[〜~]?(ご入会いただけます)?|・?月々[\d,]+円[〜~]?", "", t)
    t = re.sub(r"[！!]+|♪", "", t)
    t = re.sub(r"[。．][^。]*?(お得|ぜひ|お気軽|手ぶらでOK|嬉し)[^。]*", "", t)
    t = re.sub(r"（\s*・?", "（", t); t = re.sub(r"（\s*）", "", t)
    return re.sub(r"\s{2,}", " ", t).strip()

H = ["店舗URL", "店舗名", "区分", "項目", "当サイトの値", "公式の値", "元の判定", "判定", "修正案", "出典URL", "確認日", "メモ"]
out = []
srcs = [(f, None) for f in sorted(glob.glob(os.path.join(V, "results/*.csv")))] + [(os.path.join(V, "redo/group2.csv"), "②問い合わせから新規作成")]
for f, g in srcs:
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        k = g or r.get("区分") or ""
        if not (k.startswith("①") or k.startswith("②")): continue
        it, ours, off, j = r.get("項目"), r.get("当サイトの値", ""), r.get("公式の値", ""), r.get("判定", "")
        if j not in ("一致", "不一致", "公式に記載なし"): continue
        base = [r["店舗URL"], r.get("店舗名", ""), k]
        if it in ("営業時間", "営業時間・定休日"):
            uc = cl_of(ours); oc = (cl_of(off) if off else "").strip("/／ ")
            if not uc: continue
            if not oc:
                out.append(base + ["定休日", uc, off, j, "不一致", "定休日の記載を外す（公式に記載なし）", r.get("出典URL", ""), r.get("確認日", ""), "公式の営業時間欄に定休日の記載が無い" + ("（公式は月〜日の営業時間のみで「無休」とは書いていない）" if re.search(r"月.*日", nf(off)) else "")])
            else:
                du, do = days(uc), days(oc)
                if du != do:
                    out.append(base + ["定休日", uc, oc, j, "不一致", f"定休日を「{oc}」に直す", r.get("出典URL", ""), r.get("確認日", ""), "定休日が公式と違う"])
        elif it == "支払い方法" and off:
            bn = brand_names(ours); pt = nf(off).lower().replace(" ", "")
            bx = [n for n in bn if not any(a in pt for a in BRANDS[n.strip().lower().replace(" ", "")[:4]])]
            ex = []  # 当サイトにあって公式に無い手段
            on = nf(off)
            for w_, keys in (("銀行振込", ["振込"]), ("現金", ["現金"]), ("PayPay", ["paypay", "ペイペイ"]), ("口座振替", ["振替", "引落", "引き落"]), ("分割・ローン", ["分割", "ローン"]), ("電子マネー", ["電子マネー"])):
                if any(k in nf(ours).lower() for k in keys) and not any(k in on.lower() for k in keys): ex.append(w_)
            cond = re.search(r"クレジットカードは[^。]*?(物販|オプション|のみ|だけ)", on)
            if bx or ex or j == "不一致":
                why = []
                if bx: why.append("公式にカード名の記載なし（" + "・".join(x.strip() for x in bx) + "）")
                if ex: why.append("公式に記載が無い手段：" + "・".join(ex))
                if cond: why.append("公式はクレジットカードの使える範囲に条件あり")
                if not why: why.append("元の判定が不一致")
                out.append(base + ["支払い方法", ours.replace("\n", " "), off, j, "不一致", f"支払い方法を「{short_pay(off)}」に直す", r.get("出典URL", ""), r.get("確認日", ""), "／".join(why) + "（公式に無いカード名は載せない。公式の文章は「公式の値」の欄）"])
os.makedirs(os.path.join(V, "redo"), exist_ok=True)
with open(os.path.join(V, "redo/rule45-g12.csv"), "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.writer(fo, lineterminator="\n"); w.writerow(H); w.writerows(out)
c = Counter((x[2][:1], x[3], x[6]) for x in out)
print(len(out), "行"); [print(" ", a, b, "元:" + j, n) for (a, b, j), n in sorted(c.items())]
print("店舗数", len({x[0] for x in out}))
