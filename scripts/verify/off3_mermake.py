#!/usr/bin/env python3
"""メルメイク（/gyms/mermake/*）の公式の値を書き写す（区分③やり直し）。
公式：mermake.co.jp。店舗ページ /f-fukuoka/（西新店）・/n-f-nagoya/（女性専用・名古屋駅店【パーソナルジム】）・/n-fusimi/（伏見店【パーソナルジム】）、
/menu/（パーソナル料金）、/menu-pilates/（ピラティス料金）、/faq/（分割払い）。
・/gyms/mermake/nagoya は当サイト名「女性専用・名古屋駅店」。config の自動割当（/n-meieki/＝名駅店）を /n-f-nagoya/ に直した
・コース（ショート50分／クイック75分／スタンダード100分 × 2〜4ヶ月）は「税抜計算＝○円（税込○円）」の表記。price は税込
・入会金 通常33,000円 → カウンセリング時にご入会で無料（キャンペーン）
・パーソナルの体験料金の記載なし（無料カウンセリングのみ）。ピラティスの体験50分5,500円（当日入会で0円）は別メニュー
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://mermake.co.jp/"
def rd(k): return " | ".join(text(open(os.path.join(SRC, "pages", f"mermake_co_jp_{k}_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
mn = rd("menu"); mp = rd("menu-pilates"); fq = rd("faq")
num = lambda x: int(x.replace(",", ""))
PL = []
m = re.search(r"週1～2回×30分（全16回） \| 月々 \| ([\d,]+) \| 円（税込） \| 2ヵ月食事サポート付き", mn)
PL.append({"label": f"超時短！30分コース 週1～2回×30分（全16回）月々{m.group(1)}円（税込）・2ヵ月食事サポート付き", "count": None, "minutes": 30, "price": num(m.group(1)),
           "memo": "公式は月々の金額。キャンペーン欄に「時短30分コース（全16回・2ヵ月）…総額：98,450円」"})
for mins, nm, body in re.findall(r"(\d+)min\. \| (ショートコース|クイックコース|スタンダードコース) \| (.+?)(?= \| \d+min\. | \| 継続コース)", mn):
    for per, c, txt in re.findall(r"(\dヶ月) \| 回数： \| (\d+)回 \| 価格： \| (.+?)(?= \| \dヶ月 | \| \d+min\.|$)", body):
        inc = re.search(r"（税込([\d,]+) ?円）", txt).group(1)
        PL.append({"label": f"{nm}（{mins}分）{per} {c}回：{txt}", "count": int(c), "minutes": int(mins), "price": num(inc)})
for c, a, b in re.findall(r"月(\d)回会員（税込） \| 価格： \| 50分：([\d,]+)円／75分：([\d,]+)円", mn):
    PL.append({"label": f"継続コース 月{c}回会員 50分：{a}円（税込）", "count": int(c), "minutes": 50, "price": num(a)})
    PL.append({"label": f"継続コース 月{c}回会員 75分：{b}円（税込）", "count": int(c), "minutes": 75, "price": num(b)})
for mins, pr in re.findall(r"(\d+)分チケット・1回券 \| 価格： \| ([\d,]+)円（税込）", mn):
    PL.append({"label": f"継続コース・チケット回数券 {mins}分チケット・1回券 {pr}円（税込）", "count": 1, "minutes": int(mins), "price": num(pr)})
assert len(PL) == 1 + 9 + 6 + 3, len(PL)
PIL = []
for mins, body in re.findall(r"(\d+)min\. \| セッション【月謝制】 \| (.+?)〇当日変更1回まで無料", mp):
    for c, pr, per in re.findall(r"プライベート(\d) \| 価格： \| ([\d,]+)円（税込）/1回あたり([\d,]+)円", body):
        PIL.append({"label": f"ピラティス セッション【月謝制】{mins}分 プライベート{c} {pr}円（税込）/1回あたり{per}円", "count": int(c), "minutes": int(mins), "price": num(pr),
                    "name_re": "ピラティス", "memo": "ピラティス料金表は「伏見店、女性専用・名古屋駅店、西新店のみで導入予定です」と記載"})
assert len(PIL) == 6
for q in PL: q["name_re"] = "^(?!.*ピラティス)"  # 当サイトのピラティスのプランを同額のパーソナル継続コースに当てない
assert "入会金は現在キャンペーンにつき、カウンセリング時にご入会いただければ無料（通常33,000円）" in mn
assert "メルメイクでは、最大36回払いの分割払いに対応しております。ただし、信販会社を通して行いますので金利が発生します。" in fq
out = {"brand": "mermake", "list_url": B + "menu/", "common": {
    "price_src": B + "menu/", "plans": PL,
    "fee": {"text": "入会金 通常33,000円。現在キャンペーンにつき、カウンセリング時にご入会いただければ無料", "prices": [33000, 0]},
    "trial": None, "trial_src": B + "menu/",
    "trial_memo": "パーソナルトレーニングの体験料金の記載なし（「カウンセリングも完全無料」）。ピラティスは「50分の体験レッスン 5,500円（税込）当日入会で5,500円→0円」（/menu-pilates/）。FAQに「2週間体験コース」の語はあるが料金表に無い",
    "payment": {"text": "最大36回払いの分割払いに対応（信販会社を通して行うため金利が発生・審査あり）", "kinds": ["分割・ローン"], "src": B + "faq/",
                "memo": "分割以外の支払い手段（カード・現金等）の記載は保存したページに無い"},
    "payment_src": B + "faq/",
    "rental": {"text": "プロテイン・レンタルウェアなど無料（/menu/）。料金に含まれるもの：タオル類、シャワー", "items": {"ウェア": "無料", "タオル": "無料"}, "src": B + "menu/"},
    "campaign": {"text": "入会金33,000円がカウンセリング時にご入会で無料", "src": B + "menu/", "until": None}},
    "stores": {}}
MAP = {"/gyms/mermake/fukuoka": "f-fukuoka", "/gyms/mermake/nagoya": "n-f-nagoya", "/gyms/mermake/fushimi": "n-fusimi"}
for p, k in MAP.items():
    s = rd(k); u = B + k + "/"
    m = re.search(r"\| (?:パーソナルジム )?メルメイク ?(\S+?)・店舗情報 \| .*?\| 住所 \| 〒[\d\-]+ \| (.+?) \| 最寄り駅 \| (.+?) \| (?:\S+からメルメイク.*?への行き方 \| )?営業時間 \| (.+?) \|", s)
    nm, ad, ac, hr = m.groups()
    ac = re.split(r" \| [^|]*行き方", ac)[0]
    h = re.match(r"(24時間対応)　(年中無休)（(.+)）", hr)
    o = {"src": u, "name": nm, "address": ad, "access": ac.replace(" | ", "／"), "hours": h.group(1), "closed": h.group(2),
         "hours_memo": "公式の表記：「" + hr + "」", "plans": PL + PIL}
    if k == "n-f-nagoya":
        mk = rd("n-meieki")
        assert "現在は下記住所にてご案内しております。 | 〒450-0002 | 愛知県名古屋市中村区名駅２丁目２８−９ ブライトビル 301号室 | 住所 | 〒450-0002 | 愛知県名古屋市中村区名駅３丁目１１−９ JE311ビル 302号室" in mk
        o["name_memo"] = "公式の店名は「女性専用・名古屋駅店」（店舗一覧は「女性専用・名古屋駅店【パーソナルジム】」）。店舗ページに「※現在は試験的に男性も受け入れしています。」"
        o["address_memo"] = "同じ名駅2丁目28-9 ブライトビル301号室は、別店舗「名駅店」（/n-meieki/）のページにも「現在は下記住所にてご案内しております」として載っている（名駅店の住所欄は名駅3丁目11-9 JE311ビル302号室）"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/mermake.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in PL + PIL: print(q["label"], q["count"], q["minutes"], q["price"])
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", o["hours"], "|", o["closed"])
