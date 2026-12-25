#!/usr/bin/env python3
"""店舗ご本人（運営会社）から修正依頼があった店で、依頼で直した項目に今回の修正案（不一致）が出ていないかを調べる（tomomi-2 1585955201142095963）。
依頼と commit は git log から拾った一覧（OWNER）。ぶつかる項目は直さず、一覧で知らせる。
出力：docs/verify-2026/redo/owner-conflicts.csv"""
import csv, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
V = os.path.join(ROOT, "docs/verify-2026")
# 店舗URL: (依頼, commit, 依頼で直した stores.json の項目)
OWNER = {
 "/gyms/lifemake/hashima": ("岐阜羽島店 小林様の修正依頼（12/18・12/19）", "133869c・8a906f0・e310ef1", "access address openingHours trialPlanSupplement pricePlans minPlanLabel url"),
 "/gyms/lifemake/motosu": ("岐阜本巣店の訂正依頼（12/22）", "d775cc4", "access openingHours"),
 "/gyms/asmake/tachikawa": ("ASmake 立川店の訂正依頼（11/1）", "4185904", "access address openingHours pricePlans trialPlan1Price trialDiscountInfo trialTrainingRequiredItems features"),
 "/gyms/lore/jiyuugaoka": ("LORE 自由が丘の依頼（10/17：コース料金の金額を載せない）", "15a5eb9", "pricePlans"),
 "/gyms/tpg/toyosu": ("TPG 豊洲店の依頼（11/29：公式サイトの表示）", "14e787b", "url"),
 "/gyms/quickpersonal/chiba": ("QUICK PERSONAL 千葉駅前 吉野様の申告（11/4）", "2b553ca", "features tags"),
}
for s in "jozenji sendai yamagata".split(): OWNER[f"/gyms/tryve/{s}"] = ("TRYVE 運営会社の依頼（10/14）", "5d1f3bc", "pricePlans trialPlan1Price trialPlan1TrainingTime trialPlanSupplement lead catchcopy")
BHL = "chihaya efukuoka fujisaki fukutsu-fukuma kasugahara kurume meinohama ohashi ohori ooe-suizenji ropponmatsu sumiyoshi takamiya yakuin"
for s in BHL.split(): OWNER[f"/gyms/bodyhl/{s}"] = ("Body Hackers Lab スマイルアカデミー様の依頼（11/5〜11/30）", "808f5d6・a3aa19e・8917b2f・93ed463・d25fc32", "name address access openingHours pricePlans trialPlanSupplement features lead catchcopy")
ITEM = {"店舗名": "name", "住所": "address", "アクセス": "access", "営業時間": "openingHours", "定休日": "openingHours", "営業時間・定休日": "openingHours",
        "料金プラン": "pricePlans", "料金表（載せ直し案）": "pricePlans", "入会金": "pricePlans", "体験": "trialPlan1Price trialPlanSupplement trialDiscountInfo",
        "特徴タグ": "features tags", "支払い方法": "paymentMethods", "レンタル": "rentalItems"}
rows = []
def scan(f, src):
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        p = r["店舗URL"]
        if p not in OWNER or r.get("判定") != "不一致": continue
        req, cm, keys = OWNER[p]; k = ITEM.get(r["項目"].split("（")[0], ITEM.get(r["項目"], ""))
        hit = any(x in keys.split() for x in k.split())
        rows.append([p, r.get("店舗名", ""), r["項目"], r.get("当サイトの値", "")[:200], r.get("公式の値", "")[:200], r.get("修正案", "")[:200],
                     "ぶつかる（直さない）" if hit else "ぶつからない", req, cm, src])
for f in sorted(glob.glob(os.path.join(V, "redo/g3/*.csv"))):
    if "batch" in f or "addr" in f: continue
    scan(f, "③照合し直し " + os.path.basename(f))
for f in sorted(glob.glob(os.path.join(V, "results/*.csv"))): scan(f, "一巡目 " + os.path.basename(f))
scan(os.path.join(V, "redo/rule45-g12.csv"), "①②追加判定 rule45-g12.csv")
with open(os.path.join(V, "redo/owner-conflicts.csv"), "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.writer(fo, lineterminator="\n")
    w.writerow(["店舗URL", "店舗名", "項目", "当サイトの値", "公式の値", "修正案", "依頼との関係", "依頼", "依頼で直したcommit", "照合結果"]); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r[6] for r in rows))
for r in rows:
    if r[6].startswith("ぶつかる"): print(r[0], r[2], "|", r[3][:40], "|", r[4][:50], "|", r[9])
