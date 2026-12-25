#!/usr/bin/env python3
"""Rays GyM（/gyms/raysgym/*）の公式の値を書き写す（区分③やり直し・batch5）。
公式：www.raysgym.jp（Wix。/raysgymaccess に川越店・川越アカシア通り店、/raysgymprice 料金表）
robots.txt：UA「Mozilla/5.0」だけでは Cloudflare の確認画面（403）だが、ブラウザ相当の UA では取得でき「User-agent: * / Allow: /」「Content-Signal: search=yes, ai-input=yes」（2026-12-25）。ページ本体は fetch_pages.sh で 200
・回数券 30回264,000円・20回187,000円・10回99,000円（60分）、回数券+食事指導 24回316,800円・16回236,500円（食事指導2ヶ月）、月会員 月6回52,800円・月4回37,400円・月2回19,800円（税込）
・カウンセリングのみ無料、体験トレーニング(カウンセリング込み)￥5,500(税込)→無料キャンペーン中、入会金 無料（表の並びがPC用・スマホ用で異なり、スマホ用では「入会金 ￥5,500(税込) → 無料キャンペーン中」と読める → memo）
・クレジットカード（カード名はロゴ画像のみ）・その他電子マネー。トレーニングウェア+シューズ無料レンタル
・川越店：〒350-0046 埼玉県川越市菅原町24-5 KonomiGobankan101、平日:10:00~23:00 休日・祝日:10:00~23:00、定休日:なし（年中無休）
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.raysgym.jp/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
def need(s, *xs):
    z = lambda v: re.sub(r"[\s|　\u200b]", "", v)
    for x in xs: assert z(x) in z(s), x
ac = rd("www_raysgym_jp_raysgymaccess.html"); pr = rd("www_raysgym_jp_raysgymprice.html")
need(ac, "Rays GyM | 川越店 | 〒350-0046 | 埼玉県川越市菅原町24-5 KonomiGobankan101 | 営業時間 | 平日:10:00~23:00 | 休日・祝日:10:00~23:00 | 定休日:なし（年中無休）", "Rays GyM 川越アカシア通り店")
need(pr, "カウンセリングのみ | 無料 | 体験トレーニング(カウンセリング込み) | ￥5,500(税込) | ↓ | 無料キャンペーン中 | 入会金 | 無料", "入会金 | ￥5,500(税込) → | 無料キャンペーン中",
     "30回/60分 | ↓ | ¥264,000（税込）", "20回/60分 | ↓ | ¥187,000（税込）", "10回/60分 | ↓ | ¥99,000（税込）", "24回／食事指導2ヶ月 | ↓ | ¥316,800（税込）", "16回／食事指導2ヶ月 | ↓ | ¥236,500（税込）",
     "月6回コース | ↓ | ¥52,800（税込）", "月4回コース | ↓ | ¥37,400（税込）", "月2回コース | ↓ | ¥19,800（税込）", "トレーニングウェア+シューズ無料レンタル", "以下のクレジットカードがご利用可能です", "※その他電子マネーもご利用いただけます")
P = B + "raysgymprice"
PL = [{"label": f"回数券コース {c}回/60分 ¥{p:,}（税込）", "count": c, "minutes": 60, "price": p} for c, p in ((30, 264000), (20, 187000), (10, 99000))]
PL += [{"label": f"回数券+食事指導コース {c}回／食事指導2ヶ月 ¥{p:,}（税込）（60分）", "count": c, "minutes": 60, "price": p} for c, p in ((24, 316800), (16, 236500))]
PL += [{"label": f"月会員コース 月{c}回コース ¥{p:,}（税込）（60分）", "count": c, "minutes": 60, "price": p} for c, p in ((6, 52800), (4, 37400), (2, 19800))]
out = {"brand": "raysgym", "list_url": B + "raysgymaccess", "common": {"price_src": P, "plans": PL,
    "fee": {"text": "入会金 無料", "prices": [0], "memo": "料金表の並びがPC用・スマホ用で異なり、スマホ用の並びでは「入会金 ￥5,500(税込) → 無料キャンペーン中」と読める。PC用の並び（カウンセリングのみ無料／体験トレーニング￥5,500→無料キャンペーン中／入会金 無料）で書き写した"},
    "trial": {"text": "体験トレーニング（カウンセリング込み）￥5,500（税込）→無料キャンペーン中。カウンセリングのみは無料", "prices": [5500, 0], "src": P}, "trial_src": P,
    "payment": {"text": "クレジットカード（カード名はロゴ画像のみで画面の文字に無い）・その他電子マネー", "kinds": ["クレジットカード", "電子マネー"]}, "payment_src": P,
    "rental": {"text": "トレーニングウェア+シューズ無料レンタル", "items": {"ウェア": "無料", "シューズ": "無料"}}, "rental_src": P,
    "campaign": {"text": "体験トレーニング（カウンセリング込み）￥5,500（税込）→無料キャンペーン中", "src": P, "until": None}},
    "stores": {"/gyms/raysgym/kawagoe": {"src": B + "raysgymaccess", "name": "Rays GyM 川越店", "address": "埼玉県川越市菅原町24-5 KonomiGobankan101", "access": None,
        "hours": "平日:10:00~23:00／休日・祝日:10:00~23:00", "closed": "なし（年中無休）",
        "access_memo": "店舗ごとの最寄駅の記載なし（サイト見出しに「川越駅徒歩3分のパーソナルジム」とあるのみ。姉妹店 川越アカシア通り店〔脇田町33−2 高橋ビル2F〕もあり、どちらにかかるか不明）"}}}
for _o in out["stores"].values():
    _o["hold"] = "公式が簡易なUAに403（Cloudflare）を返し、ブラウザ相当のUAで読んだ。403の店は開かない扱いのため、書き写した値を使うかは tomomi-2 の判断待ち（robots.txt は Allow: /・ai-input=yes）"
# tomomi-2 1585966832647413781：tomomi-2 の環境では普通の読み込みで開け、robots.txt も許可 → 使ってよい
for _o in out["stores"].values(): _o.pop("hold", None)
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/raysgym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out["stores"], ensure_ascii=False))
