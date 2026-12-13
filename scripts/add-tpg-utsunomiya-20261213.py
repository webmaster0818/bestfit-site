"""THE PERSONAL GYM 宇都宮店を掲載（2026-12-13・店舗回答 1581530171562000494・公式 /studio/utsunomiya/ と /price/ で 12/13 照合）。
豊洲店（/gyms/tpg/toyosu）を雛形に stores.json・search-index.json・concierge-stores.json に追加する。"""
import json, copy, secrets, string
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
NOW = "2026-12-13T00:00:00.000Z"
def rid(): return "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(16))
P = "/gyms/tpg/utsunomiya"
st = json.loads((D / "stores.json").read_text(encoding="utf-8"))
assert P not in st
t = st["/gyms/tpg/toyosu"]; geo = st["/gyms/outline/utsunomiya"]
cat = {x["name"]: x for x in json.loads((D / "features-catalog.json").read_text(encoding="utf-8"))}
FEATS = ["ダイエット", "食事指導", "手ぶらOK", "月額制", "マシン", "カロリー計算", "ボディシェイプ", "姿勢改善", "健康・体型維持", "運動不足解消"]
e = copy.deepcopy(t)
e.update({
  "id": rid(), "updatedAt": NOW, "createdAt": NOW, "publishedAt": NOW, "slug": "utsunomiya", "name": "宇都宮店",
  "trialDiscountInfo": "公式サイトでは、体験トレーニング・カウンセリング・入会金はすべて無料と案内されています（2026年12月13日確認）。店舗回答（2026年12月13日）では入会金は22,000円（税込）とされているため、入会金の扱いは体験時に店舗でご確認ください。",
  "trialTrainingRequiredItems": "ウェア・タオルのレンタルがあります（公式の店舗ページ）。そのほかの持ち物は、予約時に店舗でご確認ください。",
  "address": "栃木県宇都宮市馬場通り3-1-17 STM2ビル2階",
  "prefectureId": geo["prefectureId"], "cityId": geo["cityId"], "wardId": geo["wardId"],
  "access": "東武宇都宮駅（東武宇都宮線）東口から徒歩9分\nJR宇都宮駅 西口から徒歩15分",
  "openingHours": "09:00~22:00\n最終受付21:00\n年末年始は休業（店舗回答）",
  "url": "https://the-personal-gym.com/studio/utsunomiya/",
  "catchcopy": "東武宇都宮駅から徒歩9分、朝9時から夜22時まで営業のパーソナルジム",
  "lead": "THE PERSONAL GYM 宇都宮店は、東武宇都宮駅の東口から徒歩9分、JR宇都宮駅の西口から徒歩15分の場所にあるパーソナルジムです。営業時間は9:00〜22:00（最終受付21:00）です。ウェア・タオルのレンタルとロッカーがあり、手ぶらで通えます。コースは、毎日の食事指導が付くボディメイクコンサルコース、回数券、月額コースの3種類で、1回約60分のマンツーマン指導です。無料体験は、カウンセリング・体験トレーニング・フィードバックの約90分です。",
  "features": [{"id": cat[n]["id"], "name": n} for n in FEATS],
  "tags": [{"key": cat[n]["key"], "name": n} for n in FEATS if cat[n].get("key")],
  "reviews": [], "nearbyStores": [],
  "city": geo["city"], "prefecture": geo["prefecture"], "ward": geo.get("ward"),
  "_prefCode": geo["_prefCode"], "_prefName": geo["_prefName"], "_cityCode": geo["_cityCode"], "_cityName": geo["_cityName"],
  "_wardCode": geo["_wardCode"], "_wardName": geo["_wardName"], "showOfficialUrl": True,
})
e["_tagKeys"] = [x["key"] for x in e["tags"]]
e["rentalItems"] = [dict(r, id=rid()) for r in t["rentalItems"]]
plans = []
for pl in t["pricePlans"]:
    q = dict(pl, id=rid())
    if q.get("note"): q["note"] = q["note"].replace("2026年11月27日時点", "2026年12月13日時点")
    plans.append(q)
e["pricePlans"] = plans
st[P] = e
(D / "stores.json").write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
si = json.loads((D / "search-index.json").read_text(encoding="utf-8"))
si.append({"p": P, "n": "宇都宮店", "b": "THE PERSONAL GYM", "pr": e["_prefCode"], "ct": e["_cityCode"], "wd": e["_wardCode"],
           "f": [f["id"] for f in e["features"]], "mp": min(p["price"] for p in plans)})
(D / "search-index.json").write_text(json.dumps(si, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
cs = json.loads((D / "concierge-stores.json").read_text(encoding="utf-8"))
tc = [x for x in cs if x["path"] == "/gyms/tpg/toyosu"][0]
c = dict(tc, path=P, name="宇都宮店", pref="栃木県", city="栃木県宇都宮市", access=e["access"], feat=FEATS, join0=False)
cs.append(c)
(D / "concierge-stores.json").write_text(json.dumps(cs, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok")
