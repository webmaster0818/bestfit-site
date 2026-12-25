#!/usr/bin/env python3
"""FIT JAEMI 区分②（弁天町・姫島・西九条・塚本）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：fitjaemi.jp（店舗ページ /access/<店>/ に 住所・営業時間・定休日・店舗MAP（駅からの道のり）・料金プラン）
・料金（店舗ページ「料金プラン」と /menu/ 料金表。税込）：パーソナル30/60/90分・ペア30/60/90分（会員／ビジター）、2ヶ月集中ボディメイク（週1回・週2回）、VIP、キッズ・シニア
  会員料金は会費15,000円（1回限り）が必要
・入会金：/menu/「¥0-（※キャンペーン期間中につき、入会金は無料）」、店舗ページ「入会金や事務手数料、継続費用も一切不要」
・体験：体験トレーニング（90分）5,000円・無料カウンセリング（30分）。同日に両方は不可
・支払い：設備表に「電子決済 ◯」だけ（手段の記載なし）→ None
・レンタル：記載なし（持ち物：動きやすい服装・室内用シューズ・飲み物。室内シューズは無くてもOK）→ None
・弁天町店：冒頭「弁天町駅・朝潮橋駅から徒歩10分」と店舗MAP「朝潮橋駅から850m 自転車5分」が公式の中で食い違う → hold
使い方：python3 scripts/verify/off2_fitjaemi.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://fitjaemi.jp"; MENU = f"{B}/menu/"; LIST = f"{B}/access/"
cfg = json.load(open(os.path.join(ROOT, "docs/verify-2026/config/fitjaemi_g2.json"), encoding="utf-8"))
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
def page(u): return " | ".join(text(open(os.path.join(SRC, "pages", fn(u) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def yen(x): return int(x.replace(",", ""))
mn = page(MENU)
assert "入会金 | ¥0- | ※キャンペーン期間中につき、入会金は無料となっております。" in mn and "体験トレーニング（90分） | ¥5,000-" in mn and "会費 | ¥15,000-（1回限りのお支払い） | 不要" in mn
out = {"brand": "fitjaemi", "checked": "2026-12-25", "list_url": LIST, "common": {
    "price_src": MENU,
    "fee": {"text": "入会金 ¥0（キャンペーン期間中につき無料）。店舗ページに「入会金や事務手数料、継続費用も一切不要」", "prices": [0]},
    "trial": {"text": "体験トレーニング（90分）5,000円（税込）／無料カウンセリング（30分）0円。無料カウンセリング後の有料体験は不可（どちらかを選ぶ）", "prices": [5000], "src": MENU}, "trial_src": MENU,
    "payment": None, "payment_memo": "店舗ページの設備表に「電子決済 ◯」とあるだけで、使える手段（カード・QRなど）の記載なし",
    "rental": None, "rental_memo": "レンタルの記載なし。持ち物：伸縮性のある動きやすい服装・室内用シューズ・飲み物（室内シューズは無くてもOK）",
    "plans_note": "会員料金は会費15,000円（1回限りの支払い）が必要。ビジター料金は会費不要"}, "stores": {}}
PL = None
for p, u in sorted(cfg["stores"].items()):
    s = page(u)
    m = re.search(r"\| 〒[\d-]+ \| (.+?) \| 電話番号：.+? \| 営業時間：(.+?) \| 定休日：(.+?) \|", s)
    addr, hrs, cl = m.groups()
    nm = re.search(r"ならFIT JAEMI \| 店舗一覧 \| (\S+?店) \| (.+?) \|", s)
    head_acc = re.sub(r"の$", "", nm.group(2))  # 姫島：「姫島駅から徒歩6分の｜ピラティス&…」の見出し
    mp = re.search(r"\| 店舗MAP \| (.+?) \| 料金表 \|", s)
    if mp: route = mp.group(1)
    else:  # 西九条：MAP の後に駅の行が並ぶ
        route = re.search(r"\| MAP \| (.+?) \| (?:ACCESS|料金表) \|", s).group(1)
    route = re.sub(r"\s*\|\s*(?=“|”|から)", "", route)   # 「“ | 駅 | ”から…」「” | から…」を1つにつなぐ
    route = re.sub(r"“\s*\|\s*", "“", route)
    rparts = [re.sub(r"\s+", " ", x).strip() for x in route.split(" | ") if x.strip()]
    acc = head_acc + "／（店舗MAP）" + "／".join(rparts)
    # 料金（店舗ページの表）
    pl = []
    for mi, a, b in re.findall(r"\| (30|60|90)分 \| ([\d,]+)円 \| ([\d,]+)円", "| " + re.search(r"パーソナルトレーニング \| 時間 \| 会員料金 \| ビジター料金 \| (.+?) \| ペアトレーニング", s).group(1)):
        pl += [{"label": f"パーソナルトレーニング（{mi}分）会員 {a}円（税込・会費15,000円が別途1回）", "count": 1, "minutes": int(mi), "price": yen(a)},
               {"label": f"パーソナルトレーニング（{mi}分）ビジター {b}円（税込）", "count": 1, "minutes": int(mi), "price": yen(b)}]
    for mi, a, b in re.findall(r"\| (30|60|90)分 \| ([\d,]+)円 \| ([\d,]+)円", "| " + re.search(r"ペアトレーニング \| ご家族やご友人と、2人で受けられるトレーニングです。 \| 時間 \| 会員料金/2人料金 \| ビジター料金/2人料金 \| (.+?) \| その他トレーニングメニュー", s).group(1)):
        pl += [{"label": f"ペアトレーニング（{mi}分・2人料金）会員 {a}円（税込・会費15,000円が別途1回）", "count": 1, "minutes": int(mi), "price": yen(a)},
               {"label": f"ペアトレーニング（{mi}分・2人料金）ビジター {b}円（税込）", "count": 1, "minutes": int(mi), "price": yen(b)}]
    for n, a, b in re.findall(r"\| (VIPコース|2ヶ月集中ボディメイクコース（週2回）|2ヶ月集中ボディメイクコース（週1回）|キッズトレーニング（60分）|シニアトレーニング（60分）) \| ([\d,]+)円 \| ([\d,]+)円", s):
        mins = 60 if "60分" in n else None; c = 1 if mins else None
        pl += [{"label": f"{n} 会員 {a}円（税込・会費15,000円が別途1回）", "count": c, "minutes": mins, "price": yen(a)},
               {"label": f"{n} ビジター {b}円（税込）", "count": c, "minutes": mins, "price": yen(b)}]
    assert len(pl) == 22, (u, len(pl))
    for q in pl:  # 同じ金額・分数のプランが別の種類にある（ペア会員60分＝パーソナルビジター60分 7,700円）ので、種類と会員／ビジターで対応させる
        kind = "ペア" if q["label"].startswith("ペア") else "パーソナル" if q["label"].startswith("パーソナル") else re.escape(re.sub(r"[（(].*$", "", q["label"].split(" ")[0]))
        q["name_re"] = f"^(?=.*{kind})(?=.*{'会員' if ' 会員 ' in q['label'] or ')会員 ' in q['label'] or '）会員 ' in q['label'] else 'ビジター'})"
    assert "体験トレーニング | 90分 | 5,000円" in s and "※表示価格はすべて税込です。" in s and "入会金や事務手数料、継続費用も一切不要" in s
    if PL is None: PL = pl
    assert pl == PL, u  # 4店とも同じ料金表
    o = {"src": u, "price_src": u, "name": nm.group(1), "address": addr.replace("\u3000", " "), "access": acc, "hours": hrs, "closed": cl}
    if p.endswith("bententyo"):
        o["access_memo"] = "公式の中でアクセスが食い違う：店舗ページ冒頭「弁天町駅・朝潮橋駅から徒歩10分」／同じページの店舗MAP「大阪メトロ“朝潮橋駅”から850m 自転車5分」（弁天町駅は600m 徒歩10分で同じ）"
        o["hold"] = "公式の中でアクセスが食い違う（朝潮橋駅：冒頭は徒歩10分、店舗MAPは850m 自転車5分）"
    out["stores"][p] = o
out["common"]["plans"] = PL
# tomomi-2 1585979907844866119：アクセスの一部だけが食い違うときは、食い違う駅だけを外して公開候補（①〜③共通）。弁天町は2か所とも同じ「弁天町駅から徒歩10分」だけを載せ、朝潮橋駅は書かない
_o = out["stores"].get("/gyms/fitjaemi/bententyo")
if _o and (_o.get("hold") or "").startswith("公式の中でアクセスが食い違う"):
    _o.pop("hold"); _o["access_memo"] = (_o.get("access_memo", "") + "　→ 食い違う朝潮橋駅は外し、2か所とも同じ「弁天町駅から徒歩10分」だけを載せる").strip()
    _o["access"] = "弁天町駅から徒歩10分"
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/fitjaemi.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p, o)
for q in PL: print(q["label"], q["price"])
