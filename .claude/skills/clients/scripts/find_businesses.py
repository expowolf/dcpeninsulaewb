#!/usr/bin/env python3
"""Phase 1 — scan Google Maps for Door County businesses.

Searches Places API (New) across town x category and records each business into
prospects/pipeline.json, including whether it has a website at all.
"""
import argparse
import sys
import time

from _common import (env, find, http_json, load_pipeline, now, save_pipeline,
                     slugify)

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"

FIELDS = ",".join("places." + f for f in [
    "id", "displayName", "formattedAddress", "websiteUri", "nationalPhoneNumber",
    "rating", "userRatingCount", "primaryType", "primaryTypeDisplayName",
    "googleMapsUri", "businessStatus", "location", "regularOpeningHours",
    "editorialSummary", "reviews",
])

TOWNS = [
    "Sturgeon Bay", "Egg Harbor", "Fish Creek", "Ephraim", "Sister Bay",
    "Ellison Bay", "Gills Rock", "Baileys Harbor", "Jacksonport", "Carlsville",
    "Forestville", "Brussels", "Maplewood", "Washington Island",
]

# Categories chosen for ability to pay and genuine need for web presence.
CATEGORIES = {
    "lodging": ["hotel", "motel", "inn", "resort", "bed and breakfast",
                "cottage rental", "vacation rental", "campground"],
    "dining": ["restaurant", "cafe", "bakery", "bar", "supper club",
               "winery", "brewery", "distillery", "ice cream shop"],
    "retail": ["gift shop", "clothing store", "art gallery", "jewelry store",
               "antique store", "bookstore", "furniture store", "pottery studio"],
    "activities": ["boat tour", "charter fishing", "kayak rental", "bike rental",
                   "golf course", "mini golf", "spa", "theater"],
    "services": ["hair salon", "photographer", "wedding venue", "contractor",
                 "landscaper", "marina", "veterinarian", "dentist"],
    "agriculture": ["orchard", "farm market", "cheese shop", "greenhouse",
                    "cherry farm"],
}


def search(query, api_key, page_token=None):
    body = {"textQuery": query, "maxResultCount": 20}
    if page_token:
        body["pageToken"] = page_token
    status, data = http_json(SEARCH_URL, data=body, headers={
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELDS + ",nextPageToken",
    })
    if status != 200:
        msg = data.get("error", {})
        msg = msg.get("message", msg) if isinstance(msg, dict) else msg
        print(f"    ! Places API {status}: {str(msg)[:160]}", file=sys.stderr)
        return [], None
    return data.get("places", []), data.get("nextPageToken")


def fit_score(place):
    """Can they pay, and do they care? Review volume is the best cheap proxy."""
    reviews = place.get("userRatingCount") or 0
    rating = place.get("rating") or 0
    if reviews >= 400:
        score = 95
    elif reviews >= 150:
        score = 85
    elif reviews >= 60:
        score = 72
    elif reviews >= 20:
        score = 55
    elif reviews >= 5:
        score = 35
    else:
        score = 15
    if rating and rating < 3.5:      # struggling businesses rarely buy
        score -= 15
    elif rating >= 4.5:
        score += 5
    return max(0, min(100, score))


def to_record(place, town, category):
    name = (place.get("displayName") or {}).get("text", "Unknown")
    reviews = [
        {"text": (r.get("text") or {}).get("text", "")[:400],
         "author": (r.get("authorAttribution") or {}).get("displayName", ""),
         "rating": r.get("rating")}
        for r in (place.get("reviews") or [])[:3]
    ]
    return {
        "place_id": place.get("id"),
        "name": name,
        "slug": slugify(name),
        "address": place.get("formattedAddress", ""),
        "phone": place.get("nationalPhoneNumber", ""),
        "website": place.get("websiteUri") or None,
        "maps_url": place.get("googleMapsUri", ""),
        "rating": place.get("rating"),
        "review_count": place.get("userRatingCount") or 0,
        "category": category,
        "google_type": place.get("primaryTypeDisplayName", {}).get("text", "")
                       if isinstance(place.get("primaryTypeDisplayName"), dict)
                       else place.get("primaryType", ""),
        "town": town,
        "status": place.get("businessStatus", ""),
        "summary": (place.get("editorialSummary") or {}).get("text", ""),
        "hours": (place.get("regularOpeningHours") or {}).get("weekdayDescriptions", []),
        "top_reviews": reviews,
        "fit_score": fit_score(place),
        "found_at": now(),
        "audit": None,
        "contacts": None,
        "demo": None,
        "outreach": {"status": "new"},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--towns", help="comma-separated; default is all of Door County")
    p.add_argument("--categories", help="comma-separated; default all")
    p.add_argument("--limit", type=int, default=60, help="max new businesses to add")
    p.add_argument("--list-categories", action="store_true")
    p.add_argument("--refresh", action="store_true", help="re-record existing entries")
    args = p.parse_args()

    if args.list_categories:
        for k, v in CATEGORIES.items():
            print(f"{k:<13} {', '.join(v)}")
        return

    towns = [t.strip() for t in args.towns.split(",")] if args.towns else TOWNS
    cats = ([c.strip() for c in args.categories.split(",")]
            if args.categories else list(CATEGORIES))

    # Validate arguments before demanding credentials, so a typo reports itself
    # rather than hiding behind a missing-key error.
    unknown = [c for c in cats if c not in CATEGORIES]
    if unknown:
        sys.exit(f"Unknown categories: {', '.join(unknown)}. "
                 f"Try --list-categories.")

    api_key = env("GOOGLE_MAPS_API_KEY")

    data = load_pipeline()
    seen = {b["place_id"] for b in data["businesses"]}
    added = skipped = 0

    print(f"Scanning {len(towns)} towns x {len(cats)} categories "
          f"(limit {args.limit} new)\n")

    for town in towns:
        for cat in cats:
            if added >= args.limit:
                break
            for term in CATEGORIES[cat]:
                if added >= args.limit:
                    break
                query = f"{term} in {town}, Wisconsin"
                places, _ = search(query, api_key)
                time.sleep(0.25)          # be polite to the API
                for place in places:
                    pid = place.get("id")
                    if not pid:
                        continue
                    if place.get("businessStatus") in (
                            "CLOSED_PERMANENTLY", "CLOSED_TEMPORARILY"):
                        continue
                    if pid in seen:
                        if args.refresh:
                            existing = find(data["businesses"], pid)
                            fresh = to_record(place, town, cat)
                            for k in ("website", "phone", "rating",
                                      "review_count", "top_reviews", "hours"):
                                existing[k] = fresh[k]
                            existing["fit_score"] = fresh["fit_score"]
                        skipped += 1
                        continue
                    if added >= args.limit:
                        break
                    seen.add(pid)
                    data["businesses"].append(to_record(place, town, cat))
                    added += 1
                    rec = data["businesses"][-1]
                    flag = "no site" if not rec["website"] else ""
                    print(f"  + {rec['name'][:38]:<38} {town:<16} "
                          f"{rec['review_count']:>4} rev  {flag}")

    save_pipeline(data)
    no_site = sum(1 for b in data["businesses"] if not b.get("website"))
    print(f"\nAdded {added}, already known {skipped}. "
          f"Pipeline now {len(data['businesses'])} businesses "
          f"({no_site} with no website at all).")
    print("Next: audit_sites.py")


if __name__ == "__main__":
    main()
