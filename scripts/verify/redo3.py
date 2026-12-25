#!/usr/bin/env python3
"""区分③のやり直し（2026-12-25〜・tomomi-2 1585908255698190348 / 1585909769242284114）。
方法：ブランドごとに公式ページ（HTMLコメント・非表示要素を除いた画面の文字）から店舗ごとの値を書き写し、
docs/verify-2026/official3/<brand>.json に保存。このスクリプトはそれを当サイトの値と項目ごとに比べる。
・料金はプラン名・回数・時間・税込で合わせる（価格だけ一致して回数・時間が違えば不一致）
・食い違いには公式の値で修正案。公式に無い項目は空欄（公式に記載なし）。公式にあって当サイトに無いものは「当サイト未掲載」
・当サイト未掲載のうち、利用者が払う総額に関わるもの（入会金・月会費・会費）と支払い方法は「足す」修正案
・キャンペーンは通常価格を主にし、キャンペーン中・確認日・期限を添える
分類：公開候補（主要項目が公式の値で埋まった）／要修正（未転記あり）／確認できない／閉店・移転の疑い
使い方：python3 scripts/verify/redo3.py <brand> [<brand> ...]
"""
import sys, os, re, csv, json, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from shortval import short_pay, short_text, short_where
G1 = "--g1" in sys.argv  # 区分①のやり直し：official1/<brand>.json → redo/g1/<brand>.csv（③のファイルと混ぜない）
if G1: sys.argv.remove("--g1")
G2 = "--g2" in sys.argv  # 区分②のやり直し：official2/<brand>.json → redo/g2/<brand>.csv（tomomi-2 1585971039731720233）
if G2: sys.argv.remove("--g2")
_GN = "1" if G1 else "2" if G2 else "3"
D = "2026-12-25"; OUT = os.path.join(ROOT, f"docs/verify-2026/redo/g{_GN}"); OFF = os.path.join(ROOT, f"docs/verify-2026/official{_GN}")
os.makedirs(OUT, exist_ok=True)
S = stores()
PM = {}
for v in S.values():
    for m in v.get("paymentMethods") or []:
        if m.get("paymentMethod"): PM[m["paymentMethodId"]] = m["paymentMethod"]["name"]
CARDS = {"VISA", "MasterCard", "JCB", "American Express", "Diners Club"}
H = ["店舗URL", "店舗名", "項目", "当サイトの値", "公式の値", "判定", "修正案", "出典URL", "確認日", "メモ", "期限"]
# 料金表に入れない条件つき価格（tomomi-2 1585955201142095963：モニター・学生限定などはキャンペーン欄へ）
CAMP_RE = r"モニター|学生|学割|初回限定|期間限定|キャンペーン|人数限定|先着"

def nf(s): return unicodedata.normalize("NFKC", s or "")
def akey(x):
    """(町名の末尾2字, 番地)"""
    x = re.sub(r"[‐‑‒–—―−ｰ]", "-", nf(x)); x = re.sub(r"〒?\s*\d{3}-?\d{4}", "", x.replace("⻄", "西")); x = re.sub(r"(\d)\s+(\d)", r"\1-\2", x)
    for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目"); x = re.sub(k + r"丁(?=\d)", f"{i}-", x)
    x = re.sub(r"(\d)丁(?=\d)", r"\1-", x)
    n = norm(x); m = re.search(r"([^\d-]{1,3})(\d+(?:-\d+)*)", n)
    return (m.group(1)[-2:], m.group(2)) if m else (n, "")
def akey_strip(x):
    x = nf(x).replace("⻄", "西")
    for i, k in enumerate("一二三四五六七八九", 1): x = x.replace(k + "丁目", f"{i}丁目")
    return re.sub(r"^.*?[都道府県]", "", x)
LINE = r"^.*(線|ライン|鉄道|電鉄|メトロ|地下鉄|各線|軌道|モノレール|市電|電車|エクスプレス|在来線)"
CO = r"^(JR|東急|京王|小田急|西武|東武|京成|京急|阪急|阪神|近鉄|南海|名鉄|大阪メトロ|東京メトロ|都営|市営|地下鉄|ゆいレール|OsakaMetro)"
def apar(x):
    """駅名と徒歩分数の組（区切りごとに、駅名と最初の「徒歩N分」を対にする）"""
    x = nf(x or "").replace("「", "").replace("」", "").replace("『", "").replace("』", "")
    x = re.sub(r"\n(?=駅)", "", x)  # 「大分\n駅」のような駅名の途中の改行
    x = re.sub(r"最寄り?駅\s*[:：]?", "", x)
    _car = [(re.sub(LINE, "", a) or a, int(b)) for a, b in re.findall(r"([^\s、,/・（()）「」]+?)駅[^／/\n]{0,15}?車で\s*約?\s*(\d+)\s*分", x)]  # 車の分数は「駅名＋車」で別に持つ
    x = re.sub(r"[（(][^）)]*[）)]", "", x)
    out = [(a[-8:] + "(車)", b) for a, b in _car]; _last = ""
    for seg in re.split(r"[／/\n|]+|\s{2,}|(?<=分)\s*[、，,。・]", x):
        if re.search(r"車で|車|タクシー|ほど歩く|秒ほど", seg) and not re.search(r"徒歩", seg): continue  # 車の分数・道順の文は徒歩分数として読まない（tpg 金沢・miyazakigym 横浜）
        if "駅" not in seg and _last and re.match(r"^\s*(地下鉄|JR|メトロ)?\s*[A-Za-z]?\d+[a-z]?番?出口", seg): seg = _last + "駅 " + seg  # 「■五反田駅 徒歩2分／地下鉄A2出口徒歩1分」の出口は直前の駅
        if seg.strip().startswith("※") or ("駅" not in seg and "駅" in x and not re.search(r"徒歩\s*約?\s*\d+\s*分", seg)): continue  # 「銀座1丁目」徒歩1分（駅の字なし）も読む
        m = re.search(r"徒歩\s*約?\s*(\d+)\s*分", seg) or re.search(r"(?<![\d番])(\d+)\s*分", seg)
        if not m:
            m2 = re.search(r"徒歩\s*約?\s*(\d+)\s*秒", seg)
            if not m2: continue
            m = re.match(r"(1)", "1"); seg = seg[:m2.start()]; mstart = len(seg)
        else: mstart = m.start()
        head = seg[:mstart]
        for st in re.findall(r"([^\s、,/・]+?)駅", head if "駅" in head else re.sub(r"(から|より)?\s*$", "", head) + "駅"):
            st = re.sub(r"(から|より)$", "", st)
            st = re.sub(LINE, "", st) or st; st = re.sub(CO, "", st) or st
            st = st.replace("ケ", "ヶ").replace("ノ", "の").strip()
            if st and not re.fullmatch(r"[\d番出口改札東西南北口]+", st): out.append((st[-8:], int(m.group(1)))); _last = st
    return out
