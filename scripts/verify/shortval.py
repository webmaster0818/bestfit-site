"""店舗ページに載せる値を、公式の文章から事実だけの短い形にする（tomomi-2 1585959540984258611・1585961413837455462）。
・支払い方法：手段の名前を「・」でつなぎ、分割の最大回数と「〇〇コースは△△のみ」型の条件だけ添える
・入会金・体験など：書き写し時の注記（表記なし＝…／よくある質問 など）、敬語の案内文、宣伝文を外す
公式の文章そのものは「公式の値」の欄に残る。
"""
import re, unicodedata

ORDER = ["クレジットカード", "デビットカード", "銀行振込", "現金", "口座振替", "PayPay", "Alipay", "LINE Pay", "au PAY",
         "メルペイ", "楽天Pay", "QUICPay", "iD", "交通系IC", "電子マネー", "QRコード決済", "キャッシュレス決済", "電子決済", "分割払い"]
ALIAS = {"分割・ローン": "分割払い", "LINEPay": "LINE Pay", "auPay": "au PAY", "交通系ICカード": "交通系IC", "交通系電子マネー": "交通系IC",
         "各種決済サービス": "キャッシュレス決済", "タッチ決済": "キャッシュレス決済"}
KW = [("クレジットカード", r"クレジット|カード決済|カード払|カード[（(]|[・、/／]カード|^カード|VISA|Visa|ビザ"), ("デビットカード", r"デビット"),
      ("銀行振込", r"振込|振り込"), ("現金", r"現金"), ("口座振替", r"口座振替|口座分割|月謝"),
      ("PayPay", r"PayPay|ペイペイ"), ("Alipay", r"Alipay|アリペイ"), ("LINE Pay", r"LINE\s?[Pp]ay|LINEペイ"),
      ("au PAY", r"au\s?P[Aa][Yy]|auペイ"), ("メルペイ", r"メルペイ"), ("楽天Pay", r"楽天\s?[Pp]ay"), ("QUICPay", r"QUICPay"),
      ("iD", r"(?<![A-Za-z])iD(?![A-Za-z])"), ("交通系IC", r"交通系"), ("電子マネー", r"電子マネー"),
      ("分割払い", r"分割|ローン|\d+回払")]
NEG = r"(取り扱っておりません|取扱いなし|お取り扱いしておりません|ご利用いただけません|使えません|不可|対応しておりません)"


def _nf(s): return unicodedata.normalize("NFKC", s or "")


def pay_kinds(text):
    t = _nf(text)
    out = []
    for k, rx in KW:
        if not re.search(rx, t): continue
        # 「現金は取り扱っておりません」のような否定だけで出てくる手段は外す
        hits = [m.start() for m in re.finditer(rx, t)]
        if all(re.match(r"[^。]{0,8}" + NEG, t[h:]) for h in hits) and not re.search(r"分割払いはご利用いただけません", t[hits[0]:hits[0] + 20] if k != "分割払い" else ""):
            continue
        if k == "分割払い" and re.search(r"一括払いのみ", t) and not re.search(r"分割(も|が)?(可|対応|払いに対応|でのお支払い|払い可)|最大\d+", t): continue
        out.append(k)
    if "デビットカード" in out and "クレジットカード" in out and not re.search(r"クレジット|VISA|Visa|カード決済|カード払", t): out.remove("クレジットカード")
    return out


