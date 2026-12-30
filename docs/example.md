# Example output

Every command run with `--demo` on the HasData responses recorded on December 24, 2026. A live run prints the same
with the number of requests and credits instead of "demo data".

## trip-dates

Every departure day of March 2027 from JFK to Lisbon, seven nights, with hotels for two weeks.

```
python3 trips.py dates --demo
```

### JFK → LIS · 7 nights · March 2027
Google Flights, round trip, 1 adult, prices in USD · checked Dec 24, 2026 · demo data, 0 credits

**Leave Mar 1: $547. Leave Mar 26: $775, 42% more for the same 7 nights.** The middle of the month: $667.

| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|
| **1: $547** | 2: $547 | 3: $586 | 4: $586 | 5: $687 | 6: $684 | 7: $687 |
| 8: $586 | 9: $586 | 10: $622 | 11: $622 | 12: $733 | 13: $737 | 14: $714 |
| 15: $667 | 16: $661 | 17: $586 | 18: $752 | 19: $737 | 20: $726 | 21: $709 |
| 22: $719 | 23: $586 | 24: $586 | 25: $749 | 26: $775 ▲ | 27: $746 | 28: $667 |
| 29: $661 | 30: $626 | 31: $622 |  |  |  |  |

**Hotels in Lisbon:** the same 4 hotels of 4 stars and up cost a median $977 for the Mar 1 week and $952 for the Mar 26 week, taxes and fees included.

| | Leave Mar 1 | Leave Mar 26 |
|---|---|---|
| Flight | $547 | $775 |
| Hotel (7 nights, the median of those 4) | $977 | $952 |
| **Trip** | **$1,524** | **$1,727** |

Prices are Google Flights' lowest round-trip fare for each departure day, as of the check; they change often. `fare` shows the flights behind a date.

## fare-check

The flights for March 1 to 8, Google's verdict and its price history.

```
python3 trips.py fare --demo
```

### JFK → LIS · Mar 1 to Mar 8
Google Flights, 1 adult, USD · checked Dec 24, 2026 · demo data, 0 credits

**Lowest fare $547; Google calls it typical (typical $510 to $900).**

Google's price history for this search, Oct 25 to Dec 24: lowest $546 on Dec 22, highest $628 on Oct 25, $547 on the last day; $546 to $587 in its last week.

| Price | Airlines | Stops | Time | Route |
|---|---|---|---|---|
| $547 | Royal Air Maroc | 1 | 10h 35m | JFK → CMN → LIS |
| $626 | Tap Air Portugal | 0 | 7h 00m | JFK → LIS |
| $691 | Aer Lingus | 1 | 12h 10m | JFK → DUB → LIS |
| $713 | Delta | 0 | 6h 45m | JFK → LIS |

The price is for the whole round trip, as Google Flights shows it; the flights listed are the way out.
Nothing is booked. Fares change often; open Google Flights to book.

## hotel-prices

Hotels of 4 stars and up in Lisbon for March 1 to 8.

```
python3 trips.py hotels --stars 4 --demo
```

### Hotels in Lisbon · Mar 1 to Mar 8, 7 nights
Google Hotels, 1 adult, USD · checked Dec 24, 2026 · demo data, 0 credits

**Taxes and fees add a median 3% to the price before them** (1% to 13% across 6 places). The middle total for 7 nights: $976.

| Place | Stars | Rating | A night before taxes | A night with taxes and fees | Total |
|---|---|---|---|---|---|
| Radisson Blu Hotel, Lisbon | 4 | 4.1 (4,975) | $93 | $95 | $667 |
| Holiday Inn Lisbon - Continental by IHG | 4 | 4.1 (3,408) | $95 | $98 | $685 |
| Lumen Hotel & The Lisbon Light Show | 4 | 4.6 (1,461) | $96 | $108 | $756 |
| Lisbon Marriott Hotel | 4 | 4.4 (6,473) | $167 | $171 | $1,197 |
| Brown's / Avenue Hotel | 5 | 4.6 (296) | $162 | $176 | $1,233 |
| InterContinental Lisbon | 5 | 4.6 (3,031) | $184 | $186 | $1,305 |

