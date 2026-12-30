---
name: fare-watch
description: Watch a trip's fare - a HasData Monitor checks Google Flights daily or weekly for a route and dates and records every move of the lowest fare and Google's price level; list and remove watches. Shows the cost in credits before creating anything. Use for "track this flight price", "fare alert", "tell me when flights to X drop", "watch this route", "stop tracking".
license: MIT
---

# fare-watch

Uses the engine of the `trip-dates` skill next to this one:
`../trip-dates/scripts/trips.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/travel-deals-skill`.

1. Plan first: `python3 "${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py" watch add JFK LIS 2027-03-01 2027-03-08` prints the monitor it would create and its
   cost, and creates nothing (no key needed for the plan). Show it to the user.
2. Only after the user says yes: the same command with `--yes`. `--every 7d` checks weekly (default daily, `24h`).
3. `watch list` shows the watches; `watch remove <id>` deletes one.
4. `--demo` shows the plan and a recorded watch list; nothing is created.

Cost: 15 credits a check: about 450 a month daily, 65 weekly. The first check runs on creation as a baseline.
Listing and removing are free.

Rules for showing results: see the `trip-dates` skill, "Presenting results".
