#!/usr/bin/env python3
"""ELEMENT（/gyms/element/*）の公式の値を書き写す（区分①やり直し）。
公式：element-gym.com。店舗ページ /element-top/all/<店>/ に 店名・営業時間（曜日×時間の表）・住所・駅から徒歩・料金プラン・支払い方法・
入会金（他ジムとの比較表）・体験の申込フォーム・レンタル。トップ（https://element-gym.com/）に全店の店舗一覧と体験の申込フォーム、
/element-top/all/tokyo-gym/ に東京都内の店舗一覧（住所が店舗ページと食い違う店がある → address_memo に両方）。
・料金は店舗ページの値（渋谷店・VERUS宇都宮店は他店より高い）。オプション（食事指導）は除外
・鶴見中央店は専用の店舗ページが無い（トップの一覧の鶴見中央店のリンク先は鶴見店のページ・tsurumichuo/ は404）
使い方：python3 scripts/verify/off1_element.py <保存先（pages/ を含むフォルダ）>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SRC = sys.argv[1]; TOP = "https://element-gym.com/"; ALL = TOP + "element-top/all/"; TOKYO = ALL + "tokyo-gym/"
CFG = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/element_g1.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def lines(u): return text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n")
def num(x): return int(x.replace(",", ""))
def z(s): return re.sub(r"\s+", " ", s).strip()

# --- 公式の一覧（トップ・東京都内一覧）：店名 → 住所 ---
def top_list():
    L = lines(TOP); out = {}
    for i, l in enumerate(L):
        if re.match(r"〒\d{3}-\d{4}$", l) and i >= 1 and i + 1 < len(L): out.setdefault(L[i - 1], L[i + 1])
    return out
def tokyo_list():
    L = lines(TOKYO); out = {}
    for i, l in enumerate(L):
        if l == "パーソナルジム" and i >= 1 and i + 1 < len(L) and L[i + 1].startswith("〒"):
            out.setdefault(L[i - 1], re.sub(r"^〒\d{3}-\d{4}\s*", "", L[i + 1]))
    return out
TL, KL = top_list(), tokyo_list()

DAYS = "月火水木金土日祝"
def hours_of(L):
    """営業時間の表（曜日の見出し → 時間 と ●/✕ の行）を「曜日 時間」に書き写す"""
    if "営業時間" not in L: return "", "営業時間の記載なし"
    i = L.index("営業時間") + 1; days = []
    while i < len(L) and len(L[i]) == 1 and L[i] in DAYS: days.append(L[i]); i += 1
    per = {}; rows = []
    while i < len(L) and L[i] != "住所・アクセス":
        tm = L[i]; marks = L[i + 1:i + 1 + len(days)]
        if not all(m in ("●", "✕") for m in marks): break
        rows.append(tm)
        for d, m in zip(days, marks):
            if m == "●": per.setdefault(d, []).append(tm)
        i += 1 + len(days)
    if not per: return "", "店舗ページの営業時間の表に時刻の記載なし（曜日の見出しのみ）"
    grp = {}
    for d in days:
        if d in per: grp.setdefault("・".join(per[d]), []).append(d)
    out = "／".join(f"{''.join(ds)} {tm}" for tm, ds in grp.items())
    off = [d for d in days if d not in per]
    memo = ("表で営業日の印が無い曜日：" + "".join(off)) if off else ""
    if any(not re.search(r"\d", r) for r in rows): memo = (memo + "　表に時刻の無い行（「～」で全曜日✕）がある").strip()
    return out, memo

def conflict(x, acc):
    """同じ駅で徒歩分数が違うときだけ True"""
    a = access_parts(" ".join(acc).replace("から徒歩", "駅から徒歩").replace("駅駅", "駅"))
    return any(any(s2 == st for s2, _ in a) and (st, mn) not in a for st, mn in access_parts(x))

def store(u, slug):
    L = lines(u); s = " | ".join(L); o = {"src": u, "price_src": u}
    o["name"] = L[L.index("パーソナルジム ELEMENT") + 1] if "パーソナルジム ELEMENT" in L else ""
    j = L.index("住所・アクセス") if "住所・アクセス" in L else -1
    o["address"] = L[j + 2] if j >= 0 and L[j + 1].startswith("〒") else ""
    # アクセス：ページ冒頭の「〇〇駅から徒歩 | N | 分」（複数あれば全部）
    head = s[:s.find("レッスン1回")] if "レッスン1回" in s else ""
    acc = [f"{a.strip()}{n}分" for a, n in re.findall(r"\| ([^|]*?から徒歩) \| (\d+) \| 分", head)]
    if not acc:
        m = re.search(r"\| ([^|]*駅発バス) \| ([^|]+) \| 停留所 \| ([^|]*)", head)
        if m: acc = [f"{m.group(1).strip()}「{m.group(2).strip().strip('「」')}」停留所{m.group(3).strip()}"]
    # 店舗紹介文（「〇〇店について」〜営業時間）にだけ出る別の駅も足す
    ia = s.find("店について |"); ib = s.find("| 営業時間 |", ia)
    intro = s[ia:ib] if ia >= 0 and ib > ia else ""
    hero_st = {re.sub(r"駅?から徒歩.*$", "", a).strip() for a in acc}
    for st, mn in re.findall(r"([^\s|、。「」]+?)駅」?\s*(?:から|からも|からは)\s*徒歩\s*(\d+)\s*分", intro):
        st0 = re.sub(r"^.*(線|ライン)", "", st)
        if st0 and st0 not in hero_st and not any(st0.endswith(h) or h.endswith(st0) for h in hero_st if not st0.startswith("京急")) and not intro.count(st0 + "駅、"):
            acc.append(f"{st0}駅から徒歩{mn}分"); hero_st.add(st0)
    o["access"] = "／".join(acc)
    k = [i for i, l in enumerate(L) if l.endswith("へのアクセス方法")]
    am = []
    if k:
        h2 = L[k[0] + 1]
        if re.search(r"徒歩\d+分", h2) and conflict(h2, acc): am.append(f"道順の見出しは「{h2}」")
        elif re.search(r"から徒歩分$", h2): am.append("道順の見出しは「から徒歩分」（駅名・分数が空欄）")
    ab = re.search(r"\| ([^|]*?駅から徒歩(\d+)分)、", s)
    if ab and acc and conflict(ab.group(1), acc): am.append(f"店舗紹介文は「{ab.group(1)}」")
    if am: o["access_memo"] = "公式の中で徒歩分数が食い違う：冒頭は「" + "／".join(acc) + "」、" + "・".join(am)
    o["hours"], hm = hours_of(L)
    if hm: o["hours_memo"] = hm
    o["closed"] = None  # 店舗ページに定休日の記載なし（表の✕は営業時間帯の区分）
    PL = []
    for lab, p in re.findall(r"\| ([^|]*プラン) \| ¥ \| ([\d,]+) \| /月\(税込\)", s):
        lab = lab.strip(); c = 8 if "月8回" in lab else None
        PL.append({"label": f"{lab} {p}円/月（税込）" + ("（30分と60分を日によって選択）" if "ハイブリッド" in lab else "（1回30分）"),
                   "count": c, "minutes": None if "ハイブリッド" in lab else 30, "price": num(p)})
    o["plans"] = PL
    fee = re.search(r"\| 入会金 \| ([\d,]+)円 \|", s)
    o["fee"] = {"text": f"入会金 {fee.group(1)}円（店舗ページの「他ジムとの比較」表のELEMENTの列）", "prices": [num(fee.group(1))]} if fee else None
    # 体験：店舗ページの申込フォーム
    opt = [l for l in L if l.startswith("カウンセリング＋体験トレーニング") or l == "カウンセリング（無料）"]
    note = "体験当日のご入会で、体験トレーニング費用は無料" if "※体験当日のご入会で、体験トレーニング費用は無料になります。" in L else ""
    tm = re.search(r"体験（(\d+~\d+分)）", s)
    tt = (f"／カウンセリング＆体験は{tm.group(1)}（店舗により異なる）" if tm else "")
    if any("3,300円" in x for x in opt):
        o["trial"] = {"text": "カウンセリング＋体験トレーニング（3,300円）／カウンセリング（無料）。" + (note + "になります" if note else "") + tt, "prices": [3300, 0], "src": u}
    else:
        tl = lines(TOP); tn = "※体験当日のご入会で、体験トレーニング費用は無料になります。"
        o["trial"] = {"text": "カウンセリング＋体験トレーニング（3,300円）／カウンセリング（無料）。体験当日のご入会で体験トレーニング費用は無料（公式トップの体験申込フォーム）" + tt,
                      "prices": [3300, 0], "src": TOP,
                      "memo": "店舗ページに体験の金額の記載なし（" + ("申込フォームは「カウンセリング＋体験トレーニング」「カウンセリング（無料）」のみ" if opt else "店舗ページに体験の申込フォームなし") +
                              "、よくある質問は「無料体験にお申し込みください」）。金額は公式トップのフォームの値"}
    o["trial_src"] = o["trial"]["src"]
    if "お支払いは クレジットカード/ 口座振替に対応してます。" in L:
        o["payment"] = {"text": "クレジットカード／口座振替（毎月自動で引き落とし）。現金・QR決済・電子マネーは対応しておりません", "kinds": ["クレジットカード", "口座振替"], "src": u}
    else: o["payment"] = None
    o["rental"] = {"text": "上下ウェア・靴・タオル全てが無料でレンタル", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": u} if "上下ウェア・靴・タオル全てが無料でレンタルできます。" in L else None
    # 公式の一覧の住所と比べる（食い違いは両方書き、決めない）
    nm = o["name"]; memo = []
    for lbl, d in (("公式トップの店舗一覧", TL), ("東京都内の店舗一覧（/element-top/all/tokyo-gym/）", KL)):
        m2 = re.match(r"(.+)・(.+)店$", nm)
        alt = d.get(nm) or (d.get(f"{m2.group(2)}・{m2.group(1)}店") if m2 else None)
        if alt and addr_core(alt) != addr_core(o["address"]) and akey_ok(alt, o["address"]) is False: memo.append(f"{lbl}は「{alt}」")
    if memo:
        o["address_memo"] = f"公式の中で住所が食い違う：店舗ページは「{o['address']}」、" + "、".join(memo) + "。どちらが正しいかは決めていない"
        o["hold"] = "公式の中で住所が食い違う（店舗ページと一覧）"
    return o

def akey_ok(a, b):
    """番地まで同じなら True（全角・丁目表記の違いは無視）"""
    def k(x):
        x = unicodedata.normalize("NFKC", x).replace("−", "-")
        x = re.sub(r"(\d+)丁目", r"\1-", x)
        m = re.search(r"([^\d\s-]{1,3})\s*(\d+(?:\s*-\s*\d+)*)", re.sub(r"^.*?[都道府県]", "", x))
        return (m.group(1)[-2:], re.sub(r"\s", "", m.group(2))) if m else x
    return k(a) == k(b)
import unicodedata

out = {"brand": "element", "checked": "2026-12-25", "list_url": TOP, "common": {}, "stores": {}}
for p, u in sorted(CFG["stores"].items()):
    slug = p.split("/")[-1]
    if slug == "tsurumichuo":
        o = {"src": TOP, "name": "鶴見中央店", "address": TL.get("鶴見中央店", ""), "access": "", "hours": "", "closed": None,
             "name_memo": "鶴見中央店の店舗ページは公式に無い。公式トップの店舗一覧に店名と住所のみ（リンク先は鶴見店のページ /element-top/all/tsurumi/）、体験申込フォームの店舗選択にも「鶴見中央店」がある",
             "hours_memo": "鶴見中央店の営業時間は公式に記載なし（リンク先の鶴見店のページの値は鶴見店のもの）",
             "access_memo": "鶴見中央店のアクセスは公式に記載なし",
             "plans": [], "plans_unlisted": "鶴見中央店の料金は公式に店舗別の記載なし（トップは「全日通い放題プラン ¥43,780～」等の「～」付き。店舗ページが無いため店の金額を確定できない）",
             "fee": None, "trial": None, "payment": None, "rental": None,
             "hold": "鶴見中央店は店舗ページが無い（一覧のリンク先は鶴見店）。開業前か閉店か公式で判断できない"}
        # トップの「～」付き料金・支払い・レンタル・体験は全店共通の記載として載せる
        tl = lines(TOP); ts = " | ".join(tl)
        o["plans"] = [{"label": f"{lab.strip()} {p_}円～/月（税込・公式トップ。鶴見中央店の店舗別の金額は記載なし）", "count": 8 if "月8回" in lab else None,
                       "minutes": None if "ハイブリッド" in lab else 30, "price": num(p_)} for lab, p_ in re.findall(r"\| ([^|]*プラン) \| ¥ \| ([\d,]+)～ \| /月\(税込\)", ts)]
        o.pop("plans_unlisted")
        o["price_src"] = TOP
        o["trial"] = {"text": "カウンセリング＋体験トレーニング（3,300円）／カウンセリング（無料）。体験当日のご入会で体験トレーニング費用は無料（公式トップの体験申込フォーム）", "prices": [3300, 0], "src": TOP}
        o["payment"] = {"text": "クレジットカード／口座振替（毎月自動で引き落とし）。現金・QR決済・電子マネーは対応しておりません（公式トップ）", "kinds": ["クレジットカード", "口座振替"], "src": TOP}
        o["rental"] = {"text": "上下ウェア・靴・タオル全てが無料でレンタル（公式トップ）", "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": TOP}
        o["fee"] = {"text": "入会金 33,000円（公式トップの「他ジムとの比較」表のELEMENTの列）", "prices": [33000]} if "入会金 | 33,000円" in ts else None
        out["stores"][p] = o; continue
    o = store(u, slug)
    if slug == "toyosu":
        o["name_memo"] = "店舗ページの紹介文は「パーソナルマシンピラティススタジオ」（店名はパーソナルジム ELEMENT 豊洲店）"
    if slug == "jiyugaoka":
        o["address_resolved"] = True  # tomomi-2 1585970217631227985：都内一覧も店舗ページも奥沢6-19-19。経堂1-21-22 は経堂店 → 公開候補
        o["address_memo"] = (o.get("address_memo", "") + "　当サイトの住所「経堂1-21-22 ショップ経堂301」は公式の経堂店の住所（トップ一覧・東京都内一覧・経堂店のページ）。公式の自由が丘店は店舗ページ・トップ一覧とも奥沢6-19-19（東京都内一覧は「奥沢6丁目19-19 キャッスル自由が丘」）").strip()
    if slug == "kagurazaka":
        o["access_memo"] = (o.get("access_memo", "") + "　店舗紹介文は「東京メトロ東西線 神楽坂駅、南北線 飯田橋駅から徒歩5分」（神楽坂駅の分数が5分かは文からは決められないため入れていない）").strip()
    if slug == "verus":
        hs = " | ".join(lines(u)); m = re.search(r"\| (宇都宮駅発バス) \| 「?([^|」]+)」? \| 停留所から徒歩 \| (\d+) \| 分", hs)
        if m: o["access"] = f"{m.group(1)}「{m.group(2)}」停留所から徒歩{m.group(3)}分"
        o["access_memo"] = (o.get("access_memo", "") + "　公式のアクセスはバス停からの徒歩分数（駅からの徒歩の記載なし）").strip()
    out["stores"][p] = o

os.makedirs(os.path.join(ROOT, "docs/verify-2026/official1"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/element.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items():
    print(p.split("/")[-1], "|", o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", [q["price"] for q in o["plans"]], "|", o["trial"]["prices"] if o.get("trial") else None, "|", o.get("address_memo", "")[:150], o.get("access_memo", "")[:120], o.get("hours_memo", ""))
