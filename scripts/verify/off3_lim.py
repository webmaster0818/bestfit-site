#!/usr/bin/env python3
"""LIM（/gyms/lim/*）の公式の値を書き写す（区分③やり直し）。
公式：lim-gym.jp（運営 株式会社LIM）。店舗一覧 /studio/ は「心斎橋店」1店のみ。心斎橋の店舗ページ /shinsaibasi/ は /lp/the-sculpt-gym/（THE SCULPT GYM 男性向けプログラム）へ転送される。
・サイト全体の表記は「THE SCULPT GYM」に替わっている（フッター © THE SCULPT GYM、/system/ も THE SCULPT GYM の案内）。ブランド名の変更は施主判断
・料金は店舗ページ（男性向けLP）の料金表（税込）：都度払い10,000円〜48回264,000円、初回限定16回99,800円（通常120,000円）、平日限定DAYプラン月額24,800円（月4回・1回60分）
・女性向けLP（/lp/the-sculpt-gym-woman/）の料金表は画像のみ（文字なし）のため書き写していない
・入会金の記載なし。無料体験。支払い方法は特商法表記に「クレジットカード決済、銀行振込」
・恵比寿店・大阪梅田店は公式の店舗一覧に無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://lim-gym.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
lst = rd("lim-gym_jp_studio_.html"); lp = rd("lim-gym_jp_shinsaibasi_.html"); tm = rd("lim-gym_jp_terms_.html"); wm = rd("lim-gym_jp_lp_the-sculpt-gym-woman_.html")
allp = " ".join(rd(f) for f in os.listdir(os.path.join(SRC, "pages")))
assert "恵比寿4-11" not in allp and "西天満" not in allp and "梅田店" not in allp and "恵比寿店" not in allp
assert "© Copyright 2026 THE SCULPT GYM" in lst
_w = wm[wm.find("THE SCULPT GYMの料金プラン"):wm.find("女性専用パーソナルジムに関するよくあるご質問")]
assert "2026_shinsaibashi_plan.jpg" in open(os.path.join(SRC, "pages", "lim-gym_jp_lp_the-sculpt-gym-woman_.html"), encoding="utf-8").read() and not re.search(r"\d円|¥", _w)
def num(x): return int(x.replace(",", ""))
tab = lp[lp.find("料金表 | (税込)"):lp.find("※16回プランは継続利用")]
PL = [{"label": "都度払い 1回 ¥10,000（税込）", "count": 1, "minutes": None, "price": num(re.search(r"都度払い \| ¥([\d,]+)", tab).group(1))}]
for c, tot in re.findall(r"\| (\d+)回 \| ¥([\d,]+) \| ¥[\d,]+", tab):
    if c == "16": continue  # 初回限定の行は下で扱う
    PL.append({"label": f"{c}回 ¥{tot}（税込）", "count": int(c), "minutes": None, "price": num(tot)})
m = re.search(r"初回限定 \| 16回 \| ¥([\d,]+) \| ¥([\d,]+)", tab)
assert "※16回プランは継続利用の場合は税込120,000円のご案内となります。" in lp
PL.append({"label": f"16回 ¥{m.group(1)}（税込・継続利用時の価格）", "count": 16, "minutes": None, "price": num(m.group(1)), "memo": "公式の料金表の16回は「初回限定」行で通常¥120,000→¥99,800。継続利用は税込120,000円"})
PL.append({"label": f"16回 初回限定キャンペーン ¥{m.group(2)}（税込・通常¥{m.group(1)}）", "count": 16, "minutes": None, "price": num(m.group(2)), "memo": "初回限定。継続利用は税込120,000円"})
assert re.search(r"DAYプラン \| 月額 \| 24,800 \| \(税込\) \| 円 \| 月 \| 4 \| 回 \| 1回 \| 60 \| 分 \| 平日 \| 11:00 〜15:00 \| 限定", lp)
PL.append({"label": "平日限定 DAYプラン 月額24,800円（税込）月4回・1回60分（平日11:00〜15:00限定）", "count": 4, "minutes": 60, "price": 24800, "name_re": "DAY",
           "memo": "平日11:00〜15:00限定の月額プラン（当サイトの「アフターALLプラン」と同額だが名称・時間帯の条件が違うため対応づけない）"})
assert len(PL) == 11, PL
pay = re.search(r"お支払い方法 \| ([^|]+) \| 商品代金のお支払い時期", tm).group(1)
acc = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 電話番号 \| [\d\-]+ \| アクセス \| (.+?) \| Q&A", lp)
out = {"brand": "lim", "list_url": B + "studio/", "common": {"price_src": B + "shinsaibasi/", "plans": PL,
    "fee": None, "trial": {"text": "無料体験（カウンセリング・姿勢/可動域チェック・体験セッション）", "prices": [0], "src": B + "shinsaibasi/"}, "trial_src": B + "shinsaibasi/",
    "payment": {"text": pay + "（特定商取引法に基づく表記）。店舗ページのFAQは「カウンセリングの際に、ご利用いただけるお支払い方法をあわせてご案内いたします。」", "kinds": ["クレジットカード", "銀行振込"], "src": B + "terms/"},
    "payment_src": B + "terms/", "rental": None, "rental_src": B + "shinsaibasi/",
    "campaign": {"text": "初回限定キャンペーン 16回セッション 通常120,000円→99,800円（税込）", "src": B + "shinsaibasi/", "until": None}},
    "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/lim.json"), encoding="utf-8"))["stores"]):
    if p != "/gyms/lim/shinsaibashi":
        out["stores"][p] = {"status": "closed", "src": B + "studio/", "evidence": "公式の店舗一覧：" + "・".join(re.findall(r"\| (\S+店) \| 〒", lst[lst.find("-店舗一覧-"):])[:1]),
                            "memo": "公式の店舗一覧（/studio/）は心斎橋店1店のみ（全ページ共通メニューも「心斎橋本店」のみ）。当サイトの" + ("恵比寿店（恵比寿4-11-8）" if "ebisu" in p else "大阪梅田店（西天満4-15-18）") + "は公式の保存ページのどこにも無い（閉店の告知も見当たらない。2026-12-25確認）"}
        continue
    o = {"src": B + "shinsaibasi/", "name": "心斎橋店", "address": acc.group(1) + " " + acc.group(2), "hours": acc.group(3), "closed": acc.group(4), "access": acc.group(5).replace(" | ", "／"),
         "name_memo": "公式の店舗一覧・店舗ページは「心斎橋店」、全ページ共通メニューは「心斎橋本店」。店舗ページ（/shinsaibasi/）は THE SCULPT GYM 男性向けLP（/lp/the-sculpt-gym/）へ転送され、サイト全体の表記も THE SCULPT GYM（運営は株式会社LIMのまま）",
         "plans_memo": "料金は店舗ページ（男性向けLP）の文字の料金表。女性向けLPの料金表は画像のみで書き写していない",
         "rental_memo": "レンタルの記載なし（「手ぶらでOK」「ウェアやシューズを持っていく必要はありません」のみ）"}
    out["stores"][p] = o
for _p, _o in out["stores"].items():
    if _p == "/gyms/lim/shinsaibashi":
        _o.update({"name": "THE SCULPT GYM（LIM 心斎橋）", "name_mismatch": True, "name_memo": "公式トップ・サイト全体の名称が「THE SCULPT GYM」（運営は株式会社LIM）。URL は今のまま（tomomi-2 1585959540984258611）"})
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/lim.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print([(q["label"], q["price"]) for q in PL])
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), o.get("evidence", ""))