def times(s):
    s = nf(s).replace("：", ":")
    s = re.sub(r"(\d{1,2})時(\d{2})分", r"\1:\2", s)
    s = re.sub(r"(\d{1,2})時(?![\d間])", r"\1:00", s)  # 「朝7時～夜23時」
    s = re.sub(r"[（(]?\s*(最終)?(受付|入館|チェックイン|最終|L\.?\s?O\.?|ラストオーダー)[^0-9（）()]{0,6}\d{1,2}:\d{2}\s*(まで)?\s*[）)]?", "", s)  # 最終受付の時刻は営業時間に含めない
    return sorted({("24:00" if (h, mm) in (("0", "00"), ("00", "00")) else f"{int(h)}:{mm}") for h, mm in re.findall(r"(\d{1,2}):(\d{2})", s)})  # 閉店の 0:00 は 24:00 と同じ
def concise(t):
    """店舗ページに載せる値は事実だけに短く（tomomi-2 1585959540984258611）：宣伝文・参照ページ名・感嘆符を外す"""
    t = re.sub(r"[（(](?:/[^）)]*/|よくある質問|店舗ページ|料金ページ|トップ|特商法[^）)]*)[）)]", "", t)
    t = re.sub(r"ミニマムで|、?\s*月々[\d,]+円[〜~]?(ご入会いただけます)?|・?月々[\d,]+円[〜~]?", "", t)
    t = re.sub(r"[！!]+|♪", "", t)
    t = re.sub(r"[。．][^。]*?(お得|ぜひ|お気軽|手ぶらでOK|嬉し)[^。]*", "", t)
    t = re.sub(r"（\s*・?", "（", t); t = re.sub(r"（\s*）", "", t)
    return re.sub(r"\s{2,}", " ", t).strip()
def promo_strip(t):
    """料金表の値から宣伝の添え書きだけ外す（金額・回数・条件は残す）"""
    t = re.sub(r"[（(][^（）()]*(おすすめ|オススメ|人気|お得|大好評|一番|No\.?1)[^（）()]*[）)]", "", t)
    return re.sub(r"[！!]+|♪", "", t)
def name_fix(ours, off):
    """店名の修正案。ジム名を店名の欄に入れると「HIGHNESS プライベートジムHighness」のように重なるため（tomomi-2 1585966832647413781）
    公式の名前に「〇〇店」があればその部分だけ、なければ店名の欄を空にしてジム名だけを表示する"""
    o2 = re.sub(r"[（(][^）)]*[）)]", "", nf(off)).strip()
    m = re.search(r"([^\s　A-Za-z0-9＋+&\-|｜/／]+[A-Za-z0-9]+(?:本店|店))$", o2) or re.search(r"([^\s　A-Za-z0-9＋+&\-|｜/／]+(?:本店|店))$", o2)  # 「五反田ANNEX店」も店名（tomomi-2 1585976820086603887）
    if m and m.group(1) not in ("店", "本店"): return f"店名を「{m.group(1)}」に直す" + ("（ジム名と重ねない）" if m.group(1) != o2 else "")
    return "店名の欄を空にして、ジム名だけを表示する（公式に店名の記載なし）"
def stale_campaign(cp, today):
    """季節・年月が過ぎたキャンペーンの理由を返す（tomomi-2 1585969230166233242：HIGHNESS「2026春」など）。過ぎていなければ ""。"""
    t = nf(cp.get("text", "")); u = nf(str(cp.get("until") or "")); Y, M, Dd = (int(x) for x in today.split("-"))
    m = re.search(r"(20\d\d)[-/年.](\d{1,2})(?:[-/月.](\d{1,2}))?", u) or re.search(r"(20\d\d)[-/年.](\d{1,2})[-/月.](\d{1,2})日?まで", t)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3) or 31)
        if (y, mo, d) < (Y, M, Dd): return f"期限（{m.group(0)}）を過ぎている"
    m = re.search(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:まで|迄|$)", u + " " + t)
    if m and not re.search(r"20\d\d", u) and (int(m.group(1)), int(m.group(2))) < (M, Dd) and int(m.group(1)) >= M - 6: return f"期限（{m.group(0)}）を過ぎている"
    ys = [int(y) for y in re.findall(r"(20\d\d)", t)]
    if ys and max(ys) < Y: return f"{max(ys)}年のキャンペーン"
    END = [("春", 5), ("GW", 5), ("ゴールデンウィーク", 5), ("夏", 8), ("お盆", 8), ("秋", 11), ("ハロウィン", 10), ("BLACK ?FRIDAY", 11), ("ブラックフライデー", 11)]
    for w, e in END:
        if re.search(w, t, re.I) and (str(Y) in t or not ys) and e < M and not re.search(r"新春", t) if w == "春" else re.search(w, t, re.I) and (str(Y) in t or not ys) and e < M:
            return f"「{w.replace(' ?', ' ')}」のキャンペーン（{Y}年{M}月の時点で時期が過ぎている）"
    for mm in re.findall(r"(?<!\d)(\d{1,2})月(?:限定|末まで|中|のキャンペーン|キャンペーン)", t):
        if int(mm) < M and int(mm) >= M - 6 and not re.search(str(Y + 1), t): return f"{mm}月のキャンペーン（時期が過ぎている）"
    return ""
def counsel_only(t):
    t = nf(t)
    t = re.sub(r"体験トレーニングの(有無の)?記載なし", "", t)
    return "カウンセリング" in t and not re.search(r"体験|トレーニング|ストレッチ|整体|レッスン|セッション|お試し|トライアル", t)
