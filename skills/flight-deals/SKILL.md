---
name: flight-deals
description: Where you can fly cheaply from your airport - Google Flights' deals to a region or anywhere, each destination with its round-trip price, Google's typical price for that trip, how far under typical it is (measured for every one, not only the ones Google flags), the dates, stops and airline, through HasData APIs. Use for "cheap flights from X", "where can I fly for cheap", "flight deals to Europe", "weekend getaway deals".
license: MIT
---

# flight-deals

Uses the engine of the `trip-dates` skill next to this one:
`../trip-dates/scripts/trips.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/travel-deals-skill`.

1. Take the airport (`JFK`, or a city like "Boston") and where to: a region or a theme in words (`--to Europe`,
   `--to "beaches"`; default anywhere).
2. Run `python3 "${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py" deals JFK --to Europe`. `--rows 25` shows more. `--demo` runs the recorded JFK to Europe
   deals of December 24, 2026.
3. Show the table as printed. "Under typical" is measured against Google's typical price for each trip; Google itself
   flags only some of them as deals, and the line on top says how many. Only destinations under typical are listed;
   when none are, the cheapest are.

Cost: 15 credits a search (0 again the same day).

Rules for showing results: see the `trip-dates` skill, "Presenting results".
