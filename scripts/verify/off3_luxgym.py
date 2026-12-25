#!/usr/bin/env python3
"""LUX GYM（/gyms/luxgym/*）の公式の値を書き写す（区分③やり直し）。
・赤坂店：luxgym-tokyo.com（トップ：住所・営業時間、/course/：ライト29,700円・スタンダード55,000円・エグゼクティブ99,000円、入会金20,000円→キャンペーン中0円、/commerce/：支払い）
・田町・三田店：luxgym-mita.com（赤坂店サイトの「系列店」リンク。トップ：住所・営業時間・入会金22,000円→無料キャンペーン（先着10名）、/price/：エグゼクティブ99,000円・スタンダード59,000円・ライト32,000円・ビジター11,000円・体験トライアル5,000円）
・最寄り駅・徒歩分数・定休日の記載は両店とも無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; A = "https://luxgym-tokyo.com/"; M = "https://luxgym-mita.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read().replace("\u200b", "")).split("\n"))
at = rd("luxgym-tokyo_com_.html"); ac = rd("luxgym-tokyo_com_course_.html"); acm = rd("luxgym-tokyo_com_commerce_.html")
mt = rd("luxgym-mita_com_.html"); mp = rd("luxgym-mita_com_price_.html"); mcm = rd("luxgym-mita_com_commerce_.html")
def n(x): return int(x.replace(",", ""))
out = {"brand": "luxgym", "list_url": A, "common": {}, "stores": {}}
# 赤坂
PA = []
for en, ja in (("Standard", "スタンダードプラン"), ("Light", "ライトプラン"), ("Executive", "エグゼクティブプラン")):
    m = re.search(en + r" Plan \| 初期費用 \| 入会金 \| ([\d,]+)円\(税込\) \| ↓ \| キャンペーン中につき \| 入会金 \| (\S+) \| 円 \| 月額 \| ([\d,]+)円 \| \(税込\) \| 内容 \| ・利用回数：(\S+) \| ・トレーニング時間：(\d+)分", ac)
    cnt = re.search(r"月(\d+)回", m.group(4))
    PA.append({"label": f"{ja}（{en} Plan）月額{m.group(3)}円（税込）・利用回数：{m.group(4)}・50分", "count": int(cnt.group(1)) if cnt else None, "minutes": int(m.group(5)), "price": n(m.group(3))})
    assert m.group(1) == "20,000" and m.group(2) == "０"
assert "お支払い方法 | クレジットカード決済 | 現金 |" in acm
m = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \| TEL", at)
out["stores"]["/gyms/luxgym/akasaka"] = {"src": A, "name": "LUX GYM 赤坂店", "address": m.group(1) + " " + m.group(2).replace("　", " "), "access": "", "hours": m.group(3), "closed": None,
    "access_memo": "公式に最寄り駅・徒歩分数の記載なし", "price_src": A + "course/", "plans": PA,
    "fee": {"text": "入会金20,000円(税込)↓キャンペーン中につき入会金０円", "prices": [20000, 0]},
    "trial": None, "trial_memo": "赤坂店サイトに体験料金の記載なし（「体験予約」ボタンのみ）",
    "payment": {"text": "クレジットカード決済・現金（特定商取引法に基づく表示）", "kinds": ["クレジットカード", "現金"]}, "payment_src": A + "commerce/",
    "rental": {"text": "レンタルウエア・レンタルシューズ 各300円(税込)・セット割500円(税込)、月額 各2,000円(税込)・セット割3,000円(税込)。エグゼクティブプランはウェア・シューズ無料レンタル", "items": {"ウェア": "有料", "シューズ": "有料"}},
    "campaign": {"text": "キャンペーン中につき入会金0円（通常20,000円）", "src": A + "course/", "until": None}}
# 田町・三田
PM = []
for ja, en in (("エグゼクティブコース", "executive"), ("スタンダードコース", "standard"), ("ライトコース", "light")):
    seg = mp[mp.find(ja + "に含まれる内容"):]
    m = re.search(r"月額料金 \| ([\d,]+)円\(税込\) \| 利用回数 \| (.+?) \| トレーニング時間 \| 1 回 (\d+) 分", seg)
    cnt = re.search(r"月 (\d+) 回", m.group(2))
    PM.append({"label": f"{ja} 月額{m.group(1)}円（税込）・利用回数：{m.group(2).replace(' ', '')}・1回50分", "count": int(cnt.group(1)) if cnt else None, "minutes": int(m.group(3)), "price": n(m.group(1))})
v = re.search(r"ビジター \| visitor \| .+? \| トレーニング \| 1 回 \| ([\d,]+) \| 円\(税込\)", mp)
PM.append({"label": f"ビジター（非会員）1回 {v.group(1)}円（税込）", "count": 1, "minutes": None, "price": n(v.group(1))})
t = re.search(r"体験当日の入会で体験料金全額キャッシュバックキャンペーン実施中！ \| パーソナル \| トレーニング料金 \| トレーニング \| (\d+) 分 \| ([\d,]+) \| 円\(税込\) \| ＋ \| カウンセリング \| (\d+) 分", mp)
assert "各コース入会金22,000円 | ↓ | 只今無料キャンペーン中！(先着10名)" in mt and "お支払い方法 | クレジットカード決済・現金" in mcm
m = re.search(r"所在地 \| 〒 [\d\-]+ \| (.+?) \| (.+?) \| 営業時間 \| (.+?) \|", mt)
out["stores"]["/gyms/luxgym/mita"] = {"src": M, "name": "LUX GYM 田町・三田店", "address": m.group(1) + " " + m.group(2), "access": "", "hours": m.group(3), "closed": None,
    "access_memo": "公式に最寄り駅・徒歩分数の記載なし（赤坂店サイトのお知らせに「三田駅、白金高輪駅か…」の抜粋があるのみ）", "price_src": M + "price/", "plans": PM,
    "fee": {"text": "各コース入会金22,000円（税込）→只今無料キャンペーン中！(先着10名)", "prices": [22000, 0]},
    "trial": {"text": f"体験トライアル（トレーニング{t.group(1)}分＋カウンセリング{t.group(3)}分）{t.group(2)}円(税込)。体験当日の入会で体験料金全額キャッシュバック", "prices": [n(t.group(2)), 0], "src": M + "price/"},
    "payment": {"text": "クレジットカード決済・現金（特定商取引法に基づく表示）", "kinds": ["クレジットカード", "現金"]}, "payment_src": M + "commerce/",
    "rental": {"text": "ウェア / シューズ 各300円(税込)・セット割500円(税込)、月額（単体）2,000円(税込)・月額（セット割）3,000円(税込)。エグゼクティブコースはウェア・シューズ無料レンタル", "items": {"ウェア": "有料", "シューズ": "有料"}},
    "campaign": {"text": "入会金22,000円が無料（先着10名）／体験当日の入会で体験料金全額キャッシュバック", "src": M + "price/", "until": None},
    "name_memo": "公式は「LUX GYM 田町・三田店」（luxgym-mita.com）"}
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/luxgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("name"), "|", o.get("address"), "|", o.get("hours"), [(q["label"], q["price"]) for q in o["plans"]])
