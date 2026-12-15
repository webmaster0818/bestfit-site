#!/usr/bin/env python3
"""fit-best：店舗の Google 評点・件数を Places API (New) で取り直す（月1回・2026-12-15 MediaXAI 承認）。

使い方：
  python3 scripts/places-refresh.py --limit 50            # 試験導入の20店を先に、残りは古い順に最大50件
  python3 scripts/places-refresh.py --limit 50 --dry      # 呼ばずに対象だけ表示

- キー：~/.config/mediax-secrets/places-api-key-mi26rock.txt（12/15 MediaXAI「mi26rockも同じキー・それで進めてok」。pet 等と共用・SearchText 1日30件上限）
- 結果：data/place-ratings-fresh.json の stores[path] = {rating, count, mapsUri, fetchedAt}
- place ID は data/place-ids.json に保存（規約上 place ID は保存してよい）。2回目以降は ID で詳細を取る
- 呼んだ回数は共用の ~/.config/mediax-secrets/places-usage-YYYY-MM-DD.txt に1回1行で足す（他の用途と合わせて30件/日を超えない）
- 住所の市区町村が一致しない候補は採用しない（別店舗の★を載せない）
- 口コミ本文は取らない・載せない
"""
import argparse, datetime, json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SECRETS = os.path.expanduser("~/.config/mediax-secrets")
KEY_FILE = os.path.join(SECRETS, "places-api-key-mi26rock.txt")
FRESH = os.path.join(DATA, "place-ratings-fresh.json")
IDS = os.path.join(DATA, "place-ids.json")
FIELDS = "id,displayName,rating,userRatingCount,googleMapsUri,formattedAddress"


def load(p, default):
    try:
        return json.load(open(p, encoding="utf-8"))
    except FileNotFoundError:
        return default


def call(url, key, fields, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, method="POST" if body else "GET")
    req.add_header("X-Goog-Api-Key", key)
    req.add_header("X-Goog-FieldMask", fields)
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    stores = load(os.path.join(DATA, "stores.json"), {})
    brands = load(os.path.join(DATA, "brands.json"), {})
    blist = list(brands.values()) if isinstance(brands, dict) else brands
    bname = {b["brandId"]: b["name"] for b in blist}
    pilot = load(os.path.join(DATA, "store-seo-pilot.json"), {}).get("paths", [])
    fresh = load(FRESH, {"_note": "", "stores": {}})
    ids = load(IDS, {})

    # 試験導入店 → 未取得 → 取得日の古い順
    def order(p):
        f = fresh["stores"].get(p)
        return (0 if p in pilot else 1, f["fetchedAt"] if f else "")
    # 共用キーの1日30件上限：今日すでに使った分（他の用途を含む）を差し引く
    uf = os.path.join(SECRETS, f"places-usage-{datetime.date.today().isoformat()}.txt")
    used_today = sum(1 for _ in open(uf)) if os.path.exists(uf) else 0
    room = max(0, 30 - used_today)
    if a.limit > room:
        print(f"今日の使用 {used_today} 件のため上限を {room} 件に下げます")
    targets = sorted(stores, key=order)[: min(a.limit, room)]
    if a.dry:
        for p in targets:
            print(p, ids.get(p, "-"))
        return
    key = open(KEY_FILE).read().strip()
    today = datetime.date.today().isoformat()
    used = 0
    ok = skip = 0
    for p in targets:
        s = stores[p]
        city = s.get("_wardName") or s.get("_cityName") or ""
        try:
            if p in ids:
                r = call(f"https://places.googleapis.com/v1/places/{ids[p]}?languageCode=ja", key, FIELDS.replace("places.", ""))
                place = r
            else:
                q = f"{bname.get(s.get('brandId'), '')} {s.get('name', '')} {s.get('address', '')}".strip()
                r = call("https://places.googleapis.com/v1/places:searchText", key, ",".join("places." + f for f in FIELDS.split(",")), {"textQuery": q, "languageCode": "ja", "pageSize": 1})
                place = (r.get("places") or [None])[0]
            used += 1
        except Exception as e:
            print("ERR", p, e, file=sys.stderr)
            if "429" in str(e) or "403" in str(e):
                break
            continue
        if not place or "rating" not in place or (city and city not in place.get("formattedAddress", "")):
            skip += 1
            print("skip", p, (place or {}).get("formattedAddress"))
            continue
        ids[p] = place["id"]
        fresh["stores"][p] = {"rating": place["rating"], "count": place.get("userRatingCount", 0), "mapsUri": place.get("googleMapsUri", ""), "fetchedAt": today}
        ok += 1
    json.dump(fresh, open(FRESH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(ids, open(IDS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(SECRETS, f"places-usage-{today}.txt"), "a") as f:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write("".join(f"{ts} 1\n" for _ in range(used)))
    print(f"calls={used} ok={ok} skip={skip}")


if __name__ == "__main__":
    main()
