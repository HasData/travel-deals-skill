<p align="center">
  <img src="docs/travel-deals.gif" width="100%" alt="A March calendar of round-trip fares from New York to Lisbon: $547 leaving March 1, $775 leaving March 26 for the same seven nights">
</p>
<p align="center"><sub>Real Google Flights and Google Hotels prices recorded through HasData on December 24, 2026. <a href="docs/travel-deals.mp4">With sound (MP4)</a></sub></p>

<h1 align="center">Travel Deals</h1>

<p align="center"><b>Find the days that make a trip cheap: every departure day's fare, the hotels for that week, and what Google thinks of the price.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-22c55e" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776ab" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/dependencies-none-0f172a" alt="No dependencies">
  <img src="https://img.shields.io/badge/Agent%20Skills-Claude%20Code%20%C2%B7%20Cursor%20%C2%B7%20Codex-f59e0b" alt="Agent Skills">
</p>

A flexible-dates trip planner for your AI agent. Name a route, a month and the nights, and it lays out Google Flights'
lowest round-trip fare for every departure day, picks the cheapest and the priciest, and prices the same hotels for
both weeks. For a chosen trip it shows the flights, Google's own verdict on the price and its price history, and it can
watch the fare for you. Data comes from [HasData](https://hasdata.com) APIs, one key for flights and hotels. Nothing is
booked.

## A real example

On December 24, 2026, a seven-night round trip from New York (JFK) to Lisbon in March 2027 cost $547 leaving March 1
and $775 leaving March 26:

```
/trip-dates JFK Lisbon --month 2027-03 --nights 7

Leave Mar 1: $547. Leave Mar 26: $775, 42% more for the same 7 nights. The middle of the month: $667.

| Mon         | Tue     | Wed     | Thu     | Fri         | Sat     | Sun     |
| **1: $547** | 2: $547 | 3: $586 | 4: $586 | 5: $687     | 6: $684 | 7: $687 |
| 8: $586     | 9: $586 | 10: $622| 11: $622| 12: $733    | 13: $737| 14: $714|
| 15: $667    | 16: $661| 17: $586| 18: $752| 19: $737    | 20: $726| 21: $709|
| 22: $719    | 23: $586| 24: $586| 25: $749| 26: $775 ▲ | 27: $746| 28: $667|
| 29: $661    | 30: $626| 31: $622|         |             |         |         |

Hotels in Lisbon: the same 4 hotels of 4 stars and up cost a median $977 for the Mar 1 week
and $952 for the Mar 26 week, taxes and fees included.

|        | Leave Mar 1 | Leave Mar 26 |
| Flight | $547        | $775         |
| Hotel  | $977        | $952         |
| Trip   | $1,524      | $1,727       |
```

For March 1 to 8, Google Flights called $547 a typical price (typical $510 to $900). Its own price history for that
search had $546 two days earlier, and $628 at its highest, from late October. The cheapest seats flew through
Casablanca; the cheapest nonstop was $626.

Full output of every command: [docs/example.md](docs/example.md).

## Try it in ten seconds, without a key

```bash
git clone https://github.com/HasData/travel-deals-skill && cd travel-deals-skill
python3 skills/trip-dates/scripts/trips.py dates --demo
```

On Windows the command is `python` instead of `python3`. The demo replays the real responses behind the example
above. Nothing to install, no key, no credits.

## Install

```bash
npx skills add hasdata/travel-deals-skill
```

Then, in your agent:

```
/trip-dates "New York" Lisbon --month 2027-03 --nights 7
```

or just ask: *"What's the cheapest week to fly from New York to Lisbon in March, and what do hotels cost that week?"*

<details>
<summary>Claude Code plugin, and other agents</summary>

```
/plugin marketplace add https://github.com/HasData/travel-deals-skill
/plugin install travel-deals@hasdata-travel-deals
```

Commands then show up as `/travel-deals:trip-dates` and so on. For any other agent, clone the repo and point it at
`skills/`. Each command is a folder with a `SKILL.md`; all of them use the engine in
`skills/trip-dates/scripts/trips.py`, so keep the folders together.

Without an agent, the engine is a plain command line tool:

```bash
python3 skills/trip-dates/scripts/trips.py fare JFK LIS 2027-03-01 2027-03-08
python3 skills/trip-dates/scripts/trips.py hotels Lisbon 2027-03-01 2027-03-08 --stars 4
```
</details>

## Commands

| Command | What you get |
|---|---|
| `/trip-dates <from> <to> --month --nights` | Every departure day's lowest round-trip fare as a calendar, the cheapest and the priciest day, and the same hotels priced for both weeks |
| `/fare-check <from> <to> <date> [<return>]` | The flights for a trip, Google's verdict (low, typical, high, and the typical range) and its price history for the search |
| `/hotel-prices <city> <check-in> <check-out>` | Hotels with the nightly price before taxes, with taxes and fees, and the total; how much taxes and fees add |
| `/flight-deals <from> --to <region>` | Destinations from your airport, measured against Google's typical price for each trip |
| `/fare-watch add\|list\|remove <trip>` | A daily or weekly HasData Monitor on a trip's fare. Shows the cost and asks before creating anything |
| `/fare-changes` | What the watches caught since you last looked |

Airports go as codes (`JFK`, `LIS`), and 55 big cities work by name. Every command takes `--json` and `--demo`;
the price commands and watches take `--adults`.

## HasData key and credits

Live data needs a HasData API key. The free plan gives **1,000 credits a month with no card**
([pricing](https://hasdata.com/prices)), and only successful requests are charged.

| Run | Credits |
|---|---|
| `/trip-dates` | 35: the calendar (15) and hotels for two weeks (20); 15 with `--no-hotels` |
| `/fare-check` | 15 |
| `/hotel-prices` | 10 |
| `/flight-deals` | 15 |
| `/fare-watch add` | 15 a check: about 450 a month daily, 65 weekly |
| `/fare-changes`, `/fare-watch list` and `remove` | 0 |
| Running it again the same day | 0, it reads the day's cache |

So the free plan covers, for example, ten month calendars with hotels, ten fare checks and a weekly watch on two trips.

1. Sign up at [app.hasdata.com](https://app.hasdata.com/sign-up) and copy your API key.
2. Put it in your shell, not in a file inside the repo: `export HASDATA_API_KEY="your-key"`.
3. Ask your agent: `/trip-dates <from> <to> --month <yyyy-mm>`.

## How it reads prices

- **The calendar** is Google Flights' lowest round-trip fare for each departure day with the same number of nights.
- **Hotels** are compared only where the same hotel shows a total in both weeks, taxes and fees included.
- **Google's verdict and history** are Google Flights' own, for the exact search.
- Prices are in US dollars, from Google US, as of the check. Fares change often.

Every rule: [`skills/trip-dates/references/method.md`](skills/trip-dates/references/method.md).

## What it doesn't do

- It doesn't book, hold or pay for anything, and it uses no airline or hotel account.
- It doesn't tell you to book now or to wait. It shows the prices and Google's own verdict.
- It doesn't keep anyone's personal data: no names, no reviews, no booking links.
- This version searches Google US in English, in US dollars.

## Data sources

All through [HasData](https://hasdata.com) APIs:

| API | What Travel Deals takes from it | Docs |
|---|---|---|
| [Google Flights API](https://hasdata.com/apis/google-flights-api) | fares by day, a trip's flights, price insights and history, deals | [flights](https://docs.hasdata.com/apis/google-travel/flights), [calendar](https://docs.hasdata.com/apis/google-travel/flights-calendar), [deals](https://docs.hasdata.com/apis/google-travel/flights-deals) |
| [Google Hotels API](https://hasdata.com/apis/google-hotels-api) | hotels with prices before and after taxes and fees | [docs](https://docs.hasdata.com/apis/google-travel/hotels) |
| [Website Change Monitoring](https://hasdata.com/monitoring) | scheduled fare checks and the feed of what changed | [docs](https://docs.hasdata.com/apis/monitoring/quickstart) |

HasData isn't affiliated with Google or any airline or hotel; it reads public pages.

## What it sends and stores

- Requests go only to `api.hasdata.com`: airports, dates, cities, the number of travellers, and your key in a header.
  No other APIs, no telemetry, no affiliate links.
- The key is read from `HASDATA_API_KEY`. It is never printed or written to disk.
- Local files live in `~/.travel-deals/` (set `TRAVEL_DEALS_HOME` to move them): a response cache by day (old days can
  be deleted any time) and the changes feed position (`state.json`). Delete the folder to start over.

## Requirements

Python 3.9 or newer, standard library only.

## License

MIT.

Built by [HasData](https://hasdata.com), a cloud platform for extracting public web data. More skills for your agent:
[HasData/price-research-skill](https://github.com/HasData/price-research-skill) (is that discount real?),
[HasData/seo-research-skill](https://github.com/HasData/seo-research-skill) (why that page outranks yours),
[HasData/ai-visibility-skill](https://github.com/HasData/ai-visibility-skill) (does ChatGPT name your brand?),
[HasData/trend-radar-skill](https://github.com/HasData/trend-radar-skill),
[hasdata.com/integrations/agent-skills](https://hasdata.com/integrations/agent-skills) and
[HasData/agent-skills](https://github.com/HasData/agent-skills).
