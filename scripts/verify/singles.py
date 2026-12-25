#!/usr/bin/env python3
"""①広告リンクありの小規模ブランド（1〜2店舗）の公式照合をまとめて行う。
2026-12-25 に各公式サイトから取得した値を OFF に転記（取得HTMLは作業用フォルダ。robots.txt はいずれも店舗・料金ページを許可）
公式サイトを特定できなかったブランドは「照合できない」（比較サイト・レンタルスペース予約サイトは出典に使わない）
出力：docs/verify-2026/results/singles.csv
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
DATE = "2026-12-25"; W = Writer("singles", DATE); K = "①広告リンクあり"
OFF = {
 "/gyms/arisanfit/shibuya": {"url": "https://arisanfit.com/s-shibuya", "name": "渋谷店", "address": "東京都渋谷区道玄坂1丁目15-3 プリメーラ道玄坂612号室",
   "access": "JR渋谷駅 徒歩4分／渋谷マークシティ 徒歩30秒", "acc": [("渋谷", 4)], "hours": "9:00~22:00（木曜定休日）", "h": [9, 22], "closed_ok": lambda o: "木曜" in o,
   "plans": {4: 48400, 8: 88000}, "plan_memo": "公式は「月額44,000円（税込48,400円）」「月額80,000円（税込88,000円）」。通常価格は月額50,000円・100,000円（税抜）からの割引表記",
   "fee": (50000, "入会金50,000円→0円（12/28までの先着5名キャンペーン）"), "trial": (0, "体験セッション初回限定で無料（通常10,000円）"),
   "rental": None},
 "/gyms/lastyle/ikebukuro": {"url": "https://last-style.com/", "name": "池袋東口本店", "address": "東京都豊島区東池袋1-23-13 第一岡村ビル 2階・地下１階",
   "access": "JR 池袋駅 徒歩6分／東京メトロ有楽町線 池袋駅 徒歩6分／東京メトロ有楽町線 東池袋駅 徒歩6分", "acc": [("池袋", 6), ("東池袋", 6)],
   "hours": "平日 9:00～22:30／土日祝日 10:00～20:30（研修会等で休館の場合あり）", "h": [9, 22, 10, 20], "closed_ok": lambda o: True,
   "plans": None, "plan_memo": "公式の料金表は画像で、本文に書かれているのは「12回コース総額191,400円（税込）」のみ。当サイトの各プランは照合できない",
   "fee": None, "trial": None, "rental": "ウェア・シューズ・靴下・タオルは全て無料レンタル"},
 "/gyms/deatworkout/umeda": {"url": "https://deatworkout.com/access/", "name": "梅田店", "address": "大阪府大阪市北区堂山町15-4 梅田シティビラアクトⅢ 302号",
   "access": "梅田駅から徒歩8分・中崎町駅から徒歩5分", "acc": [("梅田", 8), ("中崎町", 5)], "hours": "11:00〜21:00（完全予約制）・定休日 不定休", "h": [11, 21], "closed_ok": lambda o: "不定休" in o,
   "plans": None, "plan_memo": "公式 /menu/ にコース料金の記載なし（体験メニューのみ）", "fee": None,
   "trial": (2980, "パーソナルトレーニング体験 1回60分 2,980円（通常6,000円）／3回トライアル体験 9,980円／カウンセリング30分 無料"), "rental": "ウェアは無料レンタル"},
 "/gyms/hakogym/nakasu": {"url": "https://hacogym.jp/fukuoka/nakasu", "name": "中洲店", "address": "福岡県福岡市博多区中洲5-1-1 三春堂ビル3F・4F",
   "access": "中洲川端駅より徒歩1分（3番出口）／天神駅より徒歩14分／博多駅より徒歩18分", "acc": [("中洲川端", 1)], "hours": "24時間", "h": None, "closed_ok": None,
   "plans": None, "plan_memo": "公式は月会費3,800円（税込4,180円）・入会金6,000円（税込6,600円）の24時間個室ジム", "fee": None, "trial": None, "rental": None},
}
NOSITE = {
 "exe": "公式サイトを特定できない（検索結果は比較サイトのみ）", "triplem": "公式サイトを特定できない（検索結果は比較サイトのみ）",
 "accept": "公式サイトを特定できない。同じ住所の施設はレンタルジム予約サイトに「ACCEPT」として掲載（パーソナルジムとしての公式情報は見当たらない）",
 "baysfit": "公式サイトを特定できない。比較サイト間でも所在地（馬車道・野毛山町・元町）が食い違う", "linou": "公式サイトを特定できない（検索結果は比較サイトのみ）",
 "racine": "公式サイトを特定できない（比較サイトに公式HPへのリンク表記はあるがURLを確認できない）",
 "vase": "公式サイトを特定できない。同じ住所の施設はレンタルスペース予約サイトに時間貸しジムとして掲載",
 "nine": "公式 www.ninegym.online の店舗は浜松葵東・浜松蒲・浜松大平台・浜松高林の4店で、当サイトの「浜松店（西浅田2-6-25）」は無い",
}
summary = {}
for path, v in sorted(stores().items()):
    br = path.split("/")[2]; nm = v.get("name", "")
    if br in NOSITE:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", "https://www.ninegym.online/" if br == "nine" else "", NOSITE[br]); summary[path] = "照合できない"; continue
    if path not in OFF: continue
    o = OFF[path]; src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if nm == o["name"] else "不一致", src)
    if not v.get("address"): W.add(path, nm, K, "住所（当サイト未掲載）", "", o["address"], "不一致", src, "当サイトに住所の記載なし")
    else:
        a1, a2 = norm(v["address"]), norm(o["address"]); core = addr_core(v["address"]) == addr_core(o["address"])
        W.add(path, nm, K, "住所", v["address"], o["address"], "一致" if a1 == a2 else "不一致", src, "番地は一致・建物名や階の表記が異なる" if a1 != a2 and core else "")
    ou = access_parts(v.get("access", "").replace("・", "\n"))
    if not v.get("access"): W.add(path, nm, K, "アクセス（当サイト未掲載）", "", o["access"], "不一致", src, "当サイトにアクセスの記載なし")
    else:
        same = [(a, b) for a, b in ou if any(a == x for x, _ in o["acc"])]
        j = "照合できない" if not ou else ("公式に記載なし" if not same else ("一致" if all((a, b) in o["acc"] for a, b in same) else "不一致"))
        extra = [a for a, b in ou if not any(a == x for x, _ in o["acc"])]
        W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    if not v.get("openingHours"): W.add(path, nm, K, "営業時間（当サイト未掲載）", "", o["hours"], "不一致", src, "当サイトに営業時間の記載なし")
    else:
        vt = [int(x.split(":")[0]) for x in re.findall(r"\d{1,2}:\d{2}", v["openingHours"])]
        ok = vt == o["h"] and o["closed_ok"](v["openingHours"])
        W.add(path, nm, K, "営業時間・定休日", v["openingHours"], o["hours"], "一致" if ok else "不一致", src)
    for p in v.get("pricePlans") or []:
        ours = f'{p["name"]}：{p["price"] if p["price"] is None else format(p["price"], ",")}円・{p.get("sessionCount")}回・{p.get("minutes")}分'
        n = int(p.get("sessionCount") or 0)
        if o["plans"] and n in o["plans"]: W.add(path, nm, K, "料金プラン", ours, f'月{n}回 {o["plans"][n]:,}円（税込）', "一致" if p["price"] == o["plans"][n] else "不一致", src, o["plan_memo"])
        else: W.add(path, nm, K, "料金プラン", ours, "", "照合できない" if "画像" in o["plan_memo"] else "公式に記載なし", src, o["plan_memo"])
    if not v.get("pricePlans"): W.add(path, nm, K, "料金（当サイト未掲載）", "", o["plan_memo"], "不一致", src, "当サイトに料金の記載なし")
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    if o["fee"]: W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), o["fee"][1], "一致" if fees == [o["fee"][0]] else "不一致", src)
    elif fees: W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), "", "公式に記載なし", src)
    if o["trial"] is not None: W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円', o["trial"][1], "一致" if str(v.get("trialPlan1Price")) == str(o["trial"][0]) else "不一致", src)
    if o["rental"]:
        for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
            hit = it in o["rental"] or (it == "ウェア" and "ウェア" in o["rental"])
            W.add(path, nm, K, "レンタル", f"{it}:{val}", o["rental"], ("一致" if val == "無料" else "不一致") if hit else "公式に記載なし", src)
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施")
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/singles.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(summary.values()), summary)
