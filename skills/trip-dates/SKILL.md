---
name: trip-dates
description: Which days of a month make a round trip cheapest - Google Flights' lowest fare for every departure day laid out as a calendar, the cheapest and the priciest day for the same number of nights, and what the same hotels cost for those two weeks, through HasData APIs. A flexible-dates flight and hotel search inside your agent, nothing booked. Use for "cheapest time to fly", "best dates to travel to X", "when should I go to Lisbon", "cheapest week in March", "flexible dates". Also holds the engine that fare-check, hotel-prices, flight-deals, fare-watch and fare-changes use.
license: MIT
compatibility: Python 3.9+ with the standard library only. Needs network access to api.hasdata.com and a HasData API key in HASDATA_API_KEY for live data. Runs on recorded data with --demo, without a key.
metadata:
  author: HasData
  version: "0.1.0"
---

# Trip Dates

The fare for every departure day of a month, the cheapest and the priciest, and the hotels for both weeks.

## Run it

The engine is `scripts/trips.py` in this folder (in Claude Code: `${CLAUDE_SKILL_DIR}/scripts/trips.py`).
Use `python3` (on Windows, `python`).

1. Take where from, where to, the month and the nights. Airports go as codes (`JFK`, `LIS`); 55 big cities work
   by name ("New York", "Lisbon"), and the calendar uses a city's main airport.
2. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/trips.py" dates JFK Lisbon --month 2027-03 --nights 7`.
   - `--adults 2` prices two travellers.
   - `--city Lisbon` names where to look for hotels when the destination is an airport code the tool doesn't know.
   - `--no-hotels` skips the hotels (15 credits instead of 35).
   - `--json` gives everything as JSON. `--demo` replays a real recorded search (JFK to Lisbon, March 2027, checked
     December 24, 2026) with no key.
3. If the engine says `HASDATA_API_KEY` is not set, tell the user to get a key at https://app.hasdata.com/sign-up (free plan:
   1,000 credits a month, no card) and set it in their shell, and offer `--demo` meanwhile. Never ask for the key in
   the chat, never print it, never write it to a file.
4. Show the output as printed (see "Presenting results"). Offer `fare-check` for the dates the user likes.

## What it costs

| Run | Credits |
|---|---|
| The month's calendar (Google Flights Calendar) | 15 |
| Hotels for the cheapest and the priciest week (Google Hotels, two searches) | 20 |
| The same search again the same day | 0, cached in `~/.travel-deals/cache` |

## The other commands

They sit next to this folder and call the same engine:

- `fare-check`: one trip's fares, the flights behind them, Google's price level and its price history for the search.
- `hotel-prices`: hotels for dates, with the price before taxes, with taxes and fees, and the total.
- `flight-deals`: destinations from an airport against Google's typical price for each trip.
- `fare-watch`: a HasData Monitor on a trip's fare (asks before spending).
- `fare-changes`: what the watches caught since the last look, free.

## How it reads prices

Read `references/method.md` when the user asks how a number was found. In short:

- **The calendar** is Google Flights' lowest round-trip fare for each departure day with the same trip length, in USD.
- **Hotels** are compared only where the same hotel shows a total price in both weeks; with three or more of 4 stars and
  up, only those. Totals include taxes and fees as Google Hotels shows them.
- **Google's price level** ("low", "typical", "high") and its price history are Google's own, for the exact search.

## Presenting results

1. Show the engine's Markdown as it is.
2. Fares change often; a calendar is one check on one day. Say so when the user is about to book.
3. You may add up to two short lines from the output. Don't tell the user to book now or to wait; give the numbers.
4. Nothing is booked, held or paid for, and no account is used. Booking happens on Google Flights or the airline's site.

## Demo

`--demo` reads real HasData responses recorded on December 24, 2026: the JFK to Lisbon calendar for March 2027, hotels
in Lisbon for March 1 to 8 and March 26 to April 2, the flights for March 1 to 8, and deals to Europe from JFK.
`references/method.md` lists the exact demo commands. Anything outside the recording stops and says to set a key.
