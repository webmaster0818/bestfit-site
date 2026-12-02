#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASP② 新規掲載の店舗ページ（/gyms/<brand>/<store>）を stores.json・brands.json・search-index.json に追加する（2026-12-02）。
   データは asp2_stores_20261202.py（各公式サイトで 2026-12-02 確認）。地域情報は同じ市区の既存店舗から複製。
   catchcopy・lead は施主の記入欄のため空。affiliateLink は空（ASP 承認後に設置・_aspPending に記録）。再実行すると同じ内容で上書き。"""
import json, random, string, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asp2_stores_20261202 import BRANDS, STORES  # noqa: E402

D = Path(__file__).resolve().parent.parent / "data"
NOW = "2026-12-02T00:00:00.000Z"
RENTAL_ID = {"ウェア": "8CMxu7D9N8vxonZd", "シューズ": "6yWXeMc7LMI1deai", "タオル": "rmNeHCFxvd5Sf6Jt"}
rnd = random.Random(20261202)


def rid():
    return "".join(rnd.choice(string.ascii_letters + string.digits) for _ in range(16))


def main():
    st = json.loads((D / "stores.json").read_text(encoding="utf-8"))
    br = json.loads((D / "brands.json").read_text(encoding="utf-8"))
    si = json.loads((D / "search-index.json").read_text(encoding="utf-8"))
    cat = {x["name"]: x for x in json.loads((D / "features-catalog.json").read_text(encoding="utf-8"))}
    asp = {}
    for slug, name, memo, _off in BRANDS:
        if slug not in br:
            br[slug] = {"brandId": rid(), "slug": slug, "name": name}
        asp[slug] = memo
    si = [x for x in si if not any(x["p"] == f"/gyms/{s['brand']}/{s['slug']}" for s in STORES)]
    for s in STORES:
        p = f"/gyms/{s['brand']}/{s['slug']}"
        t = st[s["tpl"]]
        feats = [{"id": cat[n]["id"], "name": n} for n in s["feats"]]
        tags = [{"key": cat[n]["key"], "name": n} for n in s["feats"] if cat[n].get("key")]
        plans = []
        for pl in s["plans"]:
            plans.append({"id": rid(), "name": pl["name"], "membershipFee": pl["membershipFee"], "price": pl["price"],
                          "sessionCount": pl["sessionCount"], "numberOfTimes": None, "minutes": pl["minutes"], "days": pl["days"],
                          "note": pl["note"], "isRecommended": False})
        e = {
            "id": (st.get(p) or {}).get("id") or rid(), "updatedAt": NOW, "createdAt": NOW, "group": None, "_draft": None, "_published": True,
            "publishedAt": NOW, "scheduledPublishAt": None, "scheduledUnpublishAt": None,
            "brandId": br[s["brand"]]["brandId"], "slug": s["slug"], "name": s["name"], "basicInformation": None,
            "trialPlan1TrainingTime": None, "trialPlan1CounselingTime": None, "trialPlan1Price": s["trial"], "trialPlan2CounselingTime": None,
            "trialPlan2Price": None, "trialDiscountInfo": "", "trialPlanSupplement": s["trial_note"], "trialTrainingRequiredItems": "",
            "addressPrefecture": None, "addressMunicipalities": None, "addressStreet": None, "address": s["address"],
            "prefectureId": t["prefectureId"], "cityId": t["cityId"], "wardId": t["wardId"],
            "telephoneNumber": s["tel"], "access": s["access"], "openingHours": s["hours"], "url": s["url"],
            "affiliateLink": "", "affiliateLinkCvTag": "",
            "_aspPending": f"ASP: {asp[s['brand']]} 承認後に affiliateLink を設置",
            "catchcopy": "", "lead": "",
            "featuredImage": {}, "featuredImageAlt": None, "featuredImageCite": None, "recommendedFor": None, "exposeToConsumerFlag": True,
            "score": None, "genderRatio": None, "features": feats, "trainers": [], "ageRatio": None,
            "rentalItems": [{"id": rid(), "itemId": RENTAL_ID[k], "type": v} for k, v in s["rental"].items()],
            "reviews": [], "tags": tags, "nearbyStores": [], "pricePlans": plans, "paymentMethods": [], "metadata": None,
            "city": t["city"], "prefecture": t["prefecture"], "ward": t.get("ward"),
            "_prefCode": t["_prefCode"], "_prefName": t["_prefName"], "_cityCode": t["_cityCode"], "_cityName": t["_cityName"],
            "_wardCode": t["_wardCode"], "_wardName": t["_wardName"], "_tagKeys": [x["key"] for x in tags],
        }
        st[p] = e
        prices = [pl["price"] for pl in plans if isinstance(pl["price"], (int, float)) and pl["price"] > 0]
        si.append({"p": p, "n": s["name"], "b": br[s["brand"]]["name"], "pr": t["_prefCode"], "ct": t["_cityCode"], "wd": t["_wardCode"],
                   "f": [f["id"] for f in feats], "mp": min(prices) if prices else None})
    (D / "stores.json").write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
    (D / "brands.json").write_text(json.dumps(br, ensure_ascii=False, indent=1), encoding="utf-8")
    txt = json.dumps(si, ensure_ascii=False, separators=(",", ":"))
    (D / "search-index.json").write_text(txt, encoding="utf-8")
    (D.parent / "public" / "data" / "search-index.json").write_text(txt, encoding="utf-8")
    print("ok", len(STORES), "stores")


if __name__ == "__main__":
    main()
