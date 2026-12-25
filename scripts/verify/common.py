"""店舗データの公式照合（2026-12-25〜・tomomi-2 指示 1585871961198956565）の共通部品。
結果は docs/verify-2026/results/<brand>.csv（項目ごとに 当サイトの値・公式の値・判定・出典URL・確認日）。
判定：一致／不一致／公式に記載なし／照合できない
・公式に無い項目は公式の値を空欄にし、推測で埋めない
・紹介文とキャッチコピーは書き換えない（食い違いだけ記録）
・getfit.jp と計測リンクは開かない
"""
import csv, json, re, unicodedata, html as _html, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COLS = ["店舗URL", "店舗名", "区分", "項目", "当サイトの値", "公式の値", "判定", "出典URL", "確認日", "メモ"]
RENTAL = {"8CMxu7D9N8vxonZd": "ウェア", "6yWXeMc7LMI1deai": "シューズ", "rmNeHCFxvd5Sf6Jt": "タオル"}
RTYPE = {"free": "無料", "paid": "有料", "unavailable": "レンタル不可", "rental": "レンタルあり"}


def stores():
    return json.load(open(os.path.join(ROOT, "data/stores.json"), encoding="utf-8"))


_VOID = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
_HID = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden", re.I)


def strip_hidden(h):
    """HTMLコメントと、画面に出ない要素（hidden属性・style の display:none / visibility:hidden・template）を除く。
    2026-12-25 tomomi-2 指摘：REP UP のコメント内の「目黒駅から徒歩3分」を公式の値として拾っていた。"""
    from html.parser import HTMLParser
    h = re.sub(r"<!--.*?-->", "<wbr>", h, flags=re.S)  # 中身は捨て、区切りは残す（React の <!-- --> 区切り）
    out = []; stack = []; skip = [0]

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag in _VOID:
                if not skip[0]: out.append(self.get_starttag_text())
                return
            a = dict(attrs)
            hid = "hidden" in a or tag == "template" or _HID.search(a.get("style") or "")
            stack.append((tag, bool(hid)))
            if hid: skip[0] += 1
            elif not skip[0]: out.append(self.get_starttag_text())
        def handle_startendtag(self, tag, attrs):
            if not skip[0]: out.append(self.get_starttag_text())
        def handle_endtag(self, tag):
            if tag in _VOID: return
            if not skip[0]: out.append(f"</{tag}>")  # 対応が取れなくても区切りとして残す
            # 対応する開始タグまで戻す（閉じ忘れの多いHTMLに備える）
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == tag:
                    for t, hid in stack[i:]:
                        if hid: skip[0] -= 1
                    del stack[i:]
                    return
        def handle_data(self, d):
            if not skip[0]: out.append(d)
        def handle_entityref(self, n):
            if not skip[0]: out.append(f"&{n};")
        def handle_charref(self, n):
            if not skip[0]: out.append(f"&#{n};")
    pr = P(convert_charrefs=False); pr.feed(h); pr.close()
    return "".join(out)


_DROP = re.compile(r"<!--.*?-->|<script\b.*?</script\s*>|<style\b.*?</style\s*>", re.S | re.I)


def text(h):
    # 左から順に1回で処理する（コメント内の <style> がコメント外まで食うのを防ぐ。hacogym で発生）
    h = _DROP.sub(lambda m: "<wbr>" if m.group(0).startswith("<!--") else "", h)
    h = strip_hidden(h)
    h = _html.unescape(re.sub(r"<[^>]+>", "\n", h))
    return "\n".join(l.strip() for l in h.split("\n") if l.strip())


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"[‐‑‒–—―ー−－]", "-", s)
    s = re.sub(r"\s+", "", s)
    s = s.replace("〜", "~").replace("～", "~")
    s = re.sub(r"(\d+)丁目(\d+)番(地)?(\d+)号?", r"\1-\2-\4", s)
    s = re.sub(r"(\d+)丁目(\d+)番地?", r"\1-\2", s)
    s = re.sub(r"(\d+)丁目", r"\1-", s)
    s = re.sub(r"(\d+)番地?の?", r"\1-", s)
    s = re.sub(r"(\d+)号", r"\1", s)
    s = s.replace("・", "/").replace("、", "/").replace(",", "/").replace("通り", "通")
    s = re.sub(r"(\d+)階", r"\1f", s).replace("号室", "").replace("(受付)", "").replace("（受付）", "")
    s = re.sub(r"-+", "-", s)
    s = re.sub(r"(?<!\d)-|-(?!\d)", "", s)
    return s.lower()


def addr_core(s):
    """建物名より前（番地まで）"""
    n = norm(s)
    m = re.match(r"(.*?\d+(?:-\d+)*)", n)
    return m.group(1) if m else n


def access_parts(s):
    """駅名と徒歩分数の組"""
    n = re.sub(r"\s*\n\s*(?=駅)", "", unicodedata.normalize("NFKC", s or "")).replace("「", "").replace("」", "")
    out = []
    for m in re.finditer(r"([^\s、,/・()（）「」]+)駅(?:[^徒]{0,20}?徒歩|[^\d徒]{0,12}?)\s*約?\s*(\d+)\s*分", n):
        st = re.sub(r"^.*(線|ライン|鉄道|電鉄|メトロ|地下鉄|各線|軌道|モノレール|市電|電車|エクスプレス)", "", m.group(1)) or m.group(1)
        st = re.sub(r"^(JR|東急|京王|小田急|西武|東武|京成|京急|阪急|阪神|近鉄|南海|名鉄|大阪メトロ|東京メトロ|都営|市営|地下鉄)", "", st) or st
        out.append((st[-8:].replace("ケ", "ヶ").replace("ノ", "の"), int(m.group(2))))
    return out


class Writer:
    def __init__(self, brand, date):
        self.brand, self.date, self.rows = brand, date, []

    def add(self, path, name, kubun, item, ours, official, judge, src, memo=""):
        assert judge in ("一致", "不一致", "公式に記載なし", "照合できない"), judge
        self.rows.append([path, name, kubun, item, ours, official, judge, src, self.date if judge != "照合できない" else "", memo])

    def save(self):
        p = os.path.join(ROOT, f"docs/verify-2026/results/{self.brand}.csv")
        with open(p, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(COLS); w.writerows(self.rows)
        return p
