#!/usr/bin/env python3
"""Check that the prospecting pipeline has what it needs to run."""
import os
import sys

CHECKS = [
    ("GOOGLE_MAPS_API_KEY", True,
     "Google Places API — required for the Maps scan (phase 1)."),
    ("HUNTER_API_KEY", False,
     "Hunter.io — email lookup. Either this or Snov.io is needed for phase 3."),
    ("SNOV_CLIENT_ID", False, "Snov.io client id — fallback email lookup."),
    ("SNOV_CLIENT_SECRET", False, "Snov.io client secret — pairs with SNOV_CLIENT_ID."),
]


def main():
    print("clients — setup check\n")
    present, missing_required = {}, []

    for name, required, note in CHECKS:
        val = os.environ.get(name, "").strip()
        present[name] = bool(val)
        mark = "ok  " if val else ("MISS" if required else "--  ")
        shown = f"{val[:6]}…{val[-4:]}" if len(val) > 12 else ("set" if val else "not set")
        print(f"  [{mark}] {name:<22} {shown}")
        print(f"         {note}")
        if required and not val:
            missing_required.append(name)

    has_email_tool = present["HUNTER_API_KEY"] or (
        present["SNOV_CLIENT_ID"] and present["SNOV_CLIENT_SECRET"])

    print("\nPython: stdlib only — no pip install needed.")
    print("Gmail:  drafts go through the connected Gmail MCP server, not a key here.")

    print()
    if missing_required:
        print("BLOCKED — cannot run the Maps scan without: " + ", ".join(missing_required))
        print("See .claude/skills/clients/references/setup.md")
        sys.exit(1)
    if not has_email_tool:
        print("PARTIAL — Maps scan and audit will run, but email lookup is unavailable.")
        print("Every lead will route to the phone call list instead.")
        print("Add HUNTER_API_KEY or SNOV_CLIENT_ID + SNOV_CLIENT_SECRET to enable email.")
        sys.exit(0)
    print("READY — all phases available.")


if __name__ == "__main__":
    main()
