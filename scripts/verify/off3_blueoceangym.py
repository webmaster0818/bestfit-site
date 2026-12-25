#!/usr/bin/env python3
"""Blue Ocean Gym（/gyms/blueoceangym/*）の公式の値を書き写す（区分③やり直し）。
公式：www.blueocean-gym.com。各店舗ページ /store_shopinfo/<店>/（基本情報・会員様向けプラン・基本料金・体験料金）、/qanda/（支払い・レンタル）、トップのお知らせ
・神戸三宮店：トップのお知らせ「2026.12.1 神戸三宮店 閉店のお知らせ」で2026年11月30日閉店。店舗一覧（/store_shopinfo/）は新町・玉出帝塚山・箕面豊中の3店
・入会金11,000円（初月のみ）＋事務手数料3,300円（初月のみ）。ビジター体験（初回のみ）3,300円。新町・箕面豊中は「体験料金3,300円が今だけ０円」（2026/12/1〜12/28）
・支払い：Q&A「月会費のお支払用としてクレジットカード…毎月20日に自動決済」「完全キャッシュレス…店頭にてお支払いされる物に関してはPayPayまたは交通系、クレジットカード」
・レンタル：Q&A「レンタルのご用意はございません」（室内履きのシューズと動きやすい服装を用意）
・ストレッチプラン（ストレッチのみ）と、オプション（タンニング等・レディースプラス）は料金プランから除く
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SRC = sys.argv[1]; B = "https://www.blueocean-gym.com/"
def rd(n): return " | ".join(text(open(os.path.join(SRC, "pages", n), encoding="utf-8", errors="ignore").read()).split("\n"))
top = rd("www_blueocean-gym_com_.html"); qa = rd("www_blueocean-gym_com_qanda_.html"); lst = rd("www_blueocean-gym_com_store_shopinfo_.html")
CL = "2026.12.1　神戸三宮店 閉店のお知らせ | いつもBLUE OCEAN GYM 神戸三宮店をご利用いただき、誠にありがとうございます。 | このたび、当店舗は【2026年11月30日（月）】をもちまして閉店いたしました。"
assert CL in top
PAY = "※当店は完全キャッシュレス化とさせて頂いておりますので店頭にてお支払いされる物に関してはPayPayまたは交通系、クレジットカードがご使用頂けます。"
assert PAY in qa and "月会費のお支払用としてクレジットカードをお持ちください。ご登録させて頂き、毎月20日に自動決済となります。" in qa
assert "室内履きのシューズと動きやすい服装をご用意ください。レンタルのご用意はございませんので予めご了承ください。" in qa
LIST = "・".join(re.findall(r"Blue Ocean Gym – (\S+店)", lst[lst.find("HOME | 店舗情報"):lst.find("トップ | BOGとは", lst.find("HOME | 店舗情報"))]))
out = {"brand": "blueoceangym", "list_url": B + "store_shopinfo/", "common": {
    "fee": {"text": "入会金（初月のみ）11,000円（税込）・事務手数料（初月のみ）3,300円（税込）", "prices": [11000],
            "memo": "公式は入会金11,000円と事務手数料3,300円を別々に記載（当サイトの14,300円は両者の合計と同額）"},
    "payment": {"text": "月会費は登録のクレジットカードで毎月20日に自動決済。完全キャッシュレスで、店頭でのお支払いはPayPayまたは交通系、クレジットカード", "kinds": ["クレジットカード", "PayPay", "交通系電子マネー"], "src": B + "qanda/"},
    "payment_src": B + "qanda/",
    "rental": {"text": "レンタルのご用意はございません（室内履きのシューズと動きやすい服装を用意）。アメニティにタオル(110円)", "items": {"ウェア": "レンタル不可", "シューズ": "レンタル不可"}, "src": B + "qanda/"},
    "rental_src": B + "qanda/"}, "stores": {}}
PG = {"tamade": "store_shopinfo_tamade-tezukayamastore_", "toyonaka": "store_shopinfo_minotoyonakastore_", "shinmachi": "store_shopinfo_shinmachistore_"}
def P(seg, label, cnt, mn, price, needle):
    assert needle in seg, needle
    return {"label": label, "count": cnt, "minutes": mn, "price": price}
for p in sorted(json.load(open(os.path.join(ROOT, "docs/verify-2026/config/blueoceangym.json"), encoding="utf-8"))["stores"]):
    k = p.split("/")[-1]
    if k == "sannomiya":
        out["stores"][p] = {"status": "closed", "src": B, "evidence": "公式の店舗一覧：" + LIST + "／トップのお知らせ「2026.12.1 神戸三宮店 閉店のお知らせ」",
                            "memo": "公式トップのお知らせに「当店舗は【2026年11月30日（月）】をもちまして閉店いたしました」（2026-12-25確認）。店舗一覧・メニューにも神戸三宮店が無い（サイト名の【…神戸三宮】だけ残る）"}; continue
    u = B + PG[k].replace("_", "/").replace("store/shopinfo", "store_shopinfo"); s = rd(f"www_blueocean-gym_com_{PG[k]}.html")
    nm = re.search(r"HOME \| 店舗情報 \| ブルーオーシャンジム \| Blue Ocean Gym – (\S+店)", s).group(1)
    m = re.search(r"住所 \| 〒[\d\-]+ \| (.+?) \| アクセス \| (.+?) \| 営業時間 \| (.+?) \| ※定休日　(.+?) \| 電話番号", s)
    ad, ac, hr, cl = m.groups()
    o = {"src": u, "name": nm, "address": ad, "access": ac.replace(" | ", " "), "hours": hr, "closed": cl, "price_src": u, "trial_src": u,
         "hours_memo": "定休日は基本情報欄の「※定休日　火曜」を採った（同ページ下の電話受付欄は「定休日 火曜日」）"}
    assert "入会金 (初月のみ) | 11,000円（税込） | 事務手数料 (初月のみ) | 3,300円（税込）" in s and "ビジター体験（初回のみ） | 3,300円（税込）" in s
    PL = [P(s, "目標達成プログラム 2ヶ月集中プラン 週2回×2ヶ月＝合計16回 99,000円（税込・1回60分。入会金・事務手数料は別途）", 16, 60, 99000, "2ヶ月＝合計16回 | 99,000 | 円 (税込)" if k != "tamade" else "2ヶ月＝計16回 | 99,000 | 円 (税込)")]
    if k == "shinmachi":
        PL += [P(s, "目標達成プログラム 1ヶ月お試しプラン 週2回×1ヶ月＝合計8回 49,500円（税込・1回60分。平日17時までの予約に限る）", 8, 60, 49500, "週2回×1ヶ月＝合計8回 | 49,500 | 円 (税込)"),
               P(s, "30分集中プラン 1回当たり2,750円（税込・1回30分。別途月会費5,500円）", 1, 30, 2750, "30分集中プラン | 1回当たり | 2,750 | 円 (税込)")]
    if k == "toyonaka":
        PL += [P(s, "月回数プラン 月6プラン 月額33,000円（税込）", 6, None, 33000, "月６プラン | 月額 | 33,000 | 円 (税込)"),
               P(s, "月回数プラン 月8プラン 月額44,000円（税込）", 8, None, 44000, "月8プラン | 月額 | 44,000 | 円 (税込) | ゴルフ"),
               P(s, "ゴルフプラン 月4プラン 月額35,200円（税込）", 4, None, 35200, "月4プラン | 月額 | 35,200 | 円 (税込)"),
               P(s, "ゴルフプラン 月8プラン 月額70,400円（税込）", 8, None, 70400, "月8プラン | 月額 | 70,400 | 円 (税込)"),
               P(s, "マタニティプラン 5回券 27,500円（税込）", 5, None, 27500, "マタニティプラン | 5回券 | 27,500 | 円 (税込)"),
               P(s, "マタニティプラン 10回券 49,500円（税込）", 10, None, 49500, "10回券 | 49,500 | 円 (税込)"),
               P(s, "セミパーソナル（セッション月2回＋フリー利用付き・箕面豊中店限定）月額22,000円（税込・1回60分・月会費込み。入会金・事務手数料は別途）", 2, 60, 22000, "セミパーソナル | 月額 | 22,000 | 円 (税込) | 箕面豊中店限定プラン"),
               P(s, "ダイエットプログラム Tri-Method8週間 週3回×8週間＝合計24回 110,000円（税込・60分。入会金・事務手数料・月会費込み）", 24, 60, 110000, "週3回×8週間＝合計24回 | 110,000 | 円 (税込)")]
        o["plans_memo"] = "2ヶ月集中プランの「トレーニング回数」欄は「6回（週2回×2ヶ月）」、見出しと内容は16回"
    # ストレッチのみのプランは料金表から除く（exclude）。当サイトに載っている場合の突き合わせ用に値だけ持つ
    for lab, c, mn, pr_, nd in (("腰痛解消コース 4回×60分 22,000円（税込）", 4, 60, 22000, "腰痛解消コース | 4回×60分 | 22,000 | 円 (税込)"),
                                ("肩こり解消コース 8回×30分 26,400円（税込）", 8, 30, 26400, "肩こり解消コース | 8回×30分 | 26,400 | 円 (税込)"),
                                ("姿勢改善コース 8回×60分 38,500円（税込）", 8, 60, 38500, "姿勢改善コース | 8回×60分 | 38,500 | 円 (税込)")):
        q = P(s, "ストレッチプラン " + lab + "（ストレッチのみ・トレーニングは含まれない）", c, mn, pr_, nd); q["exclude"] = True; q["memo"] = "ストレッチのみのプラン（料金表の載せ直し案からは除く）"; PL.append(q)
    PL.append(P(s, "都度払いプラン（レギュラー会員）パーソナルトレーニング1回60分（ストレッチ込）5,500円（税込）。月会費11,000円（税込）", 1, 60, 5500, "月会費 | 11,000円（税込） | パーソナルトレーニング1回60分"))
    o["plans"] = PL
    if "体験料金3,300円が今だけ０円実施中！" in s:
        o["trial"] = {"text": "ビジター体験（初回のみ）3,300円（税込）。体験料金3,300円が今だけ０円（2026年12月1日～12月28日）", "prices": [3300, 0], "src": u}
        o["campaign"] = {"text": "体験料金3,300円が今だけ０円（ブルーオーシャンジムを初めて利用する方のみ）", "src": u, "until": "2026年12月28日(月)"}
    else:
        assert "トレーニングやストレッチを3,300円で体験できます。" in s and "今ならお得な無料キャンペーン中です。" in s
        o["trial"] = {"text": "ビジター体験（初回のみ）3,300円（税込）", "prices": [3300], "src": u,
                      "memo": "店舗ページに「今ならお得な無料キャンペーン中です」「期間：2026年12月1日～12月28日」の文はあるが、同じ枠の金額は「3,300円で体験できます」「体験料金3,300円」で0円の記載なし"}
    out["stores"][p] = o
# 公式のお知らせで閉店を確認（tomomi-2 も 1585955201142095963 で確認）→「閉店（公式で確認）」
out["stores"]["/gyms/blueoceangym/sannomiya"]["closed_confirmed"] = True
json.dump(out, open(os.path.join(ROOT, "docs/verify-2026/official3/blueoceangym.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p, o in out["stores"].items(): print(p.split("/")[-1], o.get("status", ""), o.get("name"), "|", o.get("address"), "|", o.get("access"), "|", o.get("hours"), "|", o.get("closed"), "|", len(o.get("plans", [])), o.get("evidence", "")[:60])