def pay_conditions(text):
    t = _nf(text)
    cond = []
    ns = {next(g for g in m.groups() if g and g.isdigit()) for m in re.finditer(r"最大\s*(\d+)\s*(回|分割)|(\d+)\s*回払いまで|[〜~～]\s*(\d+)\s*回(払い)?|(\d+)\s*分割まで", t)}
    if len(ns) == 1: cond.append(f"分割は最大{ns.pop()}回")  # 回数が手段ごとに違うときは添えない
    for m in re.finditer(r"([^。、・／/（）()【】「」\s]{1,14}(コース|プラン|回数券|入会金|月会費|体験|月謝))(の方)?(は|では)([^。（）()]{1,22}?)(のみ|不可|できません|ご利用いただけません)", t):
        c = f"{m.group(1)}は{m.group(5)}{'のみ' if m.group(6) == 'のみ' else '不可' if m.group(6) else ''}"
        c = re.sub(r"(払い|でのお支払い|の引き落とし|での決済|となります|承っております)", "", c).replace("のみのみ", "のみ")
        if len(c) <= 26 and c not in cond: cond.append(c)
    m = re.search(r"クレジットカード(?:払い|決済)?は[、,]?\s*([^。]{1,40}?)(?:の(?:お)?支払い)?のみ", t)
    if m:
        what = re.sub(r"[（(][^）)]*[）)]", "", m.group(1)).strip()
        c = f"クレジットカードは{what}のみ"
        if len(c) <= 30 and c not in cond: cond.append(c)
    for m in re.finditer(r"※?([^。、・／/（）()\s]{1,10})のみ(現金|クレジットカード|カード|振込)[^。]{0,4}(可能|可|対応)", t):
        c = f"現金は{m.group(1)}のみ" if m.group(2) == "現金" else f"{m.group(2)}は{m.group(1)}のみ"
        if c not in cond: cond.append(c)
    return cond[:3]


def short_pay(text, kinds=None):
    ks = [ALIAS.get(k, k) for k in (kinds or [])] or pay_kinds(text)
    ks = [k for k in ORDER if k in ks] + [k for k in dict.fromkeys(ks) if k not in ORDER]
    if not ks: return ""
    _t = unicodedata.normalize("NFKC", text or "")
    if re.search(r"J\s*-?\s*デビット", _t) and re.search(r"クレジットデビット[^。]*?(使用いただけません|使えません|不可|ご利用いただけません)", _t):
        ks = ["デビットカード（J-Debit のみ）" if k == "デビットカード" else k for k in ks]  # tomomi-2 1585970217631227985
    cond = pay_conditions(text)
    if "分割払い" not in ks: cond = [c for c in cond if not c.startswith("分割は最大")]
    return "・".join(ks) + (f"（{'／'.join(cond)}）" if cond else "")


def short_text(t):
    """入会金・体験・キャンペーン等の値を事実だけにする"""
    t = _nf(t)
    t = re.sub(r"[（(][^（）()]*(表記なし|公式の文字|記載なし|よくある質問|Q\s?&\s?A|FAQ|特定商取引|特商法|ページ|/[a-z0-9_-]+/?)[^（）()]*[）)]", "", t)
    t = re.sub(r"(?:^|。)[^。]*(ございます|いただけ|いただき|ください|承って|おります|お気軽|ぜひ|お得|嬉し)[^。]*", "。", t)
    t = re.sub(r"ミニマムで|[、・]?\s*月々[\d,]+円[〜~]?", "", t)
    t = re.sub(r"[！!]+|♪", "", t)
    t = re.sub(r"(よくある質問|Q&A|FAQ|店舗ページ(の)?(FAQ|Q&A)?)\s*[:：]\s*", "", t)
    t = re.sub(r"。{2,}", "。", t); t = re.sub(r"^[。、\s]+|[。、\s]+$", "", t)
    t = re.sub(r"（\s*[・、]?", "（", t); t = re.sub(r"（\s*）", "", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def short_where(t):
    """営業時間・アクセスの値から案内文の敬語を外す（事実は残す）"""
    t = _nf(t).replace("：", ":")
    t = re.sub(r"[（(]\s*※?\s*([^（）()]+?)に?ご来店の際は、?事前にお問い合わせください[）)]", r"（\1は要事前問い合わせ）", t)
    segs = re.split(r"\s*[／/]\s*", t)
    keep = [seg for seg in segs if not re.search(r"いただけます|ください|ございます|おります", seg)]
    if keep and len(keep) < len(segs): t = "／".join(keep)  # 外す区切りがあるときだけつなぎ直す（「本線/駅」の / はそのまま）
    return t.strip()
