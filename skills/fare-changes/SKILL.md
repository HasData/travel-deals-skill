---
name: fare-changes
description: What the fare watches caught since the last look - the lowest fare's move with the percent, and Google's price level going from typical to low or high, with the date - read from HasData's Monitors feed for free. Use for "did my flight get cheaper", "fare changes", "any price drops on my watched flights".
license: MIT
---

# fare-changes

Uses the engine of the `trip-dates` skill next to this one:
`../trip-dates/scripts/trips.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/travel-deals-skill`.

1. Run `python3 "${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py" changes`. It shows what changed since the last run and moves the "last time" mark;
   `--peek` leaves the mark, `--all` shows everything recent.
2. Show the list as printed. The first check of a watch is a baseline, not a change.
3. `--demo` reads a recorded feed with one fresh watch and its baseline.

Cost: free; the watches spend credits on their checks.

Rules for showing results: see the `trip-dates` skill, "Presenting results".
