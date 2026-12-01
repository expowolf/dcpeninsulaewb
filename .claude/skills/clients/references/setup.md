# Setup — API keys, costs, limits

Three services. Google is required; the email tools are optional (without them
every lead routes to the phone call list, which is a legitimate way to run this).

Check status any time:

```bash
python3 .claude/skills/clients/scripts/check_setup.py
```

## Google Places API — required

Powers the Maps scan.

1. <https://console.cloud.google.com/> → create a project
2. Enable **Places API (New)** — not the legacy "Places API"
3. Credentials → Create credentials → API key
4. Restrict the key to the Places API. An unrestricted key that leaks gets abused
   and billed to you.

```bash
export GOOGLE_MAPS_API_KEY="AIza..."
```

**Cost:** Text Search with the field mask this skill uses bills at the Enterprise
tier, because `websiteUri` and `reviews` are Enterprise fields. Google includes a
monthly free allowance per SKU, and pricing changes — check
<https://developers.google.com/maps/billing-and-pricing/pricing> before a large
run rather than trusting a number written here.

Rough shape: a 14-town × 6-category scan issues a few hundred requests. Set a
billing budget alert before the first big run.

**Reducing cost:** narrow `--towns` and `--categories`. A scan of three towns and
one category is a handful of requests and finds plenty for one week of outreach.

## Hunter.io — optional

Email lookup, tried first.

1. <https://hunter.io/> → sign up
2. Dashboard → API → copy the key

```bash
export HUNTER_API_KEY="..."
```

**Free tier:** 25 domain searches/month. Paid starts around $34/mo for 500.

For 20 prospects a week the free tier runs out fast; the paid entry plan is about
one hour of billable work per month, which pays for itself on a single reply.

## Snov.io — optional

Fallback when Hunter finds nothing. Uses OAuth, so two values.

1. <https://snov.io/> → sign up
2. Settings → API → create credentials

```bash
export SNOV_CLIENT_ID="..."
export SNOV_CLIENT_SECRET="..."
```

**Free tier:** ~50 credits/month.

Running both is worth it — they crawl different sources and the overlap is far
from complete. Hunter is generally better on established domains, Snov on smaller
and newer ones, which skews toward exactly the businesses in this pipeline.

## Gmail

No key needed here. Drafts go through the connected Gmail MCP server using
`mcp__Gmail__create_draft`. If Gmail isn't connected, connect it in Claude's
connector settings.

The skill creates drafts only. Sending stays manual, in Gmail, by the user.

## Making keys persistent

Per-shell exports vanish. For a durable setup, add them to your shell profile:

```bash
cat >> ~/.bashrc <<'EOF'
export GOOGLE_MAPS_API_KEY="..."
export HUNTER_API_KEY="..."
export SNOV_CLIENT_ID="..."
export SNOV_CLIENT_SECRET="..."
EOF
```

**Never commit keys to the repo.** Confirm `.env` and friends are gitignored before
putting anything real in a file. These keys bill to a credit card.

## Rate limits and manners

The scripts sleep between calls (0.25s Places, 0.4s email lookups). That's for the
APIs' sake and yours — bursts trigger throttling.

The site auditor fetches at most 600KB per site, one request each, with a
descriptive User-Agent identifying Peninsula Web Services and its domain. It
doesn't crawl beyond the homepage. That's deliberate: one polite request to a
public homepage is ordinary web traffic, while crawling a stranger's whole site to
sell to them is not something to do uninvited.
