# How Travel Deals reads prices

Everything below is what `scripts/trips.py` does; every line of its output comes from these rules.

## Requests

| What | HasData API | Credits |
|---|---|---|
| A month of departure days | Google Flights Calendar, `/scrape/google/flights-calendar` (`departureId`, `arrivalId`, `outboundDate` as a window, `tripLength`, `adults`, `currency=USD`) | 15 |
| One trip's flights and Google's price insights | Google Flights, `/scrape/google/flights` (`departureId`, `arrivalId`, `outboundDate`, `returnDate`, `type`, `adults`) | 15 |
| Hotels for dates | Google Hotels, `/scrape/google/hotels` (`q="<city> hotels"`, `checkInDate`, `checkOutDate`, `adults`) | 10 |
| Destinations on sale | Google Flights Deals, `/scrape/google/flights-deals` (`q`, `departureId`) | 15 |
| Fare watches | Monitors: `POST /monitors` (endpoint `google_flights`, fields `priceInsights.lowestPrice` and `priceInsights.priceLevel`), `GET /monitors`, `GET /monitors/changes`, `DELETE /monitors/{id}` | 15 a check; the rest free |

All searches use Google US in English and prices in US dollars. Requests go one at a time; a `429` waits and retries.
Responses are cached by day in `~/.travel-deals/cache/<date>/`; old days can be deleted any time. The cache keeps prices, dates, airports, airlines,
flight numbers, durations, hotel names, classes and ratings; no booking links, tokens or pictures.

## Places

Airport codes go to Google Flights as given (`JFK`, or `JFK,EWR` for several). 55 big cities are known by name
(`CITIES` in the engine) with their airports and the name used for hotels. The month calendar takes one airport a side:
asked for New York's three airports at once it returned an error when we tried, so a city's first airport is used there.

## The month (`dates`)

- The calendar asks for every departure day of the month (from tomorrow when the month has started, and up to 330 days
  ahead) with the same trip length, and gets Google Flights' lowest round-trip fare for each.
- **Cheapest** and **priciest** are the lowest and highest of those fares, the earlier day on a tie; "the middle" is
  their median. The percent compares the priciest with the cheapest.
- **Hotels**: Google Hotels is searched for the destination city for the cheapest week and for the priciest week. A
  hotel is compared when both searches list it by the same name with a total price, and it is a hotel (not a rental);
  when three or more of those have 4 stars or more, only those are used. The table shows the median of their totals for
  each week, taxes and fees included, rounded to the dollar, and adds it to the fare.

## One trip (`fare`)

- The itineraries Google Flights returns (best, other or all flights), cheapest first: price, airlines, stops (legs
  minus one) and total time. For a round trip the price is for the whole trip and the legs are the way out.
- **Price insights** are Google's: the lowest price, its level (low, typical, high) and the typical range.
- **Price history** is Google's record of this search's lowest fare by day, usually the last two months. The output
  names its lowest and highest days, the last day, and the range of its last seven days.

## Hotels (`hotels`)

Each place's lowest offer for the stay as Google Hotels shows it: per night before taxes and fees, per night with them,
and the total. "Taxes and fees add" is the total with them divided by the total before them, minus one: the median and
the range across the places that show both.

## Deals (`deals`)

Google Flights' deals from the airport for the words given (`--to`). Each has a price and Google's typical price for
that trip; "under typical" is 1 minus the price divided by the typical price, measured for every deal (Google's own
`discountPercent` is set only on the ones it flags, and the line on top counts those too). Only deals under their
typical price are listed, deepest first, to a tenth of a percent; when there are none, the cheapest are.

## Watches (`watch`, `changes`)

A watch is a HasData Monitor on one Google Flights search. Its first check is a baseline. The Monitors API compares each
check with the one before and reports the fields that changed; `changes` shows fare moves with the percent and level
changes with the date. `~/.travel-deals/state.json` keeps the position in the feed.

## Demo

`--demo` reads `demo/responses/`, the trimmed responses of a live run on December 24, 2026:

```
python3 trips.py dates --demo      # JFK to Lisbon, March 2027, 7 nights, with hotels
python3 trips.py fare --demo       # JFK to LIS, March 1 to 8
python3 trips.py hotels --demo     # Lisbon, March 1 to 8 (also March 26 to April 2)
python3 trips.py deals --demo      # from JFK to Europe
python3 trips.py watch list --demo # a recorded watch on JFK to LIS, March 1 to 8
python3 trips.py changes --demo    # its feed: the baseline, no change yet
```

`demo/meta.json` fills in the arguments; `tools/make_demo.py` rebuilds the demo from a recorded run.
