#!/usr/bin/env python3
"""Phase 2 — audit each business's web presence and score how badly they need help.

Produces a tier (A-E) and a need score per business, plus the concrete signals
behind it. Those signals are what the outreach email is allowed to cite: if it
isn't in here, don't claim it.
"""
import argparse
import re
import sys
from datetime import datetime

from _common import (domain_of, fetch_page, load_pipeline, now, save_pipeline)

SOCIAL_HOSTS = ("facebook.com", "fb.me", "instagram.com", "linktr.ee",
                "linktree.com", "yelp.com", "tripadvisor.com", "square.site",
                "business.site", "wixsite.com", "weebly.com", "godaddysites.com")

# Hard defects: visible to every visitor, every time. A credit for doing something
# else right does not cancel one — the browser still says "Not secure", the page
# still doesn't fit a phone. Any of these floors the score into Tier C.
HARD_SIGNALS = [
    (r"<(applet|embed[^>]+flash|object[^>]+shockwave)", 25,
     "still loads Flash content, which no browser has supported since 2020"),
    (r"frontpage|dreamweaver|iweb|_vti_|GENERATOR\" content=\"Microsoft", 20,
     "was built in a discontinued page editor that no longer exists"),
]
HARD_FLOOR = 70   # keeps a forced defect in Tier C and ranks it sensibly

# Soft defects: real, but cumulative and offsettable by the credits below.
SOFT_SIGNALS = [
    (r"jquery[.-]?1\.\d+", 18,
     "runs jQuery 1.x, abandoned in 2016 and a known security risk"),
    (r"<table[^>]*>[\s\S]{0,400}<table", 18,
     "uses nested-table layout, a pre-2010 technique"),
    (r"<(font|center|marquee|blink)\b", 15,
     "uses HTML tags removed from the web standard"),
]

# Evidence the site is actively maintained. These only offset soft defects, never
# hard ones — which is what keeps a competent site out of the outreach list.
CREDITS = [
    (r"<meta[^>]+property=[\"']og:", 8),
    (r"googletagmanager|google-analytics|gtag\(|plausible|fathom", 5),
]


def check_copyright(html):
    """A stale footer year is the single most legible 'nobody maintains this' tell."""
    years = [int(y) for y in re.findall(
        r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?(\d{4})", html, re.I)]
    if not years:
        return None, None
    newest = max(years)
    age = datetime.now().year - newest
    return newest, age


def audit_one(biz):
    """Return the audit dict for one business."""
    site = biz.get("website")
    signals, need = [], 0

    if not site:
        return {"tier": "A", "need_score": 100, "checked_at": now(),
                "url": None,
                "signals": ["has no website at all — only a Google Maps listing"],
                "headline": "no website"}

    host = domain_of(site)
    if any(h in host for h in SOCIAL_HOSTS):
        kind = "a Facebook page" if "facebook" in host or "fb.me" in host else \
               "an Instagram page" if "instagram" in host else \
               "a link-in-bio page" if "linktr" in host else \
               "a third-party listing page"
        return {"tier": "B", "need_score": 92, "checked_at": now(), "url": site,
                "signals": [f"uses {kind} instead of a website they own",
                            "cannot rank in Google search results for their own name",
                            "cannot take bookings or sell directly"],
                "headline": f"{kind} as their website"}

    page = fetch_page(site)

    if page["error"] or page["status"] >= 400:
        reason = page["error"] or f"returns an HTTP {page['status']} error"
        return {"tier": "C", "need_score": 88, "checked_at": now(), "url": site,
                "signals": [f"their website does not load — {reason}"],
                "headline": "site is down or broken"}

    html = page["html"]
    low = html.lower()
    hard = soft = credit = 0

    # --- hard defects -----------------------------------------------------
    if not page["tls_ok"]:
        hard += 25
        signals.append("has no HTTPS, so browsers label it “Not secure”")

    mobile_ok = re.search(r"<meta[^>]+name=[\"']viewport[\"']", low) is not None
    if not mobile_ok:
        hard += 30
        signals.append("has no mobile layout — it renders desktop-width on phones, "
                       "where most Door County visitors search")

    stub = len(html) < 1200
    if stub:
        hard += 20
        signals.append("page is nearly empty — likely a placeholder or parked domain")

    for pattern, points, finding in HARD_SIGNALS:
        if re.search(pattern, low):
            hard += points
            signals.append(finding)

    # --- soft defects -----------------------------------------------------
    slow = bool(page["elapsed"] and page["elapsed"] > 3.0)
    if slow:
        soft += 15
        signals.append(f"takes {page['elapsed']}s to load "
                       f"(over 3s and most mobile visitors leave)")

    for pattern, points, finding in SOFT_SIGNALS:
        if re.search(pattern, low):
            soft += points
            signals.append(finding)

    year, age = check_copyright(html)
    stale = age is not None and age >= 3
    if stale:
        soft += 15
        signals.append(f"footer still reads © {year}, {age} years out of date")

    # --- credits ----------------------------------------------------------
    if age is not None and age <= 1:
        credit += 10
    for pattern, points in CREDITS:
        if re.search(pattern, low):
            credit += points

    need = hard + max(0, soft - credit)
    if hard:
        need = max(need, HARD_FLOOR)
    need = max(0, min(100, need))

    tier = "C" if need >= 70 else "D" if need >= 40 else "E"

    # Headline is what the outreach email leads with, so order it by what a
    # prospect can verify fastest and argue with least.
    if stub:
        headline = "site is a placeholder"
    elif not mobile_ok:
        headline = "not usable on mobile"
    elif not page["tls_ok"]:
        headline = "insecure (no HTTPS)"
    elif stale:
        headline = f"last updated around {year}"
    elif slow:
        headline = "slow to load"
    elif tier == "E":
        headline = "site is current — skip"
        signals = signals or ["site is modern and well maintained"]
    else:
        headline = "dated design"

    return {"tier": tier, "need_score": need, "checked_at": now(), "url": site,
            "load_seconds": page["elapsed"], "signals": signals,
            "headline": headline}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--refresh", action="store_true",
                   help="re-audit businesses already audited")
    p.add_argument("--only", help="audit one business by name substring")
    args = p.parse_args()

    data = load_pipeline()
    if not data["businesses"]:
        sys.exit("Pipeline is empty. Run find_businesses.py first.")

    todo = [b for b in data["businesses"]
            if (args.refresh or not b.get("audit"))
            and (not args.only or args.only.lower() in b["name"].lower())]

    if not todo:
        print("Nothing to audit. Use --refresh to re-check.")
        return

    print(f"Auditing {len(todo)} businesses\n")
    for biz in todo:
        biz["audit"] = audit_one(biz)
        a = biz["audit"]
        biz["priority"] = round(a["need_score"] * (biz.get("fit_score", 50) / 100))
        print(f"  {a['tier']}  need {a['need_score']:>3}  "
              f"fit {biz.get('fit_score', 0):>3}  "
              f"pri {biz['priority']:>3}  "
              f"{biz['name'][:36]:<36} {a['headline']}")

    save_pipeline(data)

    tiers = {}
    for b in data["businesses"]:
        if b.get("audit"):
            tiers[b["audit"]["tier"]] = tiers.get(b["audit"]["tier"], 0) + 1
    print("\nTiers: " + "  ".join(f"{k}={tiers.get(k, 0)}" for k in "ABCDE"))
    worth = sum(v for k, v in tiers.items() if k != "E")
    print(f"{worth} worth contacting, {tiers.get('E', 0)} already have a good site.")
    print("Next: find_emails.py")


if __name__ == "__main__":
    main()
