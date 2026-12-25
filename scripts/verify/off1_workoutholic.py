#!/usr/bin/env python3
"""WORKOUTHOLIC（/gyms/workoutholic/*）の公式の値を書き写す（区分①やり直し）。
公式：workoutholic.tokyo。店舗ページ /locations/<店>/（営業時間・定休・住所・最寄り駅・料金の要点）、料金 /price/、よくある質問 /faq/。
・3店とも店舗ページの「料金と体験の要点」は同じ金額（2026-12-25確認）。料金・入会金・体験・支払い・レンタルは common
使い方：python3 scripts/verify/off1_workoutholic.py <保存先>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://workoutholic.tokyo"; PR = f"{B}/price/"; FAQ = f"{B}/faq/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def rd(u): return " | ".join(l.strip() for l in text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8").read()).split("\n") if l.strip())
def yen(x): return int(x.replace(",", "").replace("¥", ""))

pr = rd(PR); fq = rd(FAQ)
PL = []
# 1:1パーソナル（30分・60分の月額定額、60分回数券）
a = pr.index("| 30分 | 月額定額制 |"); b = pr.index("| 60分 | 月額定額制（1人あたり） |")
seg = pr[a:b]
for mn, kind, body in re.findall(r"\| (30|60)分 \| (月額定額制|回数券)(?= \|)(.*?)(?=\| (?:30|60)分 \| |$)", seg + "| 60分 | ", re.S):
    for cnt, price in re.findall(r"\| (?:月)?(\d+)回 \|(?: 人気 \|)? 【\d+分／回[^】]*?】 \| (¥[\d,]+)", body.replace(" | ・ | ", "・").replace(" | 有効期限あり】", "・有効期限あり】")):
        lab = f"{mn}分パーソナル {kind} {'月' if kind == '月額定額制' else ''}{cnt}回 {yen(price):,}円（税込{'/月' if kind == '月額定額制' else ''}）"
        PL.append({"label": lab, "count": int(cnt), "minutes": int(mn), "price": yen(price)})
m = re.search(r"通い放題 \| 【各店舗25名限定】 \| 1〜2ヶ月目 \| (¥[\d,]+) \| /月 \| 3ヶ月目から \| (¥[\d,]+) \| /月 \| （税込・条件付き）1日1回まで", seg)
PL.append({"label": f"30分パーソナル 通い放題 1〜2ヶ月目 {yen(m.group(1)):,}円/月（3ヶ月目から{yen(m.group(2)):,}円/月・税込・条件付き・1日1回まで・各店舗25名限定）", "count": None, "minutes": 30, "price": yen(m.group(1))})
# ペアパーソナル（1人あたり）
pseg = pr[b:pr.index("| 50分 | 料金プラン |")]
for kind, body in re.findall(r"\| 60分 \| (月額定額制|回数券)（1人あたり）(?= \|)(.*?)(?=\| 60分 \| |$)", pseg + "| 60分 | ", re.S):
    for cnt, price, tot in re.findall(r"\| (?:月)?(\d+)回 \|(?: 人気 \|)? 【60分／回[^】]*?】 \| (¥[\d,]+) .*?2人合計 (¥[\d,]+)", body.replace(" | ・ | ", "・")):
        PL.append({"label": f"ペアパーソナル 60分 {kind} {'月' if kind == '月額定額制' else ''}{cnt}回 1人あたり{yen(price):,}円（2人合計{yen(tot):,}円・税込）", "count": int(cnt), "minutes": 60, "price": yen(price)})
assert len(PL) == 11, [q["label"] for q in PL]
assert "体験料金 | 【30分／60分】 | ¥2,200／¥5,500 | ¥0 | 入会金 | ¥22,000 | ¥0 | （税込・当日入会の場合）" in pr
assert "お支払いはクレジットカードのみ（その他要相談）" in pr
pay_faq = re.search(r"支払い方法は何がありますか？ \| A \| (.+?) \| Q", fq).group(1)
assert "通い放題のウェア・タオルは1回300円（セット）です。ご持参の場合は0円です。" in pr

common = {
    "price_src": PR, "plans": PL,
    "fee": {"text": "入会金 22,000円（税込）。当日入会の場合0円", "prices": [22000, 0], "src": PR},
    "trial": {"text": "体験料金【30分／60分】2,200円／5,500円（税込）。当日入会の場合0円。60分の体験は30分のカウンセリングと30分のトレーニング", "prices": [5500, 2200, 0], "src": PR,
              "memo": "よくある質問にはストレッチ初回体験4,400円もある（ストレッチは対象外）"},
    "payment": {"text": "お支払いはクレジットカードのみ（その他要相談）。よくある質問：" + pay_faq, "kinds": ["クレジットカード"], "src": PR},
    "rental": {"text": "トレーニングウェア・靴下・シューズ・ミネラルウォーター・タオル・プロテインは無料（30分パーソナルの通い放題のみ、ウェア・タオルは1回300円（セット）、持参なら0円）",
               "items": {"ウェア": "無料", "シューズ": "無料", "タオル": "無料"}, "src": FAQ},
}
MAP = {"/gyms/workoutholic/tamachi": "mita", "/gyms/workoutholic/shimokitazawa": "shimokitazawa", "/gyms/workoutholic/yokohama": "yokohama"}
lst = rd(f"{B}/locations/")
out = {"brand": "workoutholic", "checked": "2026-12-25", "list_url": f"{B}/locations/", "common": common, "stores": {}}
for p, k in MAP.items():
    u = f"{B}/locations/{k}/"; s = rd(u)
    m = re.search(r"\| 営業時間 \| (\S+) \| (\S+) \| 電話番号 \| ([\d\-]+) \| 住所 \| 〒[\d\-]+ (.+?) \| 最寄り駅 \| (.+?) \| \S+エリアからのアクセス", s)
    st = {}
    for line, sta, ex, mi in re.findall(r"(\S+) \| (\S+駅) \| (\S+) \| 徒歩 \| (\d+) \| 分", m.group(5)):
        st.setdefault((sta, ex, mi), []).append(line)
    acc = "／".join(f"{sta} {ex} 徒歩{mi}分（{'・'.join(ls)}）" for (sta, ex, mi), ls in st.items())
    nm = re.search(r"WORKOUTHOLIC ?(\S+店)", s).group(1)
    sm = re.search(r"料金と体験の要点 \| (.+?) \| くわしい料金は", s).group(1)
    assert "月4回 30,000円／月8回 52,000円" in sm and "8回 72,000円／16回 136,000円" in sm and "（5,500円）" in sm and "22,000円" in sm, sm
    assert nm in lst
    out["stores"][p] = {"src": u, "name": nm, "address": m.group(4), "access": acc, "hours": m.group(1), "closed": m.group(2)}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official1/workoutholic.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["count"], q["minutes"], q["price"])
for p, o in out["stores"].items(): print(p, o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
