# Outreach — templates, rules, cadence

## The one rule

**Every claim must trace to `audit.signals` in pipeline.json.** If the email says
"your site is slow," the audit must have recorded a load-time failure. Writing
criticism you didn't verify is how you lose a prospect who knows their own site
better than you do — and in a county of 30,000 year-round residents, how you lose
their friends too.

When in doubt, describe what you *built* rather than what's *wrong*. "Here's what
yours could look like" needs no accusation to land.

## Shape of a good email

Under 150 words. One ask. No attachment on the first touch (attachments trip spam
filters from cold domains) — link the demo instead.

1. **Prove you're local and real** — name their town, something specific
2. **One concrete observation** — from the audit, stated plainly, no shaming
3. **The demo** — you already did the work, link it
4. **One small ask** — 15 minutes, not "let's discuss your digital strategy"
5. **Legal footer** — see below, non-negotiable

Skip: "I hope this email finds you well," "I wanted to reach out," "synergy,"
"in today's digital landscape," any sentence about your own credentials.

## Subject lines

Lowercase, specific, no hype. These read like a neighbor, not a vendor.

- `quick question about <business>'s website`
- `made you something — <business>`
- `<business> on mobile`
- `noticed your site is down`  ← only if the audit actually found it down

Never: "Boost Your Revenue 300%", "Website Redesign Opportunity", anything with an
emoji or an exclamation point.

## Templates by tier

Fill `{braces}` from pipeline.json. Keep the voice plain — this should sound like
it was typed once, by a person, for them.

### Tier A — no website

```
Subject: quick question about {name}

Hi {first_name},

I'm Will — I build websites for Door County businesses, out of Sturgeon Bay.

I was looking through {town} listings and noticed {name} doesn't have a website,
just the Google listing. With {review_count} reviews at {rating} stars, you've
clearly got people who love the place — they just have nowhere to send a friend
who asks "where was that?"

So I mocked one up using your real photos and reviews: {demo_url}

It's yours to look at either way, no strings. If it's close, I can have the real
thing live in about two weeks. Worth 15 minutes?

Will
Peninsula Web Services · Sturgeon Bay, WI · (920) 555-0123
```

### Tier B — Facebook page as their website

```
Subject: {name} on Google

Hi {first_name},

Will here — I design websites for Door County businesses.

I went looking for {name} and found your Facebook page, which looks great, but
it's doing you one disservice: Facebook pages don't rank in Google search. When a
visitor searches "{category} in {town}," you're competing with your own social
feed instead of showing up.

Here's what a site you actually own could look like: {demo_url}

Built from your real reviews and hours. If you like it, two weeks to live. Free
to look either way — want to talk Thursday?

Will
Peninsula Web Services · Sturgeon Bay, WI · (920) 555-0123
```

### Tier C — broken, insecure, or not mobile

```
Subject: {name} on mobile

Hi {first_name},

I'm Will, a web designer in Sturgeon Bay.

I pulled up {domain} on my phone this morning and {primary_signal}. That's worth
flagging because most people planning a Door County trip are searching on a phone,
usually from somewhere else, usually right before they book.

I rebuilt your homepage to show what it'd look like fixed: {demo_url}

Same content, same photos — just works on a phone. Happy to walk you through what
I'd change, 15 minutes, no pitch.

Will
Peninsula Web Services · Sturgeon Bay, WI · (920) 555-0123
```

### Tier D — dated

Softer. They're not broken, so lead with opportunity, never with insult.

```
Subject: made you something — {name}

Hi {first_name},

Will here — I design websites for businesses around the county.

Your site's been doing its job, but it's been a few years ({stale_signal}), and a
lot has changed about how visitors find places up here. I had a slow afternoon and
rebuilt your homepage to show what a refresh could look like: {demo_url}

Your words, your photos, just a newer frame. No obligation at all — if it's useful
as a reference even with someone else, take it.

If you'd like to talk it through, I'm around.

Will
Peninsula Web Services · Sturgeon Bay, WI · (920) 555-0123
```

## Required footer — CAN-SPAM

Cold B2B email is legal in the US, but only when every message carries all four:

1. **Truthful subject and headers** — no fake "RE:" or "FWD:"
2. **A real physical postal address** — a PO box is fine, a fake one is a violation
3. **A working opt-out** — honored within 10 business days
4. **Clear it's a solicitation** — the templates do this by being obviously a pitch

Append to every email:

```
---
Peninsula Web Services · [STREET ADDRESS], Sturgeon Bay, WI 54235
Not interested? Reply "no thanks" and I won't contact you again.
```

Penalties run over $50,000 per message. The footer costs two lines.

**Fill in the real street address before the first send.** A placeholder address is
itself the violation.

## Who you may contact

Only email addresses the business published for business contact — on their own
site, in their Maps listing, in a directory they chose to join. Hunter.io and
Snov.io return addresses found on public pages; that's fine.

Never: a personal address found through another channel, or a pattern guess
(`firstname@domain`) invented without a source. A guessed address that bounces
damages your sending domain, and a guessed address that *works* is worse — it means
you reached someone who never published it.

## Follow-up cadence

Two follow-ups, then stop. The demo link is the gift; after three touches you're
a nuisance.

| When | What |
|---|---|
| Day 0 | Initial email with demo |
| Day 4 | One line: "Did the mockup come through? Happy to send a PDF." |
| Day 12 | Close the loop: "I'll leave you be — the demo stays up through {month} if it's useful." |

The day-12 message converts surprisingly often, because it removes pressure and
sets a deadline at the same time. After it, add them to `prospects/suppression.txt`
unless they reply.

## Seasonality

Door County runs on the tourist calendar, and it should shape when you send.

- **Nov–Feb** — best window. Owners have time, are thinking about next season, and
  budgets reset. Pitch builds that launch before May.
- **Mar–Apr** — good, but urgent framing works: "live before Memorial Day."
- **May–Oct** — worst. They're slammed. Keep volume low, and if you do send, say
  "I know you're in season — want me to follow up in November?" That one line
  buys goodwill and a warm November lead.

A prospect who says "call me in the fall" is not a loss. Record it in the pipeline
with a follow-up date and actually call.
