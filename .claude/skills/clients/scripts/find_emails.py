#!/usr/bin/env python3
"""Phase 3 — find a human to email. Hunter.io first, Snov.io second.

Businesses with no domain (Tier A) and lookups that come back empty route to the
phone call list instead, which report.py --calls renders. That fallback is the
point, not a failure mode: a business with no website usually has nobody reading
a generic inbox either.
"""
import argparse
import os
import sys
import time

from _common import (domain_of, env, http_json, load_pipeline, load_suppression,
                     is_suppressed, now, save_pipeline)

HUNTER_URL = "https://api.hunter.io/v2/domain-search"
SNOV_TOKEN_URL = "https://api.snov.io/v1/oauth/access_token"
SNOV_DOMAIN_URL = "https://api.snov.io/v2/domain-emails-with-info"

DECISION_TITLES = ("owner", "founder", "president", "principal", "proprietor",
                   "innkeeper", "manager", "director", "partner", "ceo")


def rank(emails):
    """Named decision-makers beat named staff beat generic inboxes.

    A real name in the greeting is worth roughly double the reply rate, but a
    generic info@ that reaches someone beats a perfect guess that reaches nobody.
    """
    def key(e):
        title = (e.get("position") or "").lower()
        named = bool(e.get("first_name"))
        decision = any(t in title for t in DECISION_TITLES)
        generic = e.get("type") == "generic"
        return (
            0 if (named and decision) else 1 if named else 2 if not generic else 3,
            -(e.get("confidence") or 0),
        )
    return sorted(emails, key=key)


def hunter(domain, api_key):
    url = f"{HUNTER_URL}?domain={domain}&limit=10&api_key={api_key}"
    status, data = http_json(url)
    if status != 200:
        detail = (data.get("errors") or [{}])[0].get("details", data.get("error", ""))
        return None, f"hunter {status}: {str(detail)[:120]}"
    out = []
    for e in (data.get("data") or {}).get("emails", []):
        out.append({
            "value": e.get("value", ""),
            "type": e.get("type", ""),
            "confidence": e.get("confidence", 0),
            "first_name": e.get("first_name"),
            "last_name": e.get("last_name"),
            "position": e.get("position"),
            "source": "hunter",
        })
    return out, None


_snov_token = None


def snov_token():
    global _snov_token
    if _snov_token:
        return _snov_token
    cid = os.environ.get("SNOV_CLIENT_ID", "").strip()
    secret = os.environ.get("SNOV_CLIENT_SECRET", "").strip()
    if not (cid and secret):
        return None
    status, data = http_json(SNOV_TOKEN_URL, data={
        "grant_type": "client_credentials",
        "client_id": cid, "client_secret": secret})
    if status != 200:
        return None
    _snov_token = data.get("access_token")
    return _snov_token


def snov(domain):
    token = snov_token()
    if not token:
        return None, "snov: no credentials"
    url = f"{SNOV_DOMAIN_URL}?domain={domain}&type=all&limit=10"
    status, data = http_json(url, headers={"Authorization": f"Bearer {token}"})
    if status != 200:
        return None, f"snov {status}"
    out = []
    for e in (data.get("data") or data.get("emails") or []):
        out.append({
            "value": e.get("email", ""),
            "type": e.get("type", ""),
            "confidence": e.get("emailStatus") == "valid" and 90 or 50,
            "first_name": e.get("firstName"),
            "last_name": e.get("lastName"),
            "position": e.get("position"),
            "source": "snov",
        })
    return out, None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--min-priority", type=int, default=40,
                   help="skip leads below this priority (default 40)")
    p.add_argument("--refresh", action="store_true")
    p.add_argument("--limit", type=int, default=50)
    args = p.parse_args()

    hunter_key = os.environ.get("HUNTER_API_KEY", "").strip()
    have_snov = bool(snov_token())
    if not hunter_key and not have_snov:
        print("No Hunter.io or Snov.io credentials — every lead will route to the "
              "call list. That is a valid way to run this; continuing.\n")

    data = load_pipeline()
    suppressed = load_suppression()

    todo = [b for b in data["businesses"]
            if b.get("audit") and b["audit"]["tier"] != "E"
            and b.get("priority", 0) >= args.min_priority
            and (args.refresh or not b.get("contacts"))
            and not is_suppressed(b, suppressed)]
    todo.sort(key=lambda b: -b.get("priority", 0))
    todo = todo[:args.limit]

    if not todo:
        sys.exit("Nothing to look up. Run audit_sites.py, or lower --min-priority.")

    print(f"Looking up contacts for {len(todo)} leads "
          f"(priority >= {args.min_priority})\n")

    emailed = calls = 0
    for biz in todo:
        site = biz.get("website")
        dom = domain_of(site) if site else ""
        emails, err = [], None

        # Tier A and B have no domain of their own to search, by definition.
        if dom and not biz["audit"]["tier"] == "B":
            if hunter_key:
                emails, err = hunter(dom, hunter_key)
                time.sleep(0.4)
            if not emails and have_snov:
                emails, err = snov(dom)
                time.sleep(0.4)

        emails = rank([e for e in (emails or []) if e.get("value")])
        emails = [e for e in emails if e["value"].lower() not in suppressed]

        if emails:
            best = emails[0]
            biz["contacts"] = {"emails": emails, "best": best["value"],
                               "best_name": best.get("first_name"),
                               "source": best["source"], "looked_up_at": now()}
            biz["outreach"]["channel"] = "email"
            emailed += 1
            who = best.get("first_name") or "(generic)"
            print(f"  @ {biz['name'][:34]:<34} {best['value'][:32]:<32} {who}")
        else:
            biz["contacts"] = {"emails": [], "best": None,
                               "source": None, "looked_up_at": now(),
                               "note": err or ("no domain to search"
                                               if not dom else "no emails found")}
            biz["outreach"]["channel"] = "phone"
            calls += 1
            print(f"  ☎ {biz['name'][:34]:<34} {biz.get('phone', 'no phone'):<32} "
                  f"→ call list")

    save_pipeline(data)
    print(f"\n{emailed} reachable by email, {calls} routed to the call list.")
    print("Next: report.py --calls, then build demos and draft emails.")


if __name__ == "__main__":
    main()
