#!/usr/bin/env python3
"""加圧ビューティーテラス（/gyms/kbt/*）の公式の値を書き写す（区分③やり直し）。
公式：beauty-terrace.jp/shop/<店>/（住所・営業時間・定休日・最寄駅）、/campain/（体験価格）、/shop/（店舗一覧）
・コース料金（当サイトの短時間ダイエットコース等）は公式に金額の記載なし
・体験：加圧トレーニング 通常9,900円 → お試し価格3,000円（/campain/ の体験コース一覧）
・有楽町ルミネ店は公式の店舗一覧（6店：銀座マロニエゲート1・池袋・新宿・町田・横浜・うめだ）に無い
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://beauty-terrace.jp"
def page(n): return " | ".join(text(open(os.path.join(SRC, "pages", f"beauty-terrace_jp_{n}.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
MAP = {"/gyms/kbt/melsaginza": "shop_ginza-marronniergate1_", "/gyms/kbt/ikebukuro": "shop_ikebukuro-tobu_", "/gyms/kbt/machida": "shop_machida-odakyu_",
       "/gyms/kbt/shinjuku": "shop_shinjuku-keio_", "/gyms/kbt/umeda": "shop_umeda-hankyu_", "/gyms/kbt/yokonewman": "shop_yokohama-newoman_"}
lst = page("course_")
out = {"brand": "kbt", "list_url": B + "/shop/", "common": {
    "plans": [], "plans_unlisted": "公式サイトにコース料金の記載なし（体験価格のみ）", "price_src": B + "/campain/",
    "fee": None, "payment": None, "payment_src": B + "/qa/", "rental": None, "rental_src": B + "/qa/",
    "trial": {"text": "加圧トレーニング体験（約30分）通常価格9,900円（税込）→お試し価格3,000円（税込）", "prices": [3000, 9900], "src": B + "/campain/",
              "fix": "通常9,900円を主にし、「お試し価格3,000円」を添える"}},
    "stores": {}}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/kbt.json"), encoding="utf-8"))["stores"]):
    if p not in MAP:
        out["stores"][p] = {"status": "closed", "src": B + "/shop/", "evidence": "公式の店舗一覧：" + "・".join(re.findall(r"(?:東京都|神奈川県|大阪府) \| (\S+店)", lst[lst.find("Store | 店舗一覧"):])),
                            "memo": "公式の店舗一覧（/shop/・トップ・コース一覧のStore欄）に有楽町ルミネ店が無い（2026-12-25確認）。閉店の告知は保存したページに無い"}; continue
    s = page(MAP[p]); u = B + "/" + MAP[p].replace("_", "/").replace("shop/", "shop/", 1)
    u = B + "/shop/" + MAP[p][5:-1] + "/"
    o = {"src": u, "price_src": B + "/campain/"}
    m = re.search(r"加圧ビューティーテラス \| (\S+店) \| 住所 \| (?:〒[\d\-]+ \| )?(.+?) \| 電話番号 \| .+? \| 営業時間 \| (.+?) \| 定休日 \| (.+?) \| 最寄駅 \| (.+?) \| Photo", s)
    o["name"], o["address"], o["hours"], o["closed_text"], o["access"] = m.groups()
    o["closed"] = o["closed_text"]
    o["access"] = re.split(r" \| 施設詳細", o["access"])[0].replace(" | ", "／")
    if p == "/gyms/kbt/yokonewman":
        NEWS = B + "/news/%e5%ba%97%e8%88%97%e7%a7%bb%e8%bb%a2%e3%81%ae%e3%81%8a%e7%9f%a5%e3%82%89%e3%81%9b/"
        n = " | ".join(text(open(os.path.join(SRC, "pages", "beauty-terrace_jp_news_iten_.html"), encoding="utf-8", errors="ignore").read()).split("\n"))
        assert "横浜NEWoMan店は､店舗リニューアルのため、下記に移転" in n and "高島2-18-1" in n
        o["name_mismatch"] = True
        o["name_memo"] = "公式の店名は「横浜店」。2026/04/01「店舗移転のお知らせ」で横浜NEWoMan店がそごう横浜店9Fへ移転し「横浜店」として4/3オープン（" + NEWS + "）"
        o["address_resolved"] = True
        o["address_memo"] = "店舗ページと公式のお知らせ（2026/04/01 店舗移転のお知らせ）の2つが高島2-18-1 横浜新都市ビル（そごう横浜店）9Fで一致。当サイトの南幸1-1-1 NEWoMan横浜3F は移転前の住所"
        o["access_memo"] = "公式の最寄駅欄にある施設案内（施設詳細・shimin-floor.jp・フロアマップの区画）はアクセスではないため除いた"
    out["stores"][p] = o
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/kbt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("evidence", "")[:80])