DOW = "月火水木金土日祝"
def closed_days(s):
    s = re.sub(r"[（(][^）)]*営業[^）)]*[）)]", "", nf(s))  # 「なし（土日祝も営業）」の括弧は休みではない
    if not s: return set()
    if "不定" in s:  # 曜日も書いてあれば曜日と「不定休」の両方で比べる（「木曜・不定」と「月曜・不定」を一致にしない）
        rest = re.sub(r"不定休?日?|(定休|休館|休業|お休み|休み)日?", "", s).replace("平日", "月火水木金").replace("曜日", "").replace("曜", "")
        return {"不定休"} | {c for c in rest if c in DOW}
    _per = {w for w in ("年末年始", "GW", "ゴールデンウィーク", "お盆", "夏季", "祝") if w in s}  # 期間の休み（「年中無休」とは別の値）
    if _per and not re.search(r"[月火水木金土日](?:曜|・|、|,|\s|$)", re.sub(r"(定休|休館|休業|休み)日?|祝日?", "", s)):
        return {"休業期間:" + "・".join(sorted(_per))}
    if re.search(r"なし|無休|年中無休|無し", s): return set()
    s = re.sub(r"(定休|休館|休業|お休み|休み)日?", "", s)  # 「定休日」の「日」を日曜と数えない
    s = s.replace("平日", "月火水木金").replace("曜日", "").replace("曜", "")
    out = {c for c in s if c in DOW}
    return out
def pay_names(v):
    out = []
    for m in v.get("paymentMethods") or []:
        n = (m.get("paymentMethod") or {}).get("name") or PM.get(m.get("paymentMethodId"), "")
        if n: out.append(n)
    return out
def pay_norm(names):
    s = set()
    for n in names:
        n = nf(n)
        if n in CARDS or "カード" in n or n.lower() in ("visa", "mastercard", "jcb", "amex", "diners"): s.add("クレジットカード")
        elif "振込" in n: s.add("銀行振込")
        elif "現金" in n: s.add("現金")
        elif "paypay" in n.lower(): s.add("PayPay")
        elif "振替" in n or "引き落" in n or "引落" in n: s.add("口座振替")
        elif "ローン" in n or "分割" in n: s.add("分割・ローン")
        else: s.add(n)
    return s

ASR = {}
_af = os.path.join(OUT, "addr_search.csv")
if os.path.exists(_af):
    for _r in csv.DictReader(open(_af, encoding="utf-8-sig")): ASR[_r["店舗URL"]] = _r["メモ"]

