#!/usr/bin/env python3
"""住所の扱いの決定（2026-12-25 tomomi-2 指示）を①の結果CSVに反映し、一覧 docs/verify-2026/redo/addr-decisions.csv を作る。
・表記の違いだった店：判定を「一致」にし、メモに表記の直し方を書く
・同じ番地が公式に無く、公式の店舗ページの住所が1つの店：「公式の住所に更新」＋公開前確認（アクセス・Googleマップの口コミ・評点）
・公式の中で住所が食い違う店：要確認（公開しない）。根拠調査の結果をメモに書く
③（redo3）の店は redo3.py が同じ扱いで出力するので、ここでは一覧に載せるだけ
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT
R = os.path.join(ROOT, "docs/verify-2026/results"); G3 = os.path.join(ROOT, "docs/verify-2026/redo/g3")
CHK = "⚠公開前確認：アクセスと Google マップの口コミ・評点が旧住所の店のものでないか"
NOTATION = {  # 店舗URL: 表記の直し方（空なら直し不要）
 "/gyms/beyond/itabashi": "町名「板橋」が抜けている（板橋区板橋1-13-8）", "/gyms/beyond/iwaki": "", "/gyms/beyond/kariya": "", "/gyms/beyond/nakano": "枝番「-3」が抜けている（中野5-65-3）",
 "/gyms/beyond/nishifunabashi": "", "/gyms/beyond/okazaki": "", "/gyms/beyond/oodouri": "都道府県「北海道」が抜けている", "/gyms/beyond/tamapura": "文字化け（?葉区→青葉区）",
 "/gyms/beyond/yamato": "", "/gyms/element/kashiwa": "枝番「-4」が抜けている（明原1-2-4）", "/gyms/tpg/azabujuban": "", "/gyms/247workout/tennouji": "",
 "/gyms/katagiri/kayabacho": "町名は「日本橋茅場町」", "/gyms/katagiri/sumiyoshi": "枝番「-7」が抜けている（住吉2-6-7）", "/gyms/undeux/machida": "「東京都」が重複",
 "/gyms/undeux/tennoji": "「大阪市」が抜けている", "/gyms/undeux/umeda": "", "/gyms/bconcept/hakata": "文字化け（?ウーブル→ウーブル）。公式の値は店舗ページから書き写し「福岡市博多区博多駅前3-10-2 ウーブル博多701」",
 "/gyms/element/nakano": "建物名「ラフィーヌ中野」が抜けている（公式の東京店舗一覧と店舗ページの住所は同じで、食い違いではなかった）", "/gyms/habit/ebisu": "",
 "/gyms/247workout/higashikawaguchi": "文字化け（?塚→戸塚）", "/gyms/beyond/kamisu": "", "/gyms/beyond/kashii": "「福岡市」が抜けている", "/gyms/beyond/numadu": "",
 "/gyms/beyond/omotesando": "", "/gyms/beyond/urayasu": "", "/gyms/element/urawa": "", "/gyms/element/yoyogi": "", "/gyms/katagiri/awaji": "「大阪市」が抜けている",
 "/gyms/katagiri/higashimikuni": "", "/gyms/ritastyle/hakata": "町名は「博多駅前」", "/gyms/undeux/shinjuku": "", "/gyms/undeux/shinsaibashi": "",
 "/gyms/beyond/kisarazu": "文字化け（?更津市?和2丁?→木更津市大和2丁目）", "/gyms/beyond/minaminagareyama": "「丁目丁目」が重複", "/gyms/beyond/shonandai": "",
 "/gyms/beyond/sakaihigashi": "", "/gyms/katagiri/fujigaoka": "", "/gyms/247workout/kyoto": "公式は「塩屋町327」（枝番なし）"}
UPDATE = ["/gyms/1to1/ebisu", "/gyms/247workout/akabane", "/gyms/247workout/kagoshima", "/gyms/247workout/kannai", "/gyms/247workout/kinshicho", "/gyms/247workout/kitasenjyu",
 "/gyms/247workout/mito", "/gyms/247workout/niigata", "/gyms/aspi/jiyugaoka", "/gyms/aspi/tachikawa", "/gyms/beyond/ginza", "/gyms/beyond/kawasaki", "/gyms/beyond/noborito",
 "/gyms/beyond/omiya", "/gyms/goodlife/nogata", "/gyms/goodlifegym/narimasu", "/gyms/habit/shirokane", "/gyms/outline/funabashi", "/gyms/outline/ikebukuro", "/gyms/outline/kamata",
 "/gyms/outline/shinjuku", "/gyms/rexer/umeda", "/gyms/tpg/shinjuku"]
HOLD = {
 "/gyms/element/otsuka": "要確認（公開しない）：公式の東京店舗一覧は当サイトと同じ「南大塚3-45-7」、店舗ページは「南大塚2-41-10 河野ビルA棟3階」。店舗ページの地図リンク（検索・経路）は2-41-10を指す。道順・予約ページ・お知らせに住所の記載なし → 根拠は地図リンクの1つで、そろわない",
 "/gyms/element/toyosu": "要確認（公開しない）：公式の東京店舗一覧は当サイトと同じ「豊洲2-1-14 ららぽーと豊洲2 2F ドゥ・スポーツプラザ豊洲内（パーソナルジム）」、店舗ページは「豊洲4-1-2 豊洲TOSKビル304号室」。店舗ページの地図リンクと道順（4番出口→TOSKビル3階304号室）はTOSKビルを指し根拠は2つそろうが、店舗ページは「マシンピラティススタジオ」と書かれており、一覧のパーソナルジム（ららぽーと内）と別の店の可能性がある → 店の特定が要る",
 "/gyms/revina/nagatsuta": "要確認（公開しない）：公式トップの店舗一覧（モーダル）は当サイトと同じ「長津田5-4-32 スズキコーポラス201」、店舗ページは「長津田5丁目2-2 井上第3ビル1階」。埋め込み地図の中心は 5-2-2 から約160m・5-4-32 から約230m（国土地理院の住所検索で測定）で決め手にならない。道順は「1階美容院横の階段を上り3階へ」で1階表記と合わず、おゆみ野店と同じ文面の流用 → 根拠がそろわない",
 "/gyms/revina/oyumino": "要確認（公開しない）：公式トップの店舗一覧（モーダル）は当サイトと同じ「おゆみ野3-13-9 アプロード301」、店舗ページは「おゆみ野3丁目-40-8-1F」。埋め込み地図の中心は 3-13 から約50m・3-40 から約160m（国土地理院の住所検索で測定）で当サイトの住所寄りだが、地図の中心はピンではない。道順は存在しない「おゆみ野駅」等の長津田店と同じ文面の流用 → 根拠がそろわない"}
MIX = {"/gyms/element/jiyugaoka": "店舗の取り違え：当サイトの住所は公式の経堂店（経堂1-21-22 ショップ経堂301）のもの。公式の自由が丘店は「奥沢6-19-19 キャッスル自由が丘303」。当サイトには経堂店（/gyms/element/kyodo）が別にあり、自由が丘店のデータは住所以外も経堂店と同じ値（料金・体験・支払い・レンタル・紹介文・キャッチコピー・営業時間）。ただし紹介文・キャッチコピー・営業時間・料金はELEMENT全47店で同じ値で、経堂店からの混入とは言えない。アクセスだけは自由が丘の駅（公式は「自由が丘から徒歩8分」のみ、当サイトの九品仏・奥沢・田園調布は公式に記載なし）。営業時間は公式の自由が丘店が曜日別（月金土日10-20／火木10-22／水14-22）で、当サイトの「年中無休10-22」と違う"}
out = []
BF = {"goodlifegym": "goodlife", "ritastyle": "ritastyle"}
for b in sorted({BF.get(p.split("/")[2], p.split("/")[2]) for p in list(NOTATION) + UPDATE + list(HOLD) + list(MIX) if not p.startswith("/gyms/revina")}):
    f = os.path.join(R, f"{b}.csv"); rows = list(csv.reader(open(f, encoding="utf-8-sig"))); H = rows[0]; ix = {h: i for i, h in enumerate(H)}
    for r in rows[1:]:
        p = r[ix["店舗URL"]]
        if r[ix["項目"]] != "住所": continue
        if p in NOTATION:
            if p == "/gyms/bconcept/hakata": r[ix["公式の値"]] = "福岡市博多区博多駅前3-10-2 ウーブル博多701"
            r[ix["判定"]] = "一致"; r[ix["メモ"]] = "番地まで一致（表記の違い）" + ("。表記の直し：" + NOTATION[p] if NOTATION[p] else "")
            out.append([p, r[ix["店舗名"]], "①", "一致（表記の違い）", r[ix["当サイトの値"]], r[ix["公式の値"]], NOTATION[p], ""])
        elif p in UPDATE:
            r[ix["メモ"]] = f"公式の住所に更新：{r[ix['公式の値']]}（公式の保存ページに当サイトと同じ番地の店は無い）　{CHK}"
            out.append([p, r[ix["店舗名"]], "①", "公式の住所に更新", r[ix["当サイトの値"]], r[ix["公式の値"]], "公式の保存ページに当サイトと同じ番地の店は無く、店舗ページの住所は1つ", CHK])
        elif p in HOLD:
            r[ix["メモ"]] = HOLD[p]
            out.append([p, r[ix["店舗名"]], "①", "要確認（公開しない）", r[ix["当サイトの値"]], r[ix["公式の値"]], HOLD[p], "根拠がそろわないため MediaXAI に相談"])
        elif p in MIX:
            r[ix["メモ"]] = MIX[p] + "　" + CHK
            out.append([p, r[ix["店舗名"]], "①", "要確認（公開しない）・店舗の取り違え", r[ix["当サイトの値"]], r[ix["公式の値"]], MIX[p], "自由が丘店のページと全項目を比べ直し済み。" + CHK])
    with open(f, "w", newline="", encoding="utf-8-sig") as fo: csv.writer(fo, lineterminator="\n").writerows(rows)
# ③
for b in sorted(x[:-12] for x in os.listdir(G3) if x.endswith(".status.json")):
    for r in csv.DictReader(open(os.path.join(G3, f"{b}.csv"), encoding="utf-8-sig")):
        if r["項目"] != "住所" or r["判定"] != "不一致": continue
        p = r["店舗URL"]; memo = r["メモ"].split("　⚠")[0]
        if p in HOLD: out.append([p, r["店舗名"], "③", "要確認（公開しない）", r["当サイトの値"], r["公式の値"], HOLD[p], "根拠がそろわないため MediaXAI に相談"])
        elif r["修正案"].startswith("要確認"): out.append([p, r["店舗名"], "③", "要確認（公開しない）", r["当サイトの値"], r["公式の値"], memo, "根拠がそろわないため MediaXAI に相談"])
        else: out.append([p, r["店舗名"], "③", "公式の住所に更新", r["当サイトの値"], r["公式の値"], memo if not memo.startswith("番地が違う（公式の他店舗との照合は未実施）") else "公式の保存ページに当サイトと同じ番地の店は無く、店舗ページの住所は1つ", CHK])
with open(os.path.join(ROOT, "docs/verify-2026/redo/addr-decisions.csv"), "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.writer(fo, lineterminator="\n"); w.writerow(["店舗URL", "店舗名", "区分", "扱い", "当サイトの住所", "公式の住所", "根拠・表記の直し", "公開前確認"]); w.writerows(out)
from collections import Counter
print(len(out), Counter((x[2], x[3]) for x in out))
