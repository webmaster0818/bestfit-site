#!/usr/bin/env python3
"""féerie（フェリ）下赤塚店（区分②）の公式の値を書き写す（区分②やり直し・2026-12-25）。
公式：feerie-gym.com/shimoakatsuka/（店舗ページに 店舗情報・料金プラン一覧・よくあるご質問・キャンペーン画像）
・料金：定額プラン（月額）・プレミアムプラン（2カ月）・回数券プラン（1時間）・ペアチケットプラン（2人で1時間）。追加料金（30分3,850円／60分7,700円）はオプションなので除く
・入会金：比較表「22,000円 → 無料※」、ページ下部「今だけ入会金が0円！」、回数券の共有・ペアは1人当たり22,000円
・体験：「通常¥5,500が今だけ無料！」
・キャンペーン：画像（年末ラストキャンペーン）を目で読んで書き写し
・支払い：入会時は現金またはクレジットカード、月会費はクレジットカード登録で毎月引き落とし
・レンタル：ウェア、タオル、シューズ等のレンタルが無料
使い方：python3 scripts/verify/off2_feerie.py <取得済みHTMLのフォルダ>
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; U = "https://feerie-gym.com/shimoakatsuka/"
def fn(u): return re.sub(r"[^A-Za-z0-9_-]", "_", re.sub(r"^https?://", "", u))
s = " | ".join(text(open(os.path.join(SRC, "pages", fn(U) + ".html"), encoding="utf-8", errors="ignore").read()).split("\n"))
def yen(x): return int(x.replace(",", ""))
PL = []
for nm, a, b, pr in re.findall(r"\| (Right|Lifestyle|Daytime※|Féerie) \| (月\d回×\d+分)(?: \| (月\d回×\d+分))? \| ¥([\d,]+) \| 1回あたり", s):
    alt = f" or {b}" if b else ""
    m = re.match(r"月(\d)回×(\d+)分", a)
    PL.append({"label": f"定額プラン {nm.replace('※', '')} {a}{alt} 月額{pr}円（税込）" + ("（平日10時〜17時までの時間限定）" if "※" in nm else ""),
               "count": None if b else int(m.group(1)), "minutes": None if b else int(m.group(2)), "price": yen(pr)})
for nm, mo, c, mi, pr in re.findall(r"\| (プレミアム(?:Right|Lifestyle|Daytime※|Féerie)) \| (\d)カ月/(\d+)回×(\d+)分 \| ¥([\d,]+) \| 1カ月あたり", s):
    PL.append({"label": f"{nm.replace('※', '')}（LINE食事指導付き）{mo}カ月/{c}回×{mi}分 {pr}円（税込）" + ("（平日10時〜17時までの時間限定）" if "※" in nm else ""), "count": int(c), "minutes": int(mi), "price": yen(pr)})
blk = re.search(r"回数券プラン \| 家族や法人で共有できる！(.+?)ペアチケットプラン", s).group(1)
for c, pr in re.findall(r"\| (1回都度|\d+回) \| ¥([\d,]+)", blk):
    n = 1 if c == "1回都度" else int(c[:-1])
    PL.append({"label": f"回数券プラン {c} {pr}円（税込・1回1時間）", "count": n, "minutes": 60, "price": yen(pr)})
blk = re.search(r"ペアチケットプラン \| 2名で一緒に頑張れる！(.+?)他社と比べてください", s).group(1)
for c, pr in re.findall(r"\| (1回都度|\d+回) \| ¥([\d,]+)", blk):
    n = 1 if c == "1回都度" else int(c[:-1])
    PL.append({"label": f"ペアチケットプラン {c} {pr}円（税込・2人で1時間）", "count": n, "minutes": 60, "price": yen(pr)})
assert len(PL) == 4 + 4 + 6 + 5, [q["label"] for q in PL]
for w in ("※料金は税込み価格です。", "※ご入会時には入会金、登録手数料、2か月分会費を現金またはクレジットカードにてお支払い頂きます。", "22,000円 → 無料※",
          "今だけ入会金が0円！", "通常¥5,500が今だけ無料！", "ウェア、タオル、シューズ等のレンタルが無料で手ぶらでも通える",
          "月会費は原則前月の前払い制となるため、クレジットカードをご登録して頂き、毎月引き落しさせていただきます。", "共有の場合、1人当たりにつき￥22,000の入会金が必要です。"):
    assert w in s, w
m = re.search(r"店舗名 \| (.+?) \| 住所 \| 〒[\d-]+ \| (.+?) \| (.+?) \| TEL .+? 営業時間 \| (.+?) \| 定休日 \| (.+?) \| OTHER", s)
nm, addr, acc, hrs, cl = m.groups()
IMG = "https://feerie-gym.com/wp-content/uploads/2026/12/feerie-year-end-campaign-20261231.png"
o = {"src": U, "price_src": U, "trial_src": U, "name": nm, "address": addr, "access": acc.replace("、", "／"), "hours": hrs.replace(" | ", "／"), "closed": cl, "plans": PL,
     "fee": {"text": "入会金 22,000円（比較表に「22,000円 → 無料※」、ページ下部に「今だけ入会金が0円！」）。回数券の共有・ペアは1人当たり22,000円。入会時に入会金・登録手数料・2か月分会費を支払う", "prices": [22000, 0]},
     "trial": {"text": "体験トレーニング 通常5,500円が今だけ無料", "prices": [5500, 0], "src": U},
     "payment": {"text": "入会時は入会金・登録料・2か月分会費を店頭で現金またはクレジットカードで支払い。月会費は前月の前払い制で、クレジットカード登録で毎月引き落とし", "kinds": ["現金", "クレジットカード"], "src": U},
     "rental": {"text": "ウェア、タオル、シューズ等のレンタルが無料（よくあるご質問：トレーニングウェア、シューズ、水すべて無料）", "items": {"ウェア": "無料", "タオル": "無料", "シューズ": "無料"}, "src": U},
     "campaign": {"text": "年末ラストキャンペーン（先着3名様限定・12月31日まで）：体験トレーニング 通常5,500円→0円、入会金 通常22,000円→0円（キャンペーン適用条件あり）", "src": U, "until": "2026-12-31",
                  "memo": f"画像から書き写し：{IMG}"}}
out = {"brand": "feerie", "checked": "2026-12-25", "list_url": U, "common": {}, "stores": {"/gyms/feerie/shimoakatsuka": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official2/feerie.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v for k, v in o.items() if k != "plans"}); [print(q) for q in PL]