def run(brand):
    global D
    O = json.load(open(os.path.join(OFF, brand + ".json"), encoding="utf-8")); C = O.get("common", {})
    D = O.get("checked", "2026-12-25")  # 確認日＝公式を書き写した日（official*.json の "checked"）
    rows = []; cat = {}
    def add(p, item, ours, off, judge, fix, src, memo="", until=""):
        assert judge in ("一致", "不一致", "公式に記載なし", "当サイト未掲載", "照合できない", "修正案"), judge
        if item.split("（")[0] in ("支払い方法", "体験", "入会金", "キャンペーン", "レンタル", "受付状況"): fix = concise(fix)
        elif item.startswith("料金"): fix = promo_strip(fix)
        elif item in ("営業時間", "アクセス"):
            fix = re.sub(r"「(.+)」", lambda m: "「" + short_where(m.group(1)) + "」", fix, count=1, flags=re.S)
        rows.append([p, S[p]["name"], item, ours, off, judge, fix, src, D if judge != "照合できない" else "", memo, until])
    for p in sorted(O["stores"]):
        o = O["stores"][p]; v = S[p]; src = o.get("src", "")
        st = o.get("status", "ok")
        if st in ("nostore", "refused"):
            add(p, "店舗の特定", v.get("address", ""), "", "照合できない", "", src or O.get("list_url", ""), o.get("memo", ""))
            cat[p] = ("確認できない", o.get("memo", "")); continue
        if st == "closed":
            add(p, "店舗の状態", v.get("address", ""), o.get("evidence", ""), "不一致", "", src, o.get("memo", ""))
            cat[p] = ("閉店（公式で確認）" if o.get("closed_confirmed") else "閉店・移転の疑い", o.get("memo", "")); continue
        need = []  # 未転記の主要項目
        hold = []  # 要確認（公開しない）の理由
        # 店舗名
        if o.get("name"):
            TOK = r"ANNEX|アネックス|PREMIUM|プレミアム|PRIVATE|プライベート|LITE|ライト|本店|2nd|II|Ⅱ|新館|別館|EAST|WEST|NORTH|SOUTH"
            tu = {t.upper() for t in re.findall(TOK, nf(v["name"]), re.I)}; to = {t.upper() for t in re.findall(TOK, nf(o["name"]), re.I)}
            if tu != to: add(p, "店舗名", v["name"], o["name"], "不一致", f"店名を「{o['name']}」に直す" if o.get("name_mismatch") else name_fix(v["name"], o["name"]), src, "店名の " + "・".join(sorted(tu ^ to)) + " の有無が公式と違う" + ("　" + o["name_memo"] if o.get("name_memo") else ""))
            else:
                def core(x): return re.sub(r"[\s・/／()（）\-－ー]|店$|店舗$", "", re.sub(r"店(?=[\s（(]|$)", "", nf(x).replace("通り", "通"))).lower()
                cu_, co_ = core(v["name"]), core(o["name"])
                _set = lambda x: set(re.split(r"[・/／]", re.sub(r"店$", "", nf(x).strip())))
                _part = len(_set(o["name"])) > 1 and _set(v["name"]) < _set(o["name"])  # 「田町店」と「田町・三田店」は一致にしない
                _part = _part or (len(_set(v["name"])) > 1 and _set(o["name"]) < _set(v["name"]))  # 当サイトの方が詳しい「恵比寿・広尾店」と公式「恵比寿店」も一致にしない
                if o.get("name_mismatch") or _part or not (cu_ == co_ or _set(v["name"]) == _set(o["name"]) or (cu_ and co_ and (cu_ in co_ or cu_.endswith(co_)))):  # 前にブランド名が付くだけの違いは一致（「博多筑紫口」と「博多」は一致にしない）
                    add(p, "店舗名", v["name"], o["name"], "不一致", f"店名を「{o['name']}」に直す" if o.get("name_mismatch") else name_fix(v["name"], o["name"]), src, ("店名が公式と違う　" + o.get("name_memo", "")).strip())
                else: add(p, "店舗名", v["name"], o["name"], "一致", "", src, o.get("name_memo", ""))
        # 市区町村の分類（一覧ページでの載る場所）
        if o.get("city"):
            _cu = (v.get("_wardName") or v.get("_cityName") or "")
            _ok = o["city"] in (_cu, v.get("_cityName") or "")
            add(p, "市区町村（一覧の載る場所）", f'{v.get("_prefName") or ""}{v.get("_cityName") or ""}{v.get("_wardName") or ""}', o["city"], "一致" if _ok else "不一致",
                "" if _ok else f"市区町村の分類を「{o['city']}」に直し、一覧ページでも{o['city']}に載せる", src, "当サイトの分類は公式の住所の市と同じ" if _ok else "")
        if o.get("publish_note"): add(p, "公開前の確認", "", "", "修正案", o["publish_note"], src)
        # 住所
        oa = o.get("address", "")
        if not oa: add(p, "住所", v.get("address", ""), "", "公式に記載なし", "", src); need.append("住所") if o.get("address") is None else None
        elif not (v.get("address") or "").strip(): add(p, "住所", "（記載なし）", oa, "当サイト未掲載", f"足す：{oa}", src)
        else:
            ka, ko = akey(v.get("address", "")), akey(oa)
            same = ka[0] == ko[0] and (ka[1] == ko[1] or ka[1].startswith(ko[1] + "-") or ko[1].startswith(ka[1] + "-"))
            if o.get("address_same"): same = True
            if not same and o.get("address_keep"):
                add(p, "住所", v.get("address", ""), oa, "一致", "", src, o["address_keep"])
            elif not same:
                _cf = ASR.get(p, "").startswith("当サイトの住所") and not o.get("address_resolved")
                add(p, "住所", v.get("address", ""), oa, "不一致", o.get("address_fix") or ("要確認（公開しない）：公式の中で住所が食い違う。地図・道順・予約ページ・お知らせで2つ以上の根拠がそろった住所を採用する" if _cf else f"公式の住所に更新：{oa}"), src, (o.get("address_memo") or ASR.get(p) or "番地が違う（公式の他店舗との照合は未実施）") + ("" if _cf else "　⚠公開前確認：アクセスと Google マップの口コミ・評点が旧住所の店のものでないか"))
                if _cf: hold.append("公式の中で住所が食い違う（" + ASR[p][:60] + "）")
            else:
                def bn(x): return re.sub(r"(\d)f", r"\1", re.sub(r"[()（）]", "", re.sub(r"〒?\d{3}-\d{4}", "", norm(x))))
                bo = bn(akey_strip(oa)); bu = bn(akey_strip(v.get("address", "")))
                diff_b = bo != bu and not (bo in bu or bu in bo)
                add(p, "住所", v.get("address", ""), oa, "一致", "" if o.get("address_same") else f"建物名・部屋番号を公式の表記「{oa}」に合わせる" if diff_b and len(norm(oa)) > len(addr_core(oa)) + 1 else "", src, o.get("address_same") or ("番地まで一致" + ("・建物名等の表記が異なる" if diff_b else "")))
        # アクセス
        oc = o.get("access", ""); our = v.get("access", "") or ""
        if not oc: add(p, "アクセス", our, "", "公式に記載なし", "", src)
        else:
            def pre(x): return re.sub(r"[（(][^）)]*[）)](?=駅)", "", re.sub(r"最寄り?駅\s*[:：]?", "", nf(x or "")))
            po, pu = apar(oc), apar(our)
            dj = re.search(r"(\S+?)駅\S*直結", nf(our))
            if not pu and dj and re.search(re.escape(dj.group(1)) + r"駅[^／]*直結", pre(oc)): add(p, "アクセス", our, oc, "一致", "", src, "駅直結の表記が公式にもある")
            elif not pu and (sts := re.findall(r"([^\s、,/・（）()：:]+?)駅", pre(our))) and all(re.sub(r"^.*[」「]", "", x) in nf(oc) for x in sts) and not re.search(r"徒歩\s*\d", nf(oc)):
                add(p, "アクセス", our, oc, "一致", "", src, "公式は駅名のみ（直結・分の記載なし）")
            elif not pu: add(p, "アクセス", our, oc, "当サイト未掲載" if not re.search(r"徒歩|駅", our) else "不一致", f"アクセスを「{oc}」に直す", src)
            else:
                def stn(x): return x.replace("なんば", "難波").replace("が", "ヶ").replace("ガ", "ヶ").replace("大阪難波", "難波")
                def same(a, b):  # 「市川真間」と「市川」は別の駅。「大宮東口」「六本木2番出口」は大宮・六本木
                    _x = lambda z: re.sub(r"(東|西|南|北|中央|[A-Za-z]?\d*[a-z]?番?)*(出口|口|改札)$", "", stn(z)) or stn(z)
                    a, b = _x(a), _x(b)
                    if a == b or a.endswith(b) or b.endswith(a): return True
                    K = r"(?![\u4e00-\u9fff々ヶ])"  # 後ろに漢字が続かない（「市川」と「市川真間」は別）
                    return (len(b) >= 2 and re.search(re.escape(b) + K, a) is not None) or (len(a) >= 2 and re.search(re.escape(a) + K, b) is not None)
                def hit(s, m): return any(same(s, a) and b == m for a, b in po)
                miss = [f"{s}駅{m}分" for s, m in pu if not hit(s, m)]
                nomin = [x for x in miss if not any(same(a, x.split("駅")[0]) for a, b in po) and re.search(re.escape(stn(x.split("駅")[0])) + r"(?!(?!駅)[\u4e00-\u9fff々ヶ])", stn(nf(oc)))]
                if miss and len(nomin) == len(miss):
                    add(p, "アクセス", our, oc, "一致", "", src, "公式は駅名のみで分の記載なし：" + "・".join(nomin)); miss = None
                if miss:
                    extra = [x for x in miss if not any(same(a, x.split("駅")[0]) for a, b in po) and not re.search(re.escape(stn(x.split("駅")[0])) + r"(?!(?!駅)[\u4e00-\u9fff々ヶ])", stn(nf(oc)))]
                    allo = all(any(same(s2, a) and b == m2 for s2, m2 in pu) for a, b in po)
                    if extra and len(extra) == len(miss) and allo:  # 公式は代表の駅だけ。当サイトの別の駅は「公式に記載なし」（247workout 報告）
                        add(p, "アクセス", our, oc, "公式に記載なし", "", src, (("公式の駅（" + "・".join(f"{a}駅{b}分" for a, b in po) + "）は一致。") if po else "公式に駅からの徒歩分数の記載なし。") + "当サイトの " + "・".join(extra) + " は公式に記載なし"); miss = None
                if miss is not None: add(p, "アクセス", our, oc, "一致" if not miss else "不一致", "" if not miss else f"アクセスを「{oc}」に直す", src, (("公式と違う：" + "・".join(miss)) if miss else "") + ("　" + o["access_memo"] if o.get("access_memo") else ""))
        # 営業時間・定休日（tomomi-2 1585949039445155912：営業時間と定休日を分けて判定。公式に無い定休日は載せない）
        oh = o.get("hours", ""); ocl = o.get("closed")
        ours_h = v.get("openingHours", "") or ""
        if not oh: add(p, "営業時間", ours_h.replace("\n", " / "), "", "公式に記載なし", "", src)
        elif not ours_h.strip(): add(p, "営業時間", "（記載なし）", oh, "当サイト未掲載", f"足す：{short_where(oh)}", src)
        else:
            okh = times(oh) == times(ours_h)
            add(p, "営業時間", ours_h.replace("\n", " / "), oh, "一致" if okh else "不一致", "" if okh else f"営業時間を「{oh}」に直す", src, o.get("hours_memo", "") if okh else "違い：時刻")
        _hn = nf(ours_h)
        _um = re.search(r"(定休日?[:：]?\s*[^\n/／]*|年中無休|無休|不定休|休館日?[:：]\s*[^\n/／]*|休館日\s*[月火水木金土日][^\n/／]*|休業日?[:：]?[^\n/／]*)", _hn)  # 「休館日などは営業時間が変わる場合があります」は定休日ではない
        ucl = _um.group(1).strip() if _um else ""
        _pre = re.search(r"([月火水木金土日祝][月火水木金土日祝、・,曜]*)\s*[:：]?\s*(?:曜日?)?\s*定休日?", _hn)  # 「月、木:定休日」型（曜日が前）
        if _pre: ucl = "定休日 " + _pre.group(1)
        if ocl is None or (not oh and ocl is None):
            if ucl and "店舗回答" in ucl: add(p, "定休日", ucl, "", "公式に記載なし", "", src, "店舗から直接もらった回答のため残す（tomomi-2 1585976820086603887・①〜③共通）")
            elif ucl: add(p, "定休日", ucl, "", "不一致", "定休日の記載を外す（公式に記載なし）", src, "公式に定休日の記載が無いため載せない")
            else: add(p, "定休日", "（記載なし）", "", "公式に記載なし", "", src)
        elif not ucl:
            add(p, "定休日", "（記載なし）", ocl, "当サイト未掲載", f"足す：定休日 {ocl}", src)
        else:
            cu = closed_days(re.sub(r"^.*?定休日?[:：]?", "", ucl) if "定休" in ucl and "不定" not in ucl else ucl)
            okc = cu == closed_days(ocl)
            _both = bool(re.search(r"無休", _hn) and re.search(r"不定", _hn))
            if _both: okc = False
            add(p, "定休日", ucl, ocl, "一致" if okc else "不一致", "" if okc else f"定休日を「{ocl}」に直す", src, "当サイトの欄に「年中無休」と「不定休」が両方ある" if _both else "")
        # 料金
        _cp = []
        plans = o.get("plans", C.get("plans")); psrc = o.get("price_src", C.get("price_src", src))
        _ps = lambda qs: "／".join(dict.fromkeys([psrc] + [q["src"] for q in qs if q.get("src")]))  # プランごとの出典ページも併記（tomomi-2 1585966832647413781）
        if plans:
            _cp = [q for q in plans if re.search(CAMP_RE, q.get("label", ""))]
            plans = [q for q in plans if not re.search(CAMP_RE, q.get("label", ""))]
            for q in _cp:
                _stq = stale_campaign({"text": q["label"], "until": q.get("until")}, D)
                add(p, "キャンペーン（条件つき料金）", "", q["label"], "当サイト未掲載", f"載せない（{_stq}）" if _stq else "料金表には入れない。載せるならキャンペーン欄に条件と一緒に書く", q.get("src", psrc), ("モニター・学生限定・初回限定・期間限定・人数限定などの条件つき価格　" + (q.get("memo") or "")).strip(), q.get("until", ""))
        # 受付状況など、公開時に載せる公式のお知らせ
        if o.get("notice"):
            add(p, "受付状況（公開時に載せる）", "", o["notice"]["text"], "当サイト未掲載", "載せる：" + short_text(o["notice"]["text"]) + f"（{D}確認）", o["notice"].get("src", src), "利用者に大事な情報")
        if o.get("plans_ask"):
            _ours = "／".join(f'{pl["name"]}：' + (f'{pl["price"]:,}円' if pl.get("price") is not None else "金額の記載なし") for pl in v.get("pricePlans") or [])
            add(p, "料金プラン", _ours or "（記載なし）", "料金は店舗にご確認ください（公式で料金が食い違う）", "不一致" if _ours else "公式に記載なし",
                f"料金欄を空にし、「料金は店舗にご確認ください」と公式の店舗ページ（{src}）への案内を入れる" + ("。当サイトの金額は外す" if _ours else ""), src, o["plans_ask"])
        elif plans is None: add(p, "料金プラン", "", "", "公式に記載なし", "", psrc, C.get("plans_memo", "")); 
        else:
            used = set()
            _ask = o.get("plans_ask_re", C.get("plans_ask_re")); _askc = o.get("plans_ask_count", C.get("plans_ask_count")); _askl = o.get("plans_ask_label", C.get("plans_ask_label")) or (_ask or "").replace("|", "・")
            _cnt = lambda x: int(x) if x is not None and str(x).isdigit() else None
            _isask = lambda name, c: bool((_ask and re.search(_ask, name)) or (_askc is not None and c == _askc))
            _omit = o.get("minutes_omit_re", C.get("minutes_omit_re"))
            if _ask or _askc is not None:  # 公式の中で料金だけが食い違う欄 → 「料金は店舗にご確認ください」＋店舗ページへの案内（tomomi-2 1585972849712046132）
                _am = o.get("plans_ask_memo", C.get("plans_ask_memo", "公式の中で料金が食い違う"))
                plans = [q for q in plans if not _isask(q["label"], q.get("count"))]
                _ao = [pl for pl in v.get("pricePlans") or [] if _isask(pl["name"], _cnt(pl.get("sessionCount")))]
                add(p, "料金プラン（店舗にご確認ください）", "／".join(f'{pl["name"]}：' + (f'{pl["price"]:,}円' if pl.get("price") is not None else "金額の記載なし") for pl in _ao) or "（記載なし）", "料金は店舗にご確認ください（公式の中で料金が食い違う）", "不一致" if _ao else "修正案",
                    f"「{_askl}」の欄を「料金は店舗にご確認ください」と公式の店舗ページ（{src}）への案内にする" + ("。当サイトのこの欄の金額は外す" if _ao else ""), src, _am)
            for pl in v.get("pricePlans") or []:
                cnt = pl.get("sessionCount"); cnt = int(cnt) if cnt is not None and str(cnt).isdigit() else None; mn = pl.get("minutes")
                if (_ask or _askc is not None) and _isask(pl["name"], cnt): continue
                if _omit and mn and re.search(_omit, pl["name"]):
                    add(p, "料金プラン（1回の分数）", f'{pl["name"]}：{mn}分' + (f"・{cnt}回" if cnt and o.get("count_omit") else ""), "1回の分数は公式の中で食い違う", "不一致", o.get("minutes_omit_fix") or "1回の分数は書かない（金額と回数だけ載せる）", psrc, o.get("minutes_omit_memo", C.get("minutes_omit_memo", ""))); mn = None
                    if o.get("count_omit"): cnt = None
                ours_s = f'{pl["name"]}：' + (f'{pl["price"]:,}円' if pl.get("price") is not None else "金額の記載なし") + (f"・{cnt}回" if cnt else "") + (f"・{mn}分" if mn else "")
                cand = [] if pl.get("price") is None else [i for i, q in enumerate(plans) if q["price"] == pl["price"] or (q.get("range") and q["range"][0] <= pl["price"] <= q["range"][1])]
                cand = [i for i in cand if not plans[i].get("name_re") or re.search(plans[i]["name_re"], pl["name"])]
                exact = [i for i in cand if (q := plans[i]) and (q.get("count") in (None, cnt) or cnt is None) and (q.get("minutes") in (None, mn) or mn is None)]
                if exact:
                    i = exact[0]; used.add(i); q = plans[i]
                    add(p, "料金プラン", ours_s, q["label"], "一致", "", _ps([q]), q.get("memo", ""))
                elif cand:
                    q = plans[cand[0]]; used.add(cand[0])
                    add(p, "料金プラン", ours_s, q["label"], "不一致", f"回数・時間を公式どおり（{q['label']}）に直す", _ps([q]), "金額は一致・回数か時間が違う")
                elif (kn := [q for q in plans if (k := re.sub(r"(コース|プラン|\s).*$", "", re.sub(r"^(定額プラン|定額|回数券|ダイエットプラン|スタンダードプラン) ", "", q["label"]))) and len(k) >= 2 and k in pl["name"] and q.get("count") is not None and cnt is not None and q.get("count") == cnt and (q.get("minutes") is None or mn is None or q.get("minutes") == mn)]):  # 回数（と時間）も同じときだけ「金額違い」（tomomi-2 1585959540984258611）
                    add(p, "料金プラン", ours_s, kn[0]["label"], "不一致", f"金額を公式どおり（{kn[0]['label']}）に直す", _ps([kn[0]]), "同じコース名で金額が違う")
                elif pl.get("price") is not None and (_cq := [q for q in _cp if q.get("price") == pl["price"]]):  # 当サイトの金額が公式の条件つき（キャンペーン）価格
                    add(p, "料金プラン", ours_s, _cq[0]["label"], "不一致", "条件つき（キャンペーン）の金額。料金表には通常価格を載せ、この金額はキャンペーン欄に条件と一緒に書く", _ps([_cq[0]]), "当サイトの金額は公式の条件つき価格と同じ")
                elif o.get("plans_unlisted", C.get("plans_unlisted")):
                    add(p, "料金プラン", ours_s, "", "公式に記載なし", "", psrc, o.get("plans_unlisted", C.get("plans_unlisted")))
                else:
                    add(p, "料金プラン", ours_s, "公式に同じ金額のプランなし", "不一致", "公式の料金表に差し替える：" + "／".join(q["label"] for q in plans if not q.get("exclude")), _ps([q for q in plans if not q.get("exclude")]))
            rest = [q for i, q in enumerate(plans) if i not in used and not q.get("hide") and not q.get("exclude")]
            _img = "　".join(dict.fromkeys(q["memo"] for q in plans if "画像から書き写し" in (q.get("memo") or "")))
            if rest: add(p, "料金プラン（当サイト未掲載）", "", "／".join(q["label"] for q in rest), "当サイト未掲載", "", _ps(rest), _img)
            if rest or any(r[0] == p and r[2] == "料金プラン" and r[5] == "不一致" for r in rows):
                full = [q["label"] for q in plans if not q.get("exclude")]
                add(p, "料金表（載せ直し案）", "", "／".join(full), "修正案", "店舗ページの料金表を公式の表に合わせて丸ごと載せ直す：" + "／".join(full) + (("。料金表に添える：" + o.get("plans_note", C.get("plans_note"))) if o.get("plans_note", C.get("plans_note")) else ""), _ps([q for q in plans if not q.get("exclude")]), "ストレッチのみ・法人向け・物販・オプションは除外" + ("。" + C.get("plans_unlisted") if C.get("plans_unlisted") else "") + ("。" + _img if _img else ""))
        # 料金が全部「一致」で載せ直し案の行が無い店にも、料金表の注記（人数限定・最低契約期間など）を付ける（tomomi-2 1585978165166211174）
        _KW = r"人数限定|最低\s*\d+\s*[かヶケカ箇]?月|最低契約|契約期間|継続が必要|継続必須|店舗により|店舗によって|店舗ごと|一部の店舗|一部店舗|対応していない|定員|年会費"
        _pl = [q for q in (o.get("plans", C.get("plans")) or []) if not q.get("exclude") or q.get("hide")]
        _lab = list(dict.fromkeys(q["label"] for q in _pl if re.search(_KW, q.get("label", "")) and not q.get("hide")))  # 条件が書かれたプラン
        _mt = [q.get("memo") or "" for q in _pl] + [str(o.get(k, C.get(k)) or "") for k in ("plans_memo", "plans_unlisted")]
        _mem = list(dict.fromkeys(m.group(1).strip("※ ") for t in _mt for m in re.finditer(r"「([^」]*(?:" + _KW + r")[^」]*)」", t)))  # 公式の注記の引用
        _pn = o.get("plans_note", C.get("plans_note"))
        _notes = list(dict.fromkeys(([_pn] if _pn else []) + [x for x in _mem if not (_pn and re.sub(r"ございます", "あります", re.split(r"。", x)[0]) in _pn)]))
        _rn = [r for r in rows if r[0] == p and r[2] == "料金表（載せ直し案）"]
        if _rn:
            _add = [x for x in _notes if x not in _rn[0][6]]
            if _add: _rn[0][6] += "。料金表に添える：" + "／".join(_add)
        elif _notes or _lab:
            add(p, "料金表（添え書き）", "", "／".join(_notes + _lab), "修正案", "料金表に添える：" + "／".join(_notes + [f"「{x}」の条件" for x in _lab]), psrc, "料金は一致。公式の注記・条件を料金表に添える（tomomi-2 1585978165166211174）")
        # 入会金
        fee = o.get("fee", C.get("fee")); _askf = o.get("ask_fields", C.get("ask_fields")) or {}
        uf = sorted({pl.get("membershipFee") for pl in v.get("pricePlans") or [] if pl.get("membershipFee") is not None})
        if "入会金" in _askf:  # 公式の中で料金だけが食い違う → 「店舗にご確認ください」（tomomi-2 1585972849712046132）
            add(p, "入会金", "・".join(f"{x:,}円" for x in uf) or "（記載なし）", "料金は店舗にご確認ください（公式の中で金額が食い違う）", "不一致" if uf else "修正案", f"入会金の欄を「店舗にご確認ください」と公式の店舗ページ（{src}）への案内にする" + ("。当サイトの金額は外す" if uf else ""), src, _askf["入会金"])
        elif fee is None: add(p, "入会金", "・".join(f"{x:,}円" for x in uf) or "（記載なし）", "", "公式に記載なし", "", psrc)
        else:
            fp = set(fee.get("prices", []))
            if not uf: add(p, "入会金", "（記載なし）", fee["text"], "当サイト未掲載", f"足す：{short_text(fee['text'])}", psrc, fee.get("memo", ""))
            else:
                ok = set(uf) <= fp
                f0 = (fee.get("prices") or [None])[0]
                if ok and f0 is not None and f0 not in uf:
                    add(p, "入会金", "・".join(f"{x:,}円" for x in uf), fee["text"], "不一致", fee.get("fix") or f"通常の{f0:,}円を主にし、条件付きの金額は添え書きにする", psrc, ("当サイトの値は条件付きの金額（通常は" + f"{f0:,}円）　" + fee.get("memo", "")).strip())
                else: add(p, "入会金", "・".join(f"{x:,}円" for x in uf), fee["text"], "一致" if ok else "不一致", fee.get("fix", "") if ok else f"入会金を「{short_text(fee['text'])}」に直す", psrc, fee.get("memo", ""))
        # 体験
        tr = o.get("trial", C.get("trial"))
        ut = v.get("trialPlan1Price"); ut = int(ut) if ut is not None and str(ut).isdigit() else None
        if "体験" in (o.get("ask_fields", C.get("ask_fields")) or {}):
            add(p, "体験", f"{ut:,}円" if ut is not None else "（記載なし）", "体験料金は店舗にご確認ください（公式の中で金額が食い違う）", "不一致" if ut is not None else "修正案", f"体験料金の欄を「店舗にご確認ください」と公式の店舗ページ（{src}）への案内にする" + ("。当サイトの金額は外す" if ut is not None else ""), src, (o.get("ask_fields") or C.get("ask_fields"))["体験"])
        elif tr is None: add(p, "体験", f"{ut:,}円" if ut is not None else "（記載なし）", "", "公式に記載なし", "", C.get("trial_src", psrc))
        elif ut is None: add(p, "体験", "（記載なし）", tr["text"], "当サイト未掲載", f"足す：{short_text(tr['text'])}", tr.get("src", psrc))
        elif ut == 0 and counsel_only(tr["text"]):  # 公式は無料カウンセリングだけ → 「体験 0円」は無料でトレーニングできるように読める（tomomi-2 1585970217631227985）
            add(p, "体験", "0円", tr["text"], "不一致", "体験の欄を「無料カウンセリング」に直す（公式は無料カウンセリングのみ。「体験 0円」だと無料でトレーニングできるように読める）", tr.get("src", psrc), tr.get("memo", ""))
        else:
            tp = tr.get("prices", [tr.get("price")]); ok = ut in tp
            if ok and ut != tp[0]:
                add(p, "体験", f"{ut:,}円", tr["text"], "不一致", (tr.get("fix") or f"通常の{tp[0]:,}円を主にし、条件付きの{ut:,}円は添え書きにする"), tr.get("src", psrc), ("当サイトの値は条件付きの金額（通常は" + f"{tp[0]:,}円）　" + tr.get("memo", "")).strip())
            else:
                add(p, "体験", f"{ut:,}円", tr["text"], "一致" if ok else "不一致", tr.get("fix", "") if ok else f"体験料金を「{short_text(tr['text'])}」に直す", tr.get("src", psrc), tr.get("memo", ""))
        # 支払い方法
        pay = o.get("payment", C.get("payment")); un = pay_names(v)
        if pay is None:
            if un: add(p, "支払い方法", "・".join(un), "", "不一致", "空欄にする（公式に支払い方法の記載なし）", C.get("payment_src", psrc), "公式に記載のない支払い方法は載せない")
            else: add(p, "支払い方法", "（記載なし）", "", "公式に記載なし", "", C.get("payment_src", psrc))
        else:
            po_, pu_ = set(pay["kinds"]), pay_norm(un)
            if pay.get("no_cards"):  # 公式の中でカード名だけが食い違う → カード名を載せない（tomomi-2 1585972849712046132）
                _nc = pay["no_cards"]; _hasc = [n for n in un if nf(n) in CARDS or nf(n).lower() in ("visa", "mastercard", "jcb", "amex", "diners", "american express", "diners club")]
                _ok = bool(un) and not _hasc and pu_ == pay_norm(_nc.split("・"))
                add(p, "支払い方法", "・".join(un) or "（記載なし）", pay["text"], "一致" if _ok else ("当サイト未掲載" if not un else "不一致"), "" if _ok else f"支払い方法を「{_nc}」に直す（" + pay.get("no_cards_reason", "カード名は載せない：公式の中でカード名が食い違う") + "）", pay.get("src", psrc), pay.get("memo", ""))
            elif not un: add(p, "支払い方法", "（記載なし）", pay["text"], "当サイト未掲載", f"足す：{short_pay(pay['text'], pay.get('kinds'))}", pay.get("src", psrc))
            else:
                extra = pu_ - po_
                _bn = [n for n in un if nf(n) in CARDS or nf(n).lower() in ("visa", "mastercard", "jcb", "amex", "diners")]
                _al = {"visa": ["visa"], "mast": ["master"], "jcb": ["jcb"], "amer": ["amex", "american", "アメックス", "アメリカン"], "amex": ["amex", "american", "アメックス", "アメリカン"], "dine": ["diners", "ダイナース"]}
                _pt = nf(pay["text"]).lower().replace(" ", "")
                _bx = [n for n in _bn if not any(a in _pt for a in _al.get(nf(n).lower().replace(" ", "")[:4], [nf(n).lower()]))]
                if _bx and not extra:
                    add(p, "支払い方法", "・".join(un), pay["text"], "不一致", f"支払い方法を「{short_pay(pay['text'], pay.get('kinds'))}」に直す（カード名 {'・'.join(_bx)} は公式に無い）", pay.get("src", psrc), "公式にカード名の記載なし"); _bx = "done"
                if _bx != "done": add(p, "支払い方法", "・".join(un), pay["text"], "一致" if not extra else "不一致", "" if not extra else f"支払い方法を「{short_pay(pay['text'], pay.get('kinds'))}」に直す", pay.get("src", psrc), ("公式に無い：" + "・".join(sorted(extra))) if extra else ("公式にはほかに " + "・".join(sorted(po_ - pu_)) if po_ - pu_ else "") )
        # レンタル
        rn = o.get("rental", C.get("rental"))
        ur = {RENTAL.get(x["itemId"], x["itemId"]): RTYPE.get(x["type"], x["type"]) for x in v.get("rentalItems") or []}
        us = "・".join(f"{k}:{t}" for k, t in ur.items()) or "（記載なし）"
        if rn is None: add(p, "レンタル", us, "", "公式に記載なし", "", C.get("rental_src", psrc))
        else:
            bad = [k for k, t in rn["items"].items() if t == "店舗に要確認" and ur and ur.get(k) != t] + [k for k, t in rn["items"].items() if t != "店舗に要確認" and k in ur and ur[k] != t and not (t in ("無料", "有料") and ur[k] == "レンタルあり") and not (t == "あり" and ur[k] in ("無料", "有料", "レンタルあり"))]
            if not ur: add(p, "レンタル", us, rn["text"], "当サイト未掲載", "", rn.get("src", psrc))
            else: add(p, "レンタル", us, rn["text"], "一致" if not bad else "不一致", "" if not bad else (rn.get("fix") or "レンタルを公式どおり（" + "・".join(f"{k}:{rn['items'][k]}" for k in bad) + "）に直す。条件：" + short_text(rn["text"])), rn.get("src", psrc))
        # キャンペーン
        cp = o.get("campaign", C.get("campaign"))
        _st = stale_campaign(cp, D) if cp else ""
        if cp and _st: add(p, "キャンペーン", "", cp["text"], "当サイト未掲載", f"載せない（{_st}）", cp.get("src", psrc), "季節・年月が過ぎたキャンペーンは載せない（tomomi-2 1585969230166233242）", cp.get("until") or "期限の記載なし")
        elif cp and (_sd := re.search(r"(20\d\d)[-/年.](\d{1,2})[-/月.](\d{1,2})日?(?:\([^)]*\))?\s*[〜~～]", nf(cp["text"]))) and tuple(int(x) for x in _sd.groups()) > tuple(int(x) for x in D.split("-")):
            add(p, "キャンペーン", "", cp["text"], "当サイト未掲載", f"まだ始まっていない（{_sd.group(1)}/{_sd.group(2)}/{_sd.group(3)}〜）。始まってから載せる", cp.get("src", psrc), "", cp.get("until") or "期限の記載なし")
        elif cp: add(p, "キャンペーン", "", cp["text"], "当サイト未掲載", "通常価格を主にし、「" + short_text(cp["text"]) + f"（{D}確認・" + (cp.get("until") or "期限の記載なし") + "）」を添える。期限を過ぎていたら載せない", cp.get("src", psrc), cp.get("memo", ""), cp.get("until") or "期限の記載なし")
        # 住所を公式のものに更新する店は、判定が「一致」でもアクセスを公式の内容に丸ごと差し替える。公式に無ければ空欄（tomomi-2 1585969230166233242・①〜③共通）
        if any(r[0] == p and r[2] == "住所" and r[6].startswith("公式の住所に更新") for r in rows):
            _oc = o.get("access", "")
            for r in rows:
                if r[0] == p and r[2] == "アクセス":
                    r[4] = _oc; r[5] = "不一致"
                    r[6] = f"アクセスを公式の内容に丸ごと差し替える：{short_where(_oc)}" if _oc else "アクセスの欄を空にする（公式にアクセスの記載なし）"
                    r[9] = ("住所を公式のものに更新するため、前の場所のアクセスを残さない　" + r[9]).strip()
        mine = [r for r in rows if r[0] == p]
        nm = sum(r[5] == "不一致" for r in mine)
        if o.get("hold"): hold.append(o["hold"])
        if hold: cat[p] = ("要確認（公開しない）", "／".join(hold))
        elif need: cat[p] = ("要修正", "未転記：" + "・".join(need))
        else: cat[p] = ("公開候補", f"不一致{nm}件の修正案あり" if nm else "")
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/{brand}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(H); w.writerows(rows)
    from collections import Counter
    json.dump({p: {"分類": c, "要点": n} for p, (c, n) in cat.items()}, open(f"{OUT}/{brand}.status.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(brand, len(cat), dict(Counter(c for c, _ in cat.values())), dict(Counter(r[5] for r in rows)))

for b in sys.argv[1:]: run(b)
