#!/usr/bin/env python3
"""CHANCE GYM（/gyms/chancegym/*）の公式の値を書き写す（区分③やり直し）。
公式：chance-gym.com/<店>/（店舗TOPに 価格・お支払い方法・体験・アクセス がある）。
・回数券 10回95,000円／20回174,000円／30回240,000円、ボディメイクフルサポートコース 16回274,000円〜96回1,332,000円（税込・トレーニング55分）。中目黒店・新宿店で同じ
・入会金22,000円（税込）。体験 通常11,000円 → いまなら無料
・支払い：クレジットカードを用いた分割払い（一括〜24回）。対応カードは画像のみ（文字なし）
・五反田店は公式の店舗一覧（中目黒店・新宿店・心斎橋店）に無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://chance-gym.com/"
def rd(k): return " | ".join(text(open(os.path.join(SRC, "pages", f"chance-gym_com_{k}_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
T = {k: rd(k) for k in ("nakameguro", "shinjuku")}
num = lambda x: int(x.replace(",", ""))
def seg(s): return s[s.find("| PRICE | PRICE |"):s.find("| TRAINER | TRAINER |")]
def seg2(s): return re.sub(r"(中目黒|新宿)店 価格", "", seg(s))
assert seg2(T["nakameguro"]) == seg2(T["shinjuku"])
P = seg(T["shinjuku"])
PL = []
for c, per, tot in re.findall(r"\| (\d+)回 \| \(税込\)@1回¥([\d,]+) \| ¥([\d,]+)(?= \|)", P):
    PL.append({"label": f"回数券 {c}回 ¥{tot}（税込・@1回¥{per}・トレーニング55分・有効期限6ヶ月）", "count": int(c), "minutes": 55, "price": num(tot)})
for per, c, valid, tot in re.findall(r"\| (\d+ヶ月)/(\d+)回 \| (初回から\d+ヶ月間有効) \| ([\d,]+)円 \| \(税込\)", P):
    PL.append({"label": f"ボディメイクフルサポートコース（食事管理付き）{per}/{c}回 {tot}円（税込・トレーニング55分・{valid}）", "count": int(c), "minutes": 55, "price": num(tot)})
assert len(PL) == 10, PL
assert "※別途入会金22,000円（税込）が発生します" in P and "体験 通常 | 11,000円 | → いまなら無料" in T["shinjuku"] and "体験 通常 | 11,000円 | → いまなら無料" in T["nakameguro"]
names = re.search(r"店舗一覧 \| (\S+店) \| (\S+店) \| (\S+店) \|", T["shinjuku"]).groups()
out = {"brand": "chancegym", "list_url": B, "common": {
    "plans": PL,
    "fee": {"text": "別途入会金22,000円（税込）", "prices": [22000]},
    "trial": {"text": "体験 通常11,000円 → いまなら無料", "prices": [11000, 0]},
    "payment": {"text": "クレジットカードを用いた分割払い（お支払い回数は一括〜24回払い）。※月額制のコースの場合、分割払いはご利用いただけません", "kinds": ["クレジットカード", "分割・ローン"],
                "memo": "「こちらのカードに対応しています。」の対応カードは画像のみで文字の記載なし"},
    "rental": {"text": "サービス内容：ウェア・タオルレンタル／シューズ貸し出し（料金の記載なし）", "items": {"ウェア": "あり", "タオル": "あり", "シューズ": "あり"}},
    "campaign": {"text": "体験 通常11,000円 → いまなら無料", "until": None}},
    "stores": {}}
MAP = {"/gyms/chancegym/nakameguro": "nakameguro", "/gyms/chancegym/shinjuku": "shinjuku"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/chancegym.json"), encoding="utf-8"))["stores"]):
    if p not in MAP:
        out["stores"][p] = {"status": "closed", "src": B, "evidence": "公式の店舗一覧：" + "・".join(names),
                            "memo": "公式の各店舗ページのメニュー「店舗一覧」（中目黒店・新宿店・心斎橋店）に五反田店が無い。保存したページに五反田の記載なし。閉店の告知は未確認（2026-12-25確認）"}
        continue
    k = MAP[p]; s = T[k]; u = B + k + "/"
    m = re.search(r"ACCESS \| アクセス \| CHANCE GYM (\S+店) \| 住所： \| 〒[\d\-]+ (.+?) \| アクセス： \| (.+?) \| TEL： \| [\d\-]+ \| 営業時間： \| (.+?) \|", s)
    o = {"src": u, "price_src": u, "trial_src": u, "name": m.group(1), "address": m.group(2), "access": re.sub(r"\s+", "／", m.group(3).strip()) if "：" in m.group(3) else m.group(3),
         "hours": m.group(4), "closed": None}
    o["campaign"] = dict(out["common"]["campaign"], src=u)
    if k == "shinjuku": o["access_memo"] = "公式の表記は「西武新宿駅：徒歩1」（「分」なし）。同じページの本文は「西武新宿駅徒歩1分・新宿駅東口徒歩8分」"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/chancegym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL: print(q["label"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("evidence", ""))
