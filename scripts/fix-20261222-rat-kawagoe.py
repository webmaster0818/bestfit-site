#!/usr/bin/env python3
"""2026-12-22 公式再照合による是正。
Rat（ratgym.jp の料金・FAQ・店舗一覧・店舗ページ）: 返金保証の対象条件、割引後の表示価格、34店舗、営業時間、閉店店舗、根拠を確認できない継続率
マッスルジム川越（musclegym-kawagoe.com）: 体験料金 無料→5,500円
"""
import glob, json, re
D = "2026年12月22日"
GUAR = f"公式サイトには30日間全額返金保証の案内がありますが、対象は契約金額100万円以上のコースで、8回コースとモニター会員は対象外です（{D}確認）。"
JOIN = "29,800円（税込）\n※2026年12月25日までは、当日入会・各店舗先着10名は0円"
OFF = "（税込・10%OFFキャンペーン適用後）"
H923, H922 = "7:00～23:00", "9:00～22:00"
HOURS = {"西船橋店": H922, "福岡天神店": H922, "柏店": H922, "西宮北口店": H922, "神戸三宮元町店": H922, "北千住店": H922,
         "梅田店": "月〜土 7:00～22:00／日・祝 8:00～19:00"}

def blocks(t):
    hs = list(re.finditer(r'<h([23]) [^>]*id="([^"]*)', t))
    for i, m in enumerate(hs):
        if re.search(r'(?<![A-Za-z])Rat(?![a-z])', m.group(2)):
            yield m.start(), (hs[i+1].start() if i+1 < len(hs) else len(t)), m.group(2)

def swap_sentence(c, key, new):
    """key を含む1文を（タグを残して）new に置き換える"""
    pos = 0
    while True:
        k = c.find(key, pos)
        if k < 0: return c
        s = max(c.rfind("。", 0, k) + 1, c.rfind("<p", 0, k), c.rfind("<br>", 0, k))
        e = c.find("。", k)
        p = c.find("</p>", k)
        assert 0 < e < (p if p > 0 else 1e9), c[k-80:k+200]
        seg = c[s:e+1]
        tags = re.findall(r"<[^>]+>", seg)
        assert len(re.sub(r"<[^>]+>", "", seg)) < 200, seg
        out = "".join(tags) + new
        for _ in range(4): out = re.sub(r"<(strong|u|b)(?: [^>]*)?></\1>", "", out)
        c = c[:s] + out + c[e+1:]
        pos = s + len(out)
        new = "" if new else new

def cell(c, label, fn):
    return re.sub(r'(<th[^>]*>\s*' + label + r'\s*</th><td[^>]*>)(.*?)(</td>)', lambda m: m.group(1) + fn(m.group(2)) + m.group(3), c, flags=re.S)

def fix_block(c, name):
    c = re.sub(r"\n?・返金保証[^\n<]*", "", c)
    c = c.replace("❇30日間返金保証あり‼女性❇", "❇30日間全額返金保証は契約金額100万円以上のコースが対象❇")
    c = c.replace("【各店30名限定】当日入会で入会金0円＋全コース10％OFF‼", "【各店舗先着10名・2026年12月25日まで】当日入会で入会金0円＋全コース10％OFF")
    for k in ("95.2%", "95.2％", "全店舗が駅から徒歩5分圏内にある"): c = swap_sentence(c, k, "")
    hold = c.replace("30日間全額返金保証は契約金額", "@@KEEP@@")
    c = swap_sentence(hold, "返金保証", GUAR).replace("@@KEEP@@", "30日間全額返金保証は契約金額")
    c = cell(c, "入会金", lambda v: JOIN)
    c = cell(c, "コース料金", lambda v: v.replace("（税込）", OFF) if "（税込）" in v else v.replace("※いずれも税込・公式の店舗ページの表示", "※いずれも税込・10%OFFキャンペーン適用後の公式表示"))
    c = cell(c, "体験料金", lambda v: "相談・見学は無料（トレーニング体験の実施・料金は店舗により異なる）")
    for s, h in HOURS.items():
        if s in name: c = cell(c, "営業時間", lambda v, h=h: h + ("（年中無休）" if "年中無休" in v else ""))
    c = c.replace("グループレッスン・ペアレッスン可", "ペアトレーニングの対応は店舗により異なる")
    if "新宿南口店" in name: c = re.sub(r'<tr><th[^>]*>\s*新宿エリアの他店舗\s*</th>.*?</tr>', "", c, flags=re.S)
    if "梅田店" in name: c = cell(c, "近隣の他店舗", lambda v: "豊中店／高槻店")
    if "中野店" in name: c = c.replace("新宿三丁目店／", "").replace("2026年11月1日頃にオープン予定の新店舗", "2026年11月に開業した店舗") if False else c.replace("新宿三丁目店／", "")
    return c