Prices are Google Hotels' lowest offer for each place, for the whole stay. Nothing is booked.

## hotel-prices

4-star hotels in Lisbon for March 26 to April 2.

```
python3 trips.py hotels Lisbon 2027-03-26 2027-04-02 --stars 4 --demo
```

### Hotels in Lisbon · Mar 26 to Apr 2, 7 nights
Google Hotels, 1 adult, USD · checked Dec 24, 2026 · demo data, 0 credits

**Taxes and fees add a median 2% to the price before them** (1% to 10% across 7 places). The middle total for 7 nights: $1,015.

| Place | Stars | Rating | A night before taxes | A night with taxes and fees | Total |
|---|---|---|---|---|---|
| Radisson Blu Hotel, Lisbon | 4 | 4.1 (4,975) | $94 | $96 | $673 |
| Hills Hotel Lisboa | 4 | 4.1 (377) | $105 | $108 | $755 |
| Lumen Hotel & The Lisbon Light Show | 4 | 4.6 (1,461) | $103 | $113 | $793 |
| Dom Pedro Lisboa Hotel, a member of Rad… | 5 | 4.5 (2,946) | $143 | $145 | $1,015 |
| Lisbon Marriott Hotel | 4 | 4.4 (6,473) | $155 | $159 | $1,111 |
| Brown's / Avenue Hotel | 5 | 4.6 (296) | $198 | $214 | $1,497 |
| Hyatt Regency Lisbon | 5 | 4.4 (1,141) | $216 | $235 | $1,643 |

Prices are Google Hotels' lowest offer for each place, for the whole stay. Nothing is booked.

## flight-deals

Deals to Europe from JFK, the four deepest cuts.

```
python3 trips.py deals --rows 4 --demo
```

### Flight deals from JFK · Europe
Google Flights deals, round trip, USD · checked Dec 24, 2026 · demo data, 0 credits

**51 of 86 destinations are under their typical price. The deepest cut: Split, $693, 23% under its typical $901.** Google flags 4 of them as deals.

| Destination | Price | Typical | Under typical | Dates | Stops | Airline |
|---|---|---|---|---|---|---|
| Split, Croatia | $693 | $901 | 23% | May 16 to May 22 | 1 | Scandinavian Airlines |
| Prague, Czechia | $520 | $674 | 23% | Jan 21 to Jan 30 | 1 | Condor |
| Vienna, Austria | $550 | $712 | 23% | Jan 21 to Jan 28 | 1 | Condor |
| Bilbao, Spain | $596 | $745 | 20% | Jan 31 to Feb 8 | 1 | Royal Air Maroc |

"Typical" is Google's typical price for that trip; "under typical" is measured against it. Nothing is booked.

## fare-watch

The plan for a daily watch; nothing is created.

```
python3 trips.py watch add JFK LIS 2027-03-01 2027-03-08 --demo
```

### Fare watch · JFK → LIS · Mar 1 to Mar 8

One HasData Monitor on Google Flights, every 24h: 15 credits a check, about 450 a month. It records the lowest fare and Google's price level; the first check runs right away as a baseline.

Nothing created yet. The request it would send:

```json
{"name": "travel-deals · JFK LIS 2027-03-01 2027-03-08", "endpoint": "google_flights", "resources": [{"params": {"departureId": "JFK", "arrivalId": "LIS", "outboundDate": "2027-03-01", "type": "roundTrip", "adults": 1, "gl": "us", "hl": "en", "currency": "USD", "returnDate": "2027-03-08"}}], "fields": [{"path": "priceInsights.lowestPrice"}, {"path": "priceInsights.priceLevel"}], "schedule": {"preset": "24h"}}
```

The demo creates nothing.

## fare-watch

A recorded watch.

```
python3 trips.py watch list --demo
```

### Fare watches

- travel-deals · JFK LIS 2027-03-01 2027-03-08 · every 24h · active · id 8aef0a4c-d439-42d5-8698-082fa811300c

## fare-changes

Its feed: the baseline check, no change yet.

```
python3 trips.py changes --demo
```

### Fare changes (everything recent)

No fare changes since the last look. The first check of each watch is a baseline, not a change.

Reading the feed is free; credits are spent only by the scheduled checks.
