#!/usr/bin/env python3
"""2026-12-22 16:00 遅れ挽回: 掲載ジムの料金・体験条件を公式（12/22確認）に合わせる。引数 --write で書き込む。
対象: アヴニール豊中・SuperGYM船橋・精神と時のジム2店（記事HTMLと article-gyms.json）、
24/7Workout 全店の体験の古い期限「2025年9月末まで」、Féerie 下赤塚の体験キャンペーン（stores.json）。"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = "2026年12月22日"
W = "--write" in sys.argv
SJ = {
 "入会金": "35,000円→当日入会に限り無料",
 "コース料金": f"Menu 01（30分パーソナル&amp;マッサージ通い放題）：月額44,000円（税込）\nMenu 02（50分パーソナル&amp;マッサージ通い放題）：月額69,800円（税込）\nMenu 03（60分×月5回）：月額33,000円（税込）\n※{D}に公式の料金ページで確認",
 "コース内容": "30分または50分（パーソナルトレーニング&amp;マッサージ）／通い放題、60分／月5回",
}
CFG = {
 "アヴニール 豊中店": ("station__toyonaka", {
  "入会金": "8,800円→体験当日に32回券を購入した場合は無料",
  "コース料金": f"マンツーマン60分 8回券：70,400円（税込）\n月額プラン60分 月4回：35,200円（税込）\nマンツーマン30分 月2回：9,900円（税込）\n※{D}に公式の料金ページで確認。担当トレーナーのランクにより加算あり",
  "体験料金": "90分 2,980円（税込）→体験当日に16回券以上を購入した場合は無料"}),
 "SuperGYM": ("station__funabashi", {
  "コース料金": f"トレーニング&amp;ストレッチ＋食事管理：1回14,000円〜16,000円\nトレーニング&amp;ストレッチ：1回8,000円〜15,000円\n※{D}に公式のサービスページで確認。回数が増えるほど1回分の価格が下がるチケット制",
  "体験料金": "5,500円→0円（公式の表記は「HP限定」）"}),
 "精神と時のジム 中目黒店": ("station__nakameguro", SJ),
 "精神と時のジム 二子玉川店": ("station__futakotamagawa", SJ),
}
def fix(seg, name, conf):
    if conf is SJ:
        assert seg.count("月額39,600円") == 1, name
        seg = seg.replace("月額39,600円", "月額44,000円")
    for lab, new in conf.items():
        ms = list(re.finditer(r'(>' + lab + r'</th><td[^>]*>)(.*?)(</td>)', seg, re.S)); assert len(ms) == 1, (name, lab, len(ms))
        m = ms[0]; print("  ", name, lab, repr(re.sub("<[^>]+>", "", m.group(2)))[:70]); seg = seg[:m.start(2)] + new + seg[m.end(2):]
    return seg
jp = R / "data/article-gyms.json"; a = json.loads(jp.read_text())
lp = R / "data/article-lastmod.json"; lm = json.loads(lp.read_text())
for name, (art, conf) in CFG.items():
    p = R / f"data/article-html/articles__{art}.html"; h = p.read_text()
    hs = [m.start() for m in re.finditer(r"<h3", h)] + [len(h)]
    hit = [(x, y) for x, y in zip(hs, hs[1:]) if re.match(r'<h3[^>]*id="[^"]*' + re.escape(name) + r' / パーソナルジム', h[x:y])]
    assert len(hit) == 1, (name, len(hit)); x, y = hit[0]
    h = h[:x] + fix(h[x:y], art, conf) + h[y:]
    if W: p.write_text(h)
    v = [s for s in a["listed"].values() if s["name"] == name]; assert len(v) == 1, name
    v[0]["block"] = fix(v[0]["block"], "listed " + name, conf)
    lm["/articles/" + art.replace("__", "/")] = "2026-12-22"
raw = (R / "data/stores.json").read_text(); s = json.loads(raw); n = 0
for k, v in s.items():
    if "2025年9月末まで" in (v.get("trialDiscountInfo") or ""):
        assert k.startswith("/gyms/247workout/")
        v["trialDiscountInfo"] = f"公式サイトでは、無料カウンセリングの内容に「トレーニング体験」が含まれると案内されています（トレーニングブースの空き状況によります。{D}確認）。"
        v["updatedAt"] = "2026-12-22T00:00:00.000Z"; n += 1
f = s["/gyms/feerie/shimoakatsuka"]; f["updatedAt"] = "2026-12-22T00:00:00.000Z"
f["trialDiscountInfo"] = f"年末キャンペーンとして、先着3名まで体験トレーニングと入会金が無料です（12月31日まで。体験は通常5,500円・{D}に公式サイトで確認）。"
print("247:", n)
if W:
    pass
    jp.write_text(json.dumps(a, ensure_ascii=False, separators=(",", ":")))
    lp.write_text(json.dumps(lm, ensure_ascii=False, indent=2))
    (R / "data/stores.json").write_text(json.dumps(s, ensure_ascii=False, indent=2))