def fix_html(t):
    t = t.replace("【各線中野駅 徒歩10分】Rat 中野店", "【各線中野駅 徒歩8分】Rat 中野店").replace("新店舗</u></strong>で、中野駅から徒歩10分", "新店舗</u></strong>で、中野駅から徒歩8分")
    for a, e, n in reversed(list(blocks(t))):
        t = t[:a] + fix_block(t[a:e], n) + t[e:]
    return t

n = 0
for f in sorted(glob.glob("data/article-html/*.html")):
    if "brand__rat" in f: continue
    t = o = open(f).read()
    t = fix_html(t)
    # 比較表のセル（Rat の行だけに出る金額）
    if re.search(r'(?<![A-Za-z])Rat(?![a-z])', t):
        t = re.sub(r'(<td[^>]*>(?:8回 )?)(131,150円|147,780円)(</td>)', r'\1\2<br>（10%OFF適用後）\3', t)
    if "kawagoe" in f:
        i = t.index("パーソナル月8回：")
        t = t[:i] + cell(t[i:i+1500], "体験料金", lambda v: "5,500円（税込）") + t[i+1500:]
    if t != o: open(f, "w").write(t); n += 1; print("html", f)

g = json.load(open("data/article-gyms.json"))
def walk(x):
    if isinstance(x, dict): return {k: walk(v) for k, v in x.items()}
    if isinstance(x, list): return [walk(v) for v in x]
    return fix_html(x) if isinstance(x, str) and "Rat" in x else x
g = walk(g)
b = g["listed"]["gym-8cfa7317"]["block"]; i = b.index("パーソナル月8回：")
g["listed"]["gym-8cfa7317"]["block"] = b[:i] + cell(b[i:i+1500], "体験料金", lambda v: "5,500円（税込）") + b[i+1500:]
open("data/article-gyms.json", "w").write(json.dumps(g, ensure_ascii=False, separators=(",", ":")))

s = json.load(open("data/stores.json"))
for k in ("/gyms/rat/shinjuku", "/gyms/rat/nakano", "/gyms/rat/kasukabe"):
    r = s[k]
    for key in ("lead", "catchcopy", "access"):
        if not r.get(key): continue
        v = r[key]
        v = v.replace("30日間で満足できなかった場合の全額返金保証があります。", GUAR).replace("新宿三丁目店・", "")
        if k.endswith("nakano"): v = v.replace("徒歩10分", "徒歩8分")
        r[key] = v
    if k.endswith("kasukabe"): r["openingHours"] = r["openingHours"].replace("22:00", "23:00")
    for p in r.get("pricePlans") or []:
        if p.get("note") and "当日入会で全コース10%OFF" in p["note"]:
            p["note"] = f"料金は公式の表示で、10%OFFキャンペーン適用後の税込価格です。2026年12月25日までは、当日入会・各店舗先着10名は入会金29,800円が0円です（{D}確認）。料金や取扱コースは店舗により異なります。"
open("data/stores.json", "w").write(json.dumps(s, ensure_ascii=False, indent=2))
print("done", n)
