#!/usr/bin/env python3
"""RIOT Personal Training Gym（/gyms/riot/*）の公式の値を書き写す（区分③やり直し）。
公式：riot-private-training-studio.com（Web検索・PR TIMES の運営会社リリースで特定。3店の住所が当サイトと一致）。
/<店>/access/（住所・最寄駅）、/<店>/price/（料金・体験・入会金）、/<店>/（体験キャンペーン・設備）
・営業時間・定休日・支払い方法の記載は公式に無い
・料金はすべて「￥7,000 / 1時間」等の表記のみで税込・税別の表記なし（店ごとに金額が違う：千葉・稲毛店は1 session ￥8,000）
・入会金 ￥5,000（体験後の入会で無料）。初回体験 木更津・市原 ￥3,000、千葉・稲毛 ￥5,000（各店トップでキャンペーン半額）
・コンディショニングストレッチ・キッズは除外（ストレッチ単体・子ども向け）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://riot-private-training-studio.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def num(x): return int(x.replace(",", "").replace("，", ""))
NT = "（税込・税別の表記なし）"
MAP = {"/gyms/riot/ichihara": "ichihara", "/gyms/riot/inage": "chiba", "/gyms/riot/kisarazu": "kisarazu"}
out = {"brand": "riot", "list_url": B, "common": {"payment": None, "payment_src": B + "kisarazu/price/"}, "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/riot.json"), encoding="utf-8"))["stores"]):
    k = MAP[p]; ac = rd(f"riot-private-training-studio_com_{k}_access_.html"); pr = rd(f"riot-private-training-studio_com_{k}_price_.html"); tp = rd(f"riot-private-training-studio_com_{k}_.html")
    m = re.search(r"ホーム \| Access \| (\S+店) \| 〒[\d\-]+ \| (.+?) \| TEL : [\d\-]+ \| (.+?) \| (?:駐車場|1Fが|PAGE TOP)", ac)
    nm, addr, acc = m.groups()
    seg = pr[pr.find("| 料金 |"):pr.find("PAGE TOP")]
    PL = []
    s1 = re.search(r"1 session \| ￥([\d,]+) / 1時間", seg); PL.append({"label": f"1 session ￥{s1.group(1)} / 1時間" + NT, "count": 1, "minutes": 60, "price": num(s1.group(1))})
    if (s4 := re.search(r"4 session / 回数券 \| ￥([\d,]+) / 月", seg)): PL.append({"label": f"4 session / 回数券 ￥{s4.group(1)} / 月" + NT, "count": 4, "minutes": None, "price": num(s4.group(1)), "name_re": "4回|回数券|session"})
    if (dt := re.search(r"デイタイム\(〜15時） \| ￥([\d,]+) / 月\(4回\)", seg)): PL.append({"label": f"デイタイム(〜15時） ￥{dt.group(1)} / 月(4回)" + NT, "count": 4, "minutes": None, "price": num(dt.group(1))})
    if (pa := re.search(r"ペアトレーニング \| ￥([\d,]+) / 1時間", seg)): PL.append({"label": f"ペアトレーニング ￥{pa.group(1)} / 1時間" + NT, "count": 1, "minutes": 60, "price": num(pa.group(1)), "memo": "1人あたりか2人分かの記載なし"})
    sp = re.search(r"短期パッケージ \| ￥([\d,]+)〜 / 3ヶ月〜（15回トレーニング）", seg)
    PL.append({"label": f"短期パッケージ ￥{sp.group(1)}〜 / 3ヶ月〜（15回トレーニング）" + NT, "count": 15, "minutes": None, "price": num(sp.group(1))})
    tr = re.search(r"初回体験 \| ￥([\d,]+) / 1時間", seg); fee = re.search(r"入会金 \| ￥([\d,]+) \| (体験後の入会で入会金無料！)", seg)
    o = {"src": B + f"{k}/access/", "name": nm, "address": addr, "access": acc.replace(" / ", "／"), "hours": None, "closed": None,
         "hours_memo": "公式（店舗トップ・Access・Price）に営業時間・定休日の記載なし",
         "price_src": B + f"{k}/price/", "plans": PL,
         "fee": {"text": f"入会金 ￥{fee.group(1)}（税表記なし）。{fee.group(2)}", "prices": [num(fee.group(1)), 0], "memo": "税込・税別の表記なし"}}
    tt = f"初回体験 ￥{tr.group(1)} / 1時間（税表記なし）"
    if k == "chiba":
        assert "初回体験 ¥５,０００ | ➡︎ キャンペーン中で半額" in tp and "¥５,０００➡︎ 半額 ¥２,５００" in tp and "オープン記念 | HP | 、LINEからの予約で体験半額！" in pr
        o["trial"] = {"text": tt + "。オープン記念・キャンペーン中：HP・LINEからの予約で半額 ¥2,500（カウンセリング付き）", "prices": [num(tr.group(1)), 2500], "src": B + f"{k}/price/"}
        assert "ウェアやシューズ・タオルのレンタルもあるので仕事後など手ぶらでOK！" in tp
        o["rental"] = {"text": "ウェアやシューズ・タオルのレンタルもあるので仕事後など手ぶらでOK！（料金の記載なし）", "items": {"ウェア": "あり", "シューズ": "あり", "タオル": "あり"}, "src": B + "chiba/"}
    else:
        assert re.search(r"¥３,０００ ?\| ?➡︎ ?(キャンペーンにつき半額|¥１,５００)|¥３,０００➡︎ ?¥１,５００", tp)
        o["trial"] = {"text": tt + "。店舗トップ：LINE・Web予約でキャンペーン ¥3,000→¥1,500（カウンセリング付き）", "prices": [num(tr.group(1)), 1500], "src": B + f"{k}/price/"}
        o["rental"] = None
    o["trial_src"] = B + f"{k}/price/"; o["rental_src"] = B + f"{k}/"
    if (cp := re.search(r"(ジェフユナイテッド市原・千葉昇格[２2][０0]％オフキャンペーン)", seg)):
        o["campaign"] = {"text": cp.group(1) + "（Price ページの見出し。割引の対象・期間は保存ページに記載なし）", "src": B + f"{k}/price/", "until": None}
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/riot.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o["name"], "|", o["address"], "|", o["access"], "|", [(q["label"][:30], q["price"]) for q in o["plans"]], o["fee"]["prices"], o["trial"]["prices"], bool(o.get("campaign")))
