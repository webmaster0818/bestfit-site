#!/usr/bin/env python3
"""BREAKS（/gyms/breaks/nakameguro）の公式の値を書き写す（区分③やり直し）。
公式：breaks.fit（/store-information/access/ 住所・アクセス・営業時間・定休日、/trainingcourse-price/ 料金、/terms/ 会員利用規約＝支払い方法・1回の時間）。
・30日回数券 4回28,600円／8回52,800円、期限なし回数券 4回37,400円／8回70,400円／16回132,000円／24回184,800円、スポット 60分11,000円／90分16,500円（税込）
・1回：トレーニング50分（着替え・ストレッチ含めトータル60分）。入会金33,000円（体験後7日以内の入会で0円）。初回体験0円
・支払い：現金、クレジットカード、PayPay、口座振替（規約第3条）。持ち物は服装・室内シューズ・タオル（レンタルの記載なし。シューズ・ウェアのお預かりは無料）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://breaks.fit/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("breaks_fit_store-information_access_.html"); pr = rd("breaks_fit_trainingcourse-price_.html"); tm = rd("breaks_fit_terms_.html"); top = rd("breaks_fit_.html")
m = re.search(r"＜住所＞ \| 〒[\d-]+ \| (.+?) \| ＜営業時間＞ \| (.+?) \| ＜定休日＞ \| (.+?) \|", ac)
acc = "／".join(f"{a} {b}" for a, b in re.findall(r"\| ([^|]+?駅) \| (徒歩\d+分)", ac[:ac.find("Google マップ")]))
def num(x): return int(x.replace(",", ""))
PL = []
s30 = pr[pr.find("30日回数券 | 定期的に"):pr.find("自分のペースで通いたい方")]
PL += [{"label": f"30日回数券 {c}回 {p}円（購入日から30日間有効・1回50分）", "count": int(c), "minutes": 50, "price": num(p)} for c, p in dict.fromkeys(re.findall(r"\| (\d+)回 \| ([\d,]+)円 \| [\d,]+円", s30))]
sn = pr[pr.find("期限なし回数券 | 仕事や"):pr.find("必要なときだけ利用したい方")]
PL += [{"label": f"期限なし回数券 {c}回 {p}円（有効期限なし・1回50分）", "count": int(c), "minutes": 50, "price": num(p)} for c, p in re.findall(r"\| (\d+)回 \| ([\d,]+)円 \| [\d,]+円", sn)]
ss = pr[pr.find("スポット利用 | 回数券を購入せず"):pr.find("※料金はすべて税込です。")]
PL += [{"label": f"スポット利用 {mn}分 {p}円", "count": 1, "minutes": int(mn), "price": num(p)} for mn, p in re.findall(r"\| (\d+)分 \| ([\d,]+)円", ss)]
assert len(PL) == 8, PL
pay = re.search(r"お支払い方法は、(.+?)です。", tm).group(1)
assert "入会金 | 33,000円 | 体験後7日以内のご入会で 0円" in pr and "初回体験 | 0円" in pr and "トレーニングは1回50分で、着替えやストレッチなどを含めトータル60分となります。" in tm
assert "運動できる服装、室内用シューズをご持参ください" in top
o = {"src": B + "store-information/access/", "name_memo": "公式は1店舗のみで店名は「パーソナルジム BREAKS」（支店名なし）。店名の照合はしない",
     "address": m.group(1), "access": acc, "hours": m.group(2), "closed": m.group(3)}
out = {"brand": "breaks", "list_url": B + "store-information/", "common": {"price_src": B + "trainingcourse-price/", "plans": PL,
    "fee": {"text": "入会金33,000円（体験後7日以内のご入会で0円）", "prices": [33000, 0], "fix": "33,000円を主にし、「体験後7日以内のご入会で0円」を添える"},
    "trial": {"text": "初回体験0円（入会しなくても0円）", "prices": [0], "src": B + "trainingcourse-price/"},
    "payment": {"text": pay + "（会員利用規約 第3条）", "kinds": ["現金", "クレジットカード", "PayPay", "口座振替"], "src": B + "terms/"},
    "rental": {"text": "持ち物：運動できる服装・室内用シューズ・タオル（レンタルの記載なし。会員はシューズ・ウェアを無料でお預かり）", "items": {"ウェア": "レンタル不可", "シューズ": "レンタル不可", "タオル": "レンタル不可"}, "src": B}},
    "stores": {"/gyms/breaks/nakameguro": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/breaks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, pay); [print(q["label"]) for q in PL]
