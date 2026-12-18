#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12/18 12:00：札幌の記事（/articles/city/sapporo）の掲載欄のうち、12/17 に公式を読めなかったフィットメソッドと NANA を公式（12/18 取得）に合わせる。
- フィットメソッド：料金ページ（体験3,300円・入会金5,500円・月4会員7,700円〜・パーソナル 入会3か月は1回3,300円／以降4回券23,100円）、店舗情報（月〜金9-21時・土日祝9-19時・定休日 毎月1/11/21/31日）。
- NANA 札幌店：トップの営業時間（平日11-21時・土日祝11-20時）。入会金の記載は公式に無い。体験予約フォームは火曜日を選べない。"""
import json, re

D = "2026年12月18日 公式サイトで確認"
FM = {"入会金": "5,500円 ※" + D,
      "コース料金": "パーソナルトレーニング4回券：23,100円（入会から3か月は1回3,300円） ※別途月会費（月4会員7,700円〜）",
      "体験料金": "3,300円",
      "営業時間": "月〜金 9:00〜21:00／土日祝 9:00〜19:00（定休日 毎月1日・11日・21日・31日）"}
NA = {"入会金": "公式サイトに記載なし（" + D + "）",
      "営業時間": "平日 11:00〜21:00／土日祝 11:00〜20:00（火曜日は体験予約フォームで選べません）"}
ROW = re.compile(r'(<th[^>]*>(?:<[^>]+>)*)([^<]*)((?:</[^>]+>)*</th>\s*<td[^>]*>(?:<[^>/][^>]*>)*)([^<]*)(?=<)', re.S)
log = []
def fix_block(b):
    head = re.sub(r"<[^>]+>", "", b)[:90]
    m = FM if "フィットメソッド" in head else NA if "NANA 札幌" in head else None
    if not m: return b
    def f(r):
        th = r[2].strip()
        if th in m and r[4] != m[th]:
            log.append((head[:25], th, r[4], m[th])); return r[1] + r[2] + r[3] + m[th]
        return r[0]
    return ROW.sub(f, b)
def fix(h): return "".join(fix_block(b) for b in re.split(r"(?=<h3[ >])", h))

p = "data/article-html/articles__city__sapporo.html"; s = open(p, encoding="utf-8").read()
OLD = "※フィットメソッド、NANA、MORE、Chicken Gym、Legameの5店は、確認日に公式サイトで料金を確認できなかったため、表に含めていません。各店の紹介欄の料金は以前に確認した内容です。申し込みの前に各ジムへご確認ください。"
NEW = ("※NANA、MORE、Chicken Gym、Legameの4店は、確認日に公式サイトで料金を確認できなかったため、表に含めていません。各店の紹介欄の料金は以前に確認した内容です。申し込みの前に各ジムへご確認ください。"
       "フィットメソッドは月会費制のスポーツジムで、パーソナルトレーニングは会員向けの別料金（入会から3か月は1回3,300円、その後は4回券23,100円）のため、表に含めていません（2026年12月18日に公式サイトで確認）。")
assert s.count(OLD) == 1, s.count(OLD)
s = fix(s.replace(OLD, NEW)); open(p, "w", encoding="utf-8").write(s)

p = "data/article-gyms.json"; raw = open(p, encoding="utf-8").read(); d = json.loads(raw)
for k in ("gym-04de9f56", "nana"):
    d["listed"][k]["block"] = fix(d["listed"][k]["block"])
for kw in ({"separators": (",", ":")}, {}, {"indent": 1}, {"indent": 2}):
    if json.dumps(json.loads(raw), ensure_ascii=False, **kw) == raw.rstrip("\n"):
        open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, **kw) + ("\n" if raw.endswith("\n") else "")); break
else: raise SystemExit("format?")
p = "data/article-lastmod.json"; raw = open(p, encoding="utf-8").read(); d = json.loads(raw)
d["/articles/city/sapporo"] = max(d["/articles/city/sapporo"], "2026-12-18")
open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + ("\n" if raw.endswith("\n") else ""))
for r in log: print(" | ".join(r))
