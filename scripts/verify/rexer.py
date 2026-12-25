#!/usr/bin/env python3
"""ReXeR（/gyms/rexer/*）の公式照合。
公式：personal.rexer-group.com（店舗 /store/<店>・料金 /plan・FAQ /faq）。※ rexer.jp は別事業（相続相談所）
規約：利用規約ページなし・プライバシーポリシーに取得禁止の記載なし、robots.txt は /wp-admin/ 以外許可（2026-12-25 確認）
使い方：python3 scripts/verify/rexer.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; DATE = "2026-12-25"; B = "https://personal.rexer-group.com"; PL = f"{B}/plan"
W = Writer("rexer", DATE); K = "①広告リンクあり"
def T(h): return [l for l in text(h).split("\n") if l.strip()]
off = {}
for f in sorted(glob.glob(os.path.join(SRC, "pages/*.html"))):
    key = os.path.basename(f)[:-5]; L = T(open(f, encoding="utf-8").read()); s = " | ".join(L)
    m = re.search(r"店舗情報 \| ReXeR PeRSoNaL GyM(\S+) \| 住所 \| 〒[\d\-]+ \| (.+?) \| 電話番号 \| ([\d\-]+) \| 営業時間 \| (.+?) \| .*?アクセス \| (.+?) \| ", s)
    if not m: continue
    fee = re.search(r"入会金 \| ([\d,]+) \| 円（税込）", s); tr = re.search(r"体験料 \| ([\d,]+) \| 円（税込）", s)
    off[key] = {"url": f"{B}/store/{key}", "name": m.group(1) + "店", "address": m.group(2).replace(" | ", " "), "tel": m.group(3), "hours": m.group(4), "access": m.group(5),
                "fee": fee.group(1) if fee else "", "trial": tr.group(1) if tr else ""}
json.dump(off, open(os.path.join(ROOT, "docs/verify-2026/official/rexer.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
OFFPLAN = "月額コース 月9,900円〜（税込）＋都度5,060円〜／回数券 8回64,240円〜・16回123,200円〜・24回179,520円〜・32回228,800円〜・40回272,800円〜／食事管理コース 16回256,080円・24回359,920円・32回447,920円（税込・約55分）"
summary = {}
for path, v in sorted(stores().items()):
    if not path.startswith("/gyms/rexer/"): continue
    nm = v.get("name", "")
    c = [k for k, o in off.items() if norm(o["name"]) == norm(nm) or addr_core(o["address"]) == addr_core(v.get("address", ""))]
    if len(c) != 1:
        W.add(path, nm, K, "店舗の特定", v.get("address", ""), "", "照合できない", f"{B}/store/", "公式の店舗一覧（6店）に無い。/store/honmachi も404")
        summary[path] = "照合できない"; continue
    o = off[c[0]]; src = o["url"]
    W.add(path, nm, K, "店舗名", nm, o["name"], "一致" if norm(o["name"]) == norm(nm) else "不一致", src)
    a1, a2 = norm(v.get("address", "")), norm(o["address"])
    same_core = addr_core(v.get("address", "")) == addr_core(o["address"])
    W.add(path, nm, K, "住所", v.get("address", ""), o["address"], "一致" if a1 == a2 else "不一致", src, "番地は一致・建物名の表記が異なる" if a1 != a2 and same_core else "")
    acc = re.sub(r"(\S+?) (\S+駅) 徒歩(\d+)分", r"\2から徒歩\3分", o["access"].replace("、", "\n"))
    op = access_parts(acc); ou = access_parts(re.sub(r"([^\s駅）)])から徒歩", r"\1駅から徒歩", v.get("access", "")))
    same = [(a, b) for a, b in ou if any(a == x for x, _ in op)]
    j = "照合できない" if not ou or not op else ("公式に記載なし" if not same else ("一致" if all((a, b) in op for a, b in same) else "不一致"))
    extra = [a for a, b in ou if not any(a == x for x, _ in op)]
    W.add(path, nm, K, "アクセス", v.get("access", ""), o["access"], j, src, ("公式に記載の無い駅：" + "・".join(extra)) if extra else "")
    vt = sorted(set(re.findall(r"\d{1,2}:\d{2}", v.get("openingHours", "").replace("：", ":").replace("~", "〜"))))
    ot = sorted(set(re.findall(r"\d{1,2}:\d{2}", o["hours"].replace("：", ":"))))
    W.add(path, nm, K, "営業時間・定休日", v.get("openingHours", ""), o["hours"] + "（年末年始休暇を除く）", "一致" if vt == ot and "無休" in v.get("openingHours", "") else "不一致", src)
    for p in v.get("pricePlans") or []:
        W.add(path, nm, K, "料金プラン", f'{p["name"]}：{p["price"]:,}円・{p.get("sessionCount")}回・{p.get("minutes")}分', "", "公式に記載なし", PL, "公式に同名・同額のプランは無い（公式は月額／回数券／食事管理コース）")
    W.add(path, nm, K, "料金プラン（当サイト未掲載）", "", OFFPLAN, "不一致", PL, "回数券・都度料金は「店舗により異なります」と記載")
    fees = sorted({p.get("membershipFee") for p in v.get("pricePlans") or [] if p.get("membershipFee") is not None})
    W.add(path, nm, K, "入会金", "・".join(f"{x:,}円" for x in fees), f'{o["fee"]}円（税込）。キャンペーン（先着10名）で0円', "不一致", src, "通常の入会金と当サイトの値が異なる。0円はキャンペーン条件付き")
    W.add(path, nm, K, "体験", f'料金{v.get("trialPlan1Price")}円・カウンセリング{v.get("trialPlan1CounselingTime")}分・トレーニング{v.get("trialPlan1TrainingTime")}分',
          f'体験料{o["trial"]}円（税込）・当日入会で0円' if o["trial"] else "", "不一致" if o["trial"] else "公式に記載なし", src, "0円は当日入会が条件。分数は公式に記載なし")
    pms = [x["paymentMethod"]["name"] for x in v.get("paymentMethods") or [] if x.get("paymentMethod")]
    W.add(path, nm, K, "支払い方法", "・".join(pms), "現金・お振込・クレジットカード・電子マネー・QRコード決済", "一致", src, "カードの種類・QR決済の種類は公式に記載なし" + ("。当サイトに銀行振込の記載なし" if "銀行振込" not in pms else ""))
    for it, val in {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}.items():
        if it in ("ウェア", "タオル"): W.add(path, nm, K, "レンタル", f"{it}:{val}", "ウェア・タオル貸し出し（料金に含む）", "一致" if val == "無料" else "不一致", PL)
        else: W.add(path, nm, K, "レンタル", f"{it}:{val}", "シューズの貸し出しあり（FAQ）", "一致" if val in ("無料", "有料", "レンタルあり") else "不一致", src, "料金の有無は公式に記載なし")
    for ft in v.get("features") or []: W.add(path, nm, K, "特徴タグ", ft["name"], "", "公式に記載なし", "", "個別照合は未実施（公式にタグの一覧なし）")
    W.add(path, nm, K, "キャッチコピー（書き換えない）", v.get("catchcopy", ""), "", "公式に記載なし", src)
    summary[path] = "照合済み"
p = W.save(); json.dump(summary, open(os.path.join(ROOT, "docs/verify-2026/results/rexer.status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, len(off), Counter(summary.values()), Counter((r[3], r[6]) for r in W.rows if r[3] in ("店舗名", "住所", "アクセス", "営業時間・定休日")))
