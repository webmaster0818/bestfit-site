#!/usr/bin/env python3
"""チキンジム（/gyms/chicken/*）の公式の値を書き写す（区分③やり直し）。
公式：chicken-gym.jp（「サイト概要」1ページ）。料金・プラン（月額制・1回50分）と店舗一覧（池袋店の住所のみ）
・店舗一覧は池袋店だけ。町田・岡山・心斎橋はサイトに無い。池袋店もアクセス・営業時間・定休日の記載なし
・入会金¥35,000、2回/月¥18,900・4回/月¥29,700・6回/月¥39,600（税込・税別の表記なし）
・レンタル品（ウェア・シューズ・靴下）はプランに含まれる。体験の料金・支払い方法の記載なし（「無料カウンセリング」の予約→初回来店で「カウンセリング＆トレーニングを体験」）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://chicken-gym.jp/"
s = " | ".join(text(open(os.path.join(SRC, "pages", "chicken-gym_jp_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def P(label, cnt, price, needle):
    assert needle in s, needle
    return {"label": label, "count": cnt, "minutes": 50, "price": price, "memo": "税込・税別の表記なし"}
assert "月額制プラン（パーソナルトレーニング 1回50分） | 入会金 | ¥35,000" in s
PL = [P("月額制プラン 2回 / 月 ¥18,900（1回あたり ¥9,450・1回50分）", 2, 18900, "2回 / 月 | ¥18,900 | 1回あたり ¥9,450"),
      P("月額制プラン 4回 / 月 ¥29,700（1回あたり ¥7,425・1回50分）", 4, 29700, "4回 / 月 | ¥29,700 | 1回あたり ¥7,425"),
      P("月額制プラン 6回 / 月 ¥39,600（1回あたり ¥6,600・1回50分）", 6, 39600, "6回 / 月 | ¥39,600 | 1回あたり ¥6,600")]
assert "プランに含まれるもの | 体組成測定 | 食事サポート | レンタル品（ウェア・シューズ・靴下）" in s
sh = s[s.find("SHOPS | 店舗一覧"):s.find("会社概要")]
LS = {m.group(1): m.group(2) for m in re.finditer(r"\| (\S+店) \| 住所 \| 〒[\d\-]+ (.+?)(?= \||$)", sh)}
assert list(LS) == ["池袋店"], LS
out = {"brand": "chicken", "list_url": B, "common": {"price_src": B, "plans": PL,
    "fee": {"text": "入会金 ¥35,000（税込・税別の表記なし）", "prices": [35000], "memo": "税込・税別の表記なし"},
    "trial": None, "trial_src": B, "payment": None, "payment_src": B,
    "rental": {"text": "プランに含まれるもの：レンタル品（ウェア・シューズ・靴下）", "items": {"ウェア": "無料", "シューズ": "無料"}, "src": B}, "rental_src": B},
    "stores": {}}
NAME = {"machida": "町田店", "okayama": "岡山店", "shinsaibashi": "心斎橋店"}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/chicken.json"), encoding="utf-8"))["stores"]):
    k = p.split("/")[-1]
    if k != "ikebukuro":
        out["stores"][p] = {"status": "closed", "src": B, "evidence": "公式の店舗一覧：" + "・".join(LS),
                            "memo": "公式サイト（chicken-gym.jp・1ページのみ）の店舗一覧は池袋店だけで、" + NAME[k] + "の記載が無い。閉店の告知も無い（2026-12-25確認）"}; continue
    out["stores"][p] = {"src": B, "name": "池袋店", "address": LS["池袋店"], "access": "", "hours": "", "closed": None,
                        "hours_memo": "公式に池袋店のアクセス・営業時間・定休日の記載なし（店舗一覧は住所のみ）"}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/chicken.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("evidence", ""))
