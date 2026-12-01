# Audit signals — the scoring rubric

`audit_sites.py` turns a website into a tier and a need score. This file documents
what it checks and why, so the scores can be defended to a prospect and tuned when
they're wrong.

## Two scores, multiplied

**Need score (0–100)** — how bad is their web presence, from `audit_sites.py`.

**Fit score (0–100)** — can they pay and will they care, from `find_businesses.py`.
Driven mostly by review count, which is the cheapest available proxy for revenue,
with a penalty below 3.5 stars because struggling businesses rarely buy.

**Priority = need × fit ÷ 100.**

This multiplication is the whole point. A 400-review waterfront inn with a 2013 site
(need 65, fit 95 → **62**) outranks a 6-review craft stall with no site at all
(need 100, fit 15 → **15**), even though the stall's need is objectively worse.
Need alone sends you to businesses that can't write the check.

## Tiers

| Tier | Trigger | Need |
|---|---|---|
| **A** | No `websiteUri` in the Maps listing | 100 |
| **B** | Website points to Facebook, Instagram, Linktree, Yelp, or a locked builder subdomain | 92 |
| **C** | Site fails to load, 4xx/5xx, or scored ≥ 70 | 88 / ≥70 |
| **D** | Scored 40–69 | 40–69 |
| **E** | Scored < 40 | < 40 |

**Tier E is a skip, not a low-priority lead.** Pitching someone whose site is fine
is how you become the guy who emails everybody. Leaving them alone is what keeps
the next twenty emails welcome — and they refer people.

## Signals and weights

### Disqualifying (set the tier outright)

| Signal | Why it matters |
|---|---|
| No website at all | Nothing to defend. They lose every search to competitors who have one. |
| Social page as website | Can't rank in Google for their own name, can't take bookings, don't own the audience. Meta can delete it tomorrow. |
| Site doesn't load | Costing them money today. The most urgent, easiest call to make. |

### Heavy (+18 to +30)

| Signal | Pts | Why |
|---|---|---|
| No viewport meta tag | +30 | Renders desktop-width on phones. Most Door County trip planning happens on a phone, from out of town, right before booking. The single most costly defect. |
| No HTTPS | +25 | Chrome labels it "Not secure." Kills trust instantly on a booking page. |
| Flash content | +25 | No browser has supported it since 2020. The page is literally broken. |
| Near-empty page (<1200 bytes) | +20 | Placeholder or parked domain. |
| Discontinued editor (FrontPage, Dreamweaver, iWeb) | +20 | Nobody can maintain it; the tool no longer exists. |
| jQuery 1.x | +18 | Abandoned 2016, known CVEs. |
| Nested-table layout | +18 | Pre-2010 technique. Reliably indicates no update in 15 years. |

### Moderate (+15)

| Signal | Pts | Why |
|---|---|---|
| Stale copyright (≥3 yrs) | +15 | The most *legible* signal — a prospect can verify it in two seconds, which makes it the best thing to cite in an email. |
| Load time > 3s | +15 | Past 3 seconds most mobile visitors leave. |
| Removed HTML tags (`<font>`, `<center>`, `<marquee>`) | +15 | Dropped from the standard. |

### Credits (negative points)

| Signal | Pts |
|---|---|
| Has viewport meta | −30 |
| Copyright current (≤1 yr) | −10 |
| Open Graph tags | −8 |
| Analytics installed | −5 |

Credits matter as much as penalties: they're what pushes a competent site down into
Tier E so it gets left alone.

## What this does not check

Worth knowing before claiming too much in an email:

- **Rendered appearance.** The script reads HTML, it doesn't look at the page. A
  site can pass every check and still be ugly. Before citing design quality, open it.
- **JavaScript-rendered content.** A React or Vue site may look empty to the
  fetcher. If a site scores oddly high with few signals, open it before pitching.
- **Real Core Web Vitals.** Load time here is one fetch from one machine, not a
  Lighthouse score. Treat it as directional.
- **Accessibility, SEO depth, content quality.** All worth money, none measured here.

When the audit and your eyes disagree, your eyes win — and fix the rubric.

## Tuning

Weights live in `HTML_SIGNALS` in `audit_sites.py`, plus the explicit checks in
`audit_one()`. Tier cutoffs are the `need >= 70` / `need >= 40` lines.

If too much is landing in Tier D, raise the cutoffs — a shorter list of better leads
beats a long list you don't work. If Tier C is full of sites that look fine when
opened, the viewport check is probably firing on JS-rendered pages; add a check for
a framework root element before penalizing.
