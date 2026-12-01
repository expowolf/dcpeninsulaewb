---
name: clients
description: >
  Find and pitch new website clients for Peninsula Web Services in Door County, WI.
  Scans Google Maps for local businesses, audits whether they have no website or an
  outdated one, finds owner emails via Hunter.io or Snov.io (falling back to a
  phone-call report when no email exists), builds a personalized one-page demo site,
  and writes cold outreach emails as Gmail DRAFTS for human review. Use this skill
  whenever the user wants leads, prospects, new clients, cold outreach, a prospecting
  run, "who needs a website", a list of businesses to pitch, or mentions finding
  customers in Door County or any specific town — even if they don't say "prospecting"
  or name this skill. Also use it for follow-ups on existing prospects or to check
  pipeline status.
---

# Clients — prospecting pipeline for Peninsula Web Services

Find Door County businesses whose web presence is hurting them, prove it with a real
demo, and put a ready-to-send email in front of the user.

The whole point of this pipeline is **specificity**. A generic "I build websites" email
gets deleted. An email that says "your site doesn't load on phones, and 71% of your
visitors are on phones — here's what yours could look like, built from your real photos
and reviews" gets answered. Every stage below exists to earn that specificity.

**The user sends. You never do.** Drafts land in Gmail; they read and hit send. This is
non-negotiable — not because sending is technically hard, but because the user's name
and reputation are on every message, in a county small enough that a bad cold email
travels fast. Protecting that is the most valuable thing this skill does.

## Before you start

Check that credentials exist. If any are missing, say which and stop — don't improvise
around a missing key by scraping.

```bash
python3 .claude/skills/clients/scripts/check_setup.py
```

Needed: `GOOGLE_MAPS_API_KEY`, plus `HUNTER_API_KEY` and/or `SNOV_CLIENT_ID` +
`SNOV_CLIENT_SECRET`. Gmail comes through the connected MCP server. See
`references/setup.md` for how to get each and what they cost.

## The pipeline

Six phases. Run them in order; each writes into `prospects/pipeline.json`, which is the
single source of truth and safe to re-run against (scripts skip work already done unless
you pass `--refresh`).

### 1. Scan — who's out there

```bash
python3 .claude/skills/clients/scripts/find_businesses.py \
  --towns "Sister Bay,Ephraim,Fish Creek" \
  --categories lodging,dining \
  --limit 40
```

Searches Google Places across town × category and records name, address, phone,
website (or its absence), rating, review count, and Maps URL.

Default towns are the whole peninsula; default categories are the ones that can actually
pay — lodging, dining, retail, activities, services, agriculture. Narrow when the user
names a town or type. `--list-categories` shows the full set.

### 2. Audit — who actually needs help

```bash
python3 .claude/skills/clients/scripts/audit_sites.py
```

Fetches every listed website and scores it. Businesses sort into tiers:

| Tier | Meaning | Why they're worth contacting |
|---|---|---|
| **A** | No website at all | Highest intent — nothing to defend, everything to gain |
| **B** | Facebook/Instagram page used as the website | They know they need presence; they just don't own it |
| **C** | Site is broken, insecure, or unusable on mobile | Demonstrable, urgent, costing them bookings today |
| **D** | Site works but is visibly dated | Real but softer need — lead with competitors, not shame |
| **E** | Site is modern and fine | **Skip.** Don't pitch these |

Tier E exists so the user doesn't burn goodwill pitching someone who's happy. Respecting
that is what keeps the next twenty emails welcome.

Need score (how bad) is multiplied against fit score (can they pay, do they care —
driven mostly by review count and category) to produce **priority**. A 400-review
waterfront inn with a 2013 site outranks a 6-review craft stall with no site at all.

`references/audit-signals.md` lists every signal and its weight. Read it when the user
questions a score or wants the rubric tuned.

### 3. Contact — find a human

```bash
python3 .claude/skills/clients/scripts/find_emails.py --min-priority 50
```

Tries Hunter.io first, then Snov.io, on the business's own domain. Prefers a named
owner or manager over `info@`, because a name in the greeting roughly doubles reply
rates — but takes a generic address over nothing.

Tier A businesses have no domain, so email lookup can't work by definition. Those,
plus any lookup that comes back empty, flow into the **call list** instead:

