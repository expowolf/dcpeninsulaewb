#!/usr/bin/env python3
"""Reporting — the phone call list, the pipeline status table, and lead detail.

The call list is the deliverable for every business that has no findable email.
It is sorted by priority and carries the opener, so it can be worked straight
down the page with a phone in hand.
"""
import argparse
from pathlib import Path

from _common import load_pipeline, load_suppression, is_suppressed

TIER_WHY = {
    "A": "No website at all — only a Google Maps listing.",
    "B": "Using a social page instead of a site they own.",
    "C": "Site is broken, insecure, or unusable on a phone.",
    "D": "Site works but is visibly dated.",
    "E": "Site is current.",
}


# Headlines are noun phrases for the status table; an opener has to be a sentence
# someone can say out loud without stumbling. Map rather than reuse.
SPOKEN = {
    "site is a placeholder": "it's still showing a placeholder page",
    "not usable on mobile": "it doesn't quite fit on a phone screen",
    "insecure (no HTTPS)": "Chrome is flagging it as “not secure”",
    "site is down or broken": "it wasn't loading for me at all",
    "slow to load": "it was taking a while to come up",
    "dated design": "it's looking a little dated",
}


def spoken(headline):
    if headline in SPOKEN:
        return SPOKEN[headline]
    if headline.startswith("last updated around "):
        return f"the footer still says {headline.rsplit(' ', 1)[-1]}"
    return "a couple of things I thought you'd want to know about"


def opener(biz):
    """One line the user can actually say out loud when the phone picks up."""
    tier = biz["audit"]["tier"]
    town = biz.get("town", "Door County")
    if tier == "A":
        return (f"Hi, this is Will with Peninsula Web Services here in Door County. "
                f"I was looking up {town} businesses on Google and noticed "
                f"{biz['name']} doesn't have a website listed — is that right?")
    if tier == "B":
        return (f"Hi, this is Will with Peninsula Web Services. I noticed "
                f"{biz['name']} is running off a Facebook page — do you ever have "
                f"folks say they couldn't find you on Google?")
    return (f"Hi, this is Will with Peninsula Web Services here in Door County. "
            f"I was on your website this morning and noticed "
            f"{spoken(biz['audit'].get('headline', ''))}. "
            f"Do you have two minutes?")


def call_list(data, out_path, min_priority):
    suppressed = load_suppression()
    rows = [b for b in data["businesses"]
            if b.get("audit") and b["audit"]["tier"] != "E"
            and b.get("priority", 0) >= min_priority
            and not is_suppressed(b, suppressed)
            and not (b.get("contacts") or {}).get("best")]
    rows.sort(key=lambda b: -b.get("priority", 0))

    lines = ["# Call list — Peninsula Web Services", "",
             f"{len(rows)} businesses with no findable email address, "
             f"sorted by priority.", "",
             "These are not failures of the email lookup. A business with no website "
             "usually has nobody watching a generic inbox either — the phone is the "
             "better channel, and almost nobody else is calling them.", ""]

    for i, b in enumerate(rows, 1):
        a = b["audit"]
        lines += [
            f"## {i}. {b['name']}  ·  priority {b.get('priority', 0)}",
            "",
            f"- **Phone:** {b.get('phone') or '— none listed —'}",
            f"- **Town:** {b.get('town', '')}  ·  {b.get('category', '')}"
            f"  ·  {b.get('review_count', 0)} reviews, {b.get('rating', '—')}★",
            f"- **Address:** {b.get('address', '')}",
            f"- **Maps:** {b.get('maps_url', '')}",
            f"- **Tier {a['tier']}:** {TIER_WHY.get(a['tier'], '')}",
            "",
            "**What's wrong:**",
        ]
        for s in a.get("signals", []):
            lines.append(f"- {s}")
        lines += ["", "**Opener:**", "", f"> {opener(b)}", "", "---", ""]

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text("\n".join(lines))
    print(f"Wrote {out_path} — {len(rows)} businesses to call.")


def status(data):
    rows = [b for b in data["businesses"] if b.get("audit")]
    rows.sort(key=lambda b: -b.get("priority", 0))
    print(f"{'PROSPECT':<34}{'TIER':<6}{'PRI':<5}{'CONTACT':<30}{'DEMO':<7}DRAFT")
    print("-" * 94)
    for b in rows[:40]:
        c = b.get("contacts") or {}
        contact = c.get("best") or (f"☎ {b.get('phone', '')}" if b.get("phone")
                                    else "—")
        demo = "✓" if (b.get("demo") or {}).get("path") else "—"
        o = b.get("outreach") or {}
        draft = {"drafted": "✓ Gmail", "sent": "sent", "skipped": "skip"}.get(
            o.get("status"), "—")
        if o.get("channel") == "phone" and draft == "—":
            draft = "call list"
        print(f"{b['name'][:33]:<34}{b['audit']['tier']:<6}"
              f"{b.get('priority', 0):<5}{contact[:29]:<30}{demo:<7}{draft}")
    if len(rows) > 40:
        print(f"... and {len(rows) - 40} more")

    tiers = {}
    for b in rows:
        t = b["audit"]["tier"]
        tiers[t] = tiers.get(t, 0) + 1
    print("\n" + "  ".join(f"{k}={tiers.get(k, 0)}" for k in "ABCDE") +
          f"   total {len(rows)}")


def detail(data, name_part):
    for b in data["businesses"]:
        if name_part.lower() in b["name"].lower():
            import json
            print(json.dumps(b, indent=2))
            return
    print(f"No business matching {name_part!r}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--calls", action="store_true", help="write the phone call list")
    p.add_argument("--status", action="store_true", help="pipeline status table")
    p.add_argument("--detail", help="dump one lead's full record by name")
    p.add_argument("--min-priority", type=int, default=30)
    p.add_argument("--out", default="prospects/call-list.md")
    args = p.parse_args()

    data = load_pipeline()
    if args.detail:
        detail(data, args.detail)
    elif args.calls:
        call_list(data, args.out, args.min_priority)
    else:
        status(data)


if __name__ == "__main__":
    main()
