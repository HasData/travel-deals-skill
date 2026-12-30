---
name: hotel-prices
description: Hotels in a city for your dates from Google Hotels, sorted by the total - the nightly price before taxes, the nightly price with taxes and fees, the total for the stay, stars, rating and reviews - and how much taxes and fees add across them, through HasData APIs. Use for "hotels in X for these dates", "hotel prices with taxes", "how much are hotel fees in X", "cheapest 4-star hotel in X".
license: MIT
---

# hotel-prices

Uses the engine of the `trip-dates` skill next to this one:
`../trip-dates/scripts/trips.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/travel-deals-skill`.

1. Take the city and the dates: `Lisbon 2027-03-01 2027-03-08`.
2. Run `python3 "${CLAUDE_SKILL_DIR}/../trip-dates/scripts/trips.py" hotels Lisbon 2027-03-01 2027-03-08`. `--stars 4` keeps 4 stars and up; `--adults 2` prices
   two; `--rows 30` shows more. `--demo` runs the recorded Lisbon search for March 1 to 8.
3. Show the table as printed. Google Hotels mixes hotels, hostels and rooms to rent; the Stars column is empty for
   places without a hotel class.

Cost: 10 credits a search (0 again the same day).

Rules for showing results: see the `trip-dates` skill, "Presenting results".