```bash
python3 .claude/skills/clients/scripts/report.py --calls
```

This writes `prospects/call-list.md` — name, phone, what's wrong with their presence,
and a one-line opener — sorted by priority. This is the report the user asked for, and
for Tier A it's often the *better* channel anyway: a business with no website usually
has no one checking email either.

### 4. Build — prove it

For each qualified lead, build a one-page demo at `prospects/<slug>/demo/index.html`
using their **real** data: actual business name, address, hours, phone, their best
Google reviews quoted verbatim, their category and town.

Use the template at `assets/demo-template.html` as the base — it carries the Peninsula
Web Services design system (Fraunces + Inter, lake-navy and cherry palette) so demos
look like they came from a real studio, and it means you aren't redesigning from zero
forty times.

For **priority ≥ 75 leads only**, go further: invoke the `ui-ux-pro-max` or
`premium-website-builder` skills to generate something genuinely tailored to that
business. These are the leads worth an hour. Spending that hour on every lead is how
the pipeline stops being worth running.

Rules that keep demos honest:
- Use their real photos from Maps where available; otherwise the template's SVG
  illustrations. Never invent photography of a place you haven't seen.
- Never invent awards, statistics, or testimonials. Quote only real reviews, attributed.
- Mark it a concept: the footer says "Concept design by Peninsula Web Services — not
  affiliated with <business>." This matters legally and it's just honest.

### 5. Draft — write the email

Read `references/outreach.md` before writing a single email. It has the templates per
tier, subject-line patterns, the follow-up cadence, and the CAN-SPAM requirements that
have to be in every message.

The one rule that matters most: **every claim in the email must trace to the audit
JSON.** If you write "your site is slow," `audit.signals` must contain a load-time
failure. Made-up criticism is the fastest way to lose a prospect who knows their own
site — and in a county this size, to lose their friends too.

Create each as a Gmail draft, never a send:

```
mcp__Gmail__create_draft
```

Attach or link the demo. Keep it under 150 words. One ask: a 15-minute call.

### 6. Review — hand it over

Stop. Show the user a table of what's queued:

```
PROSPECT                 TIER  PRI  CONTACT              DEMO   DRAFT
Bluff & Bay Inn          C     88   marie@bluffbay.com   ✓      ✓ Gmail
Northport Charters       A     81   — (call 920-555-…)   ✓      call list
Ridge Road Pottery       D     64   info@ridgeroad.com   ✓      ✓ Gmail
```

Then say plainly: drafts are in Gmail, review and send. Offer to revise any of them.

Do not send. Do not offer to send. If the user explicitly says "send them," confirm
once with the count and recipients, then send only the drafts they named.

## Batch size

Cap each run at **20 prospects** unless the user asks for more. Twenty is about what a
person can actually review in a sitting, and a pipeline whose drafts never get read is
worse than no pipeline. It also keeps a new sending domain under spam thresholds —
sudden volume from a cold domain lands everything in Promotions.

## Suppression

Before drafting anything, check `prospects/suppression.txt` and skip any domain, email,
or business on it. Add to it immediately when someone asks not to be contacted, bounces,
or is marked a bad fit. The scripts read it automatically; honor it when drafting too.

Someone who said no once and gets pitched again tells people. Someone who said no and
was respected sometimes refers you anyway.

## Legal floor

Cold B2B email is legal under CAN-SPAM, but only if every message has: a truthful
subject and header, a real physical mailing address, a working one-click opt-out, and
honest identification that it's a solicitation. `references/outreach.md` builds these
into the templates — don't strip them to save space.

Only contact publicly listed business addresses. Never a personal address found
elsewhere, never a harvested pattern guess (`firstname@domain` invented without a
source). The difference between prospecting and spamming is whether the business
published that address for this purpose.

## Files

```
scripts/
  check_setup.py        credential + dependency check
  find_businesses.py    Google Places scan → pipeline.json
  audit_sites.py        website scoring → tier, need_score
  find_emails.py        Hunter.io → Snov.io → call-list fallback
  report.py             call list, pipeline summary, status table
references/
  setup.md              API keys, costs, rate limits
  audit-signals.md      the full scoring rubric
  outreach.md           email templates, CAN-SPAM, follow-up cadence
assets/
  demo-template.html    branded one-page demo base
```
