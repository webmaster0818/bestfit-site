#!/usr/bin/env python3
"""AOKI JYUKU（/gyms/aokijyuku/*）の公式の値を書き写す（区分③やり直し・batch4）。
公式：aokijyuku.net。/access（ジム案内：店名・住所・営業時間・定休日・最寄駅）、/program（コース・入会金）。
・50分コース 4回券33,000円／8回券59,400円／16回券106,900円、30分コース 4回券16,500円／8回券31,000円／16回券59,500円（税込・期間無期限）。入会金5,500円（税込）
・体験・支払い方法・レンタルの記載なし（「無料カウンセリング」のみ）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://aokijyuku.net/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
ac = rd("aokijyuku_net_access.html"); pr = rd("aokijyuku_net_program.html")
PL = []
for mn in ("50", "30"):
    seg = pr[pr.find(f"{mn}分コース | {mn}分マンツーマン"):]; seg = seg[:seg.find("期間 | 無期限")]
    assert "入会金 | 5,500円(税込)" in seg
    for c, yen in re.findall(r"(\d+)回券　([\d,]+)円\(税込\)", seg):
        PL.append({"label": f"{mn}分コース {c}回券 {yen}円（税込・期間無期限）", "count": int(c), "minutes": int(mn), "price": int(yen.replace(",", ""))})
assert len(PL) == 6, PL
m = re.search(r"店舗名 \| (.+?) \| 住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \| TEL \| [\d\-]+ \| 定休日 \| (.+?) \| 最寄駅 \| (.+?) \|", ac)
o = {"src": B + "access", "name": m.group(1), "address": m.group(2) + m.group(3), "access": m.group(6), "hours": m.group(4), "closed": m.group(5)}
out = {"brand": "aokijyuku", "list_url": B + "access", "common": {"price_src": B + "program", "plans": PL,
    "fee": {"text": "入会金5,500円(税込)", "prices": [5500]},
    "trial": None, "trial_src": B + "program", "trial_memo": "体験トレーニングの記載なし（無料カウンセリングのみ）",
    "payment": None, "payment_src": B + "program", "rental": None},
    "stores": {"/gyms/aokijyuku/nagoya": o}}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/aokijyuku.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(PL); print(o)
