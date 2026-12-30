---
name: fare-check
description: Is this a good fare? One trip's flights on Google Flights - the cheapest options with airlines, stops and travel time - plus Google's own verdict (low, typical or high, with the typical price range) and its price history for the same search over the past two months, the lowest and highest and when, through HasData APIs. Use for "is this a good price for flights to X", "flight price history", "should I book now" (facts only), "cheapest flight on these dates".
license: MIT
---

# fare-check

Uses the engine of the `trip-dates` skill next to this one:
`../trip-dates/scripts/trips.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/travel-deals-skill`.

1. Take the route and the dates: `JFK LIS 2027-03-01 2027-03-08` (leave the return date out for one way).
2. Run `python3 "${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py" fare JFK LIS 2027-03-01 2027-03-08`. `--adults 2` prices two. `--demo` runs the recorded
   JFK to Lisbon search for March 1 to 8.
3. Show the output as printed. The level and the typical range are Google's; the history is Google's record of the
   lowest fare for this search, day by day. Don't turn them into "book now" or "wait".

Cost: 15 credits a search (0 again the same day).

Rules for showing results: see the `trip-dates` skill, "Presenting results".
