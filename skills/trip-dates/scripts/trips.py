#!/usr/bin/env python3
"""Travel Deals: which days of a month make a trip cheapest, what Google says about a fare and how it moved, what a
hotel costs with taxes and fees, which destinations are on sale, and fare watches, through HasData APIs.
Nothing is booked or paid for.

Python 3.9+, standard library only. Reads the key from HASDATA_API_KEY and never prints or stores it.

    python trips.py dates "New York" Lisbon --month 2027-03 --nights 7
    python trips.py fare JFK LIS 2027-03-01 2027-03-08
    python trips.py hotels Lisbon 2027-03-01 2027-03-08
    python trips.py deals JFK --to Europe
    python trips.py watch add JFK LIS 2027-03-01 2027-03-08 --yes
    python trips.py changes

Add --demo to run on recorded responses without a key, --json for machine-readable output.
"""
from __future__ import annotations

import argparse
import calendar
import hashlib
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

VERSION = "0.1.0"
API = "https://api.hasdata.com"
HERE = Path(__file__).resolve().parent
DEMO_DIR = HERE.parent / "demo"
HOME = Path(os.environ.get("TRAVEL_DEALS_HOME") or (Path.home() / ".travel-deals"))
NOW = datetime.now(timezone.utc)
MONITOR_PREFIX = "travel-deals"

CREDITS = {"calendar": 15, "flights": 15, "hotels": 10, "deals": 15}
PATHS = {"calendar": "/scrape/google/flights-calendar", "flights": "/scrape/google/flights", "hotels": "/scrape/google/hotels",
         "deals": "/scrape/google/flights-deals"}
# a city's airports, so "New York" works where Google Flights wants codes; anything else is passed as given
CITIES = {
    "new york": ("JFK,EWR,LGA", "New York"), "nyc": ("JFK,EWR,LGA", "New York"), "london": ("LHR,LGW,STN,LTN,LCY", "London"),
    "paris": ("CDG,ORY", "Paris"), "los angeles": ("LAX", "Los Angeles"), "la": ("LAX", "Los Angeles"),
    "chicago": ("ORD,MDW", "Chicago"), "san francisco": ("SFO", "San Francisco"), "miami": ("MIA", "Miami"),
    "boston": ("BOS", "Boston"), "washington": ("IAD,DCA,BWI", "Washington"), "seattle": ("SEA", "Seattle"),
    "atlanta": ("ATL", "Atlanta"), "dallas": ("DFW,DAL", "Dallas"), "houston": ("IAH,HOU", "Houston"), "denver": ("DEN", "Denver"),
    "las vegas": ("LAS", "Las Vegas"), "orlando": ("MCO", "Orlando"), "toronto": ("YYZ", "Toronto"), "montreal": ("YUL", "Montreal"),
    "vancouver": ("YVR", "Vancouver"), "mexico city": ("MEX", "Mexico City"), "cancun": ("CUN", "Cancun"),
    "lisbon": ("LIS", "Lisbon"), "porto": ("OPO", "Porto"), "madrid": ("MAD", "Madrid"), "barcelona": ("BCN", "Barcelona"),
    "rome": ("FCO,CIA", "Rome"), "milan": ("MXP,LIN,BGY", "Milan"), "venice": ("VCE", "Venice"), "florence": ("FLR", "Florence"),
    "amsterdam": ("AMS", "Amsterdam"), "berlin": ("BER", "Berlin"), "munich": ("MUC", "Munich"), "frankfurt": ("FRA", "Frankfurt"),
    "vienna": ("VIE", "Vienna"), "prague": ("PRG", "Prague"), "budapest": ("BUD", "Budapest"), "athens": ("ATH", "Athens"),
    "istanbul": ("IST,SAW", "Istanbul"), "dublin": ("DUB", "Dublin"), "edinburgh": ("EDI", "Edinburgh"), "zurich": ("ZRH", "Zurich"),
    "copenhagen": ("CPH", "Copenhagen"), "stockholm": ("ARN", "Stockholm"), "oslo": ("OSL", "Oslo"), "reykjavik": ("KEF", "Reykjavik"),
    "dubai": ("DXB", "Dubai"), "tokyo": ("HND,NRT", "Tokyo"), "seoul": ("ICN,GMP", "Seoul"), "bangkok": ("BKK,DMK", "Bangkok"),
    "singapore": ("SIN", "Singapore"), "hong kong": ("HKG", "Hong Kong"), "bali": ("DPS", "Bali"), "sydney": ("SYD", "Sydney"),
    "honolulu": ("HNL", "Honolulu"), "san juan": ("SJU", "San Juan"),
}
CODE_CITY = {v[0].split(",")[0]: v[1] for v in CITIES.values()}


class TripError(Exception):
    pass


# --------------------------------------------------------------------------- storage

def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def sig_file(kind: str, params: dict) -> str:
    sig = kind + "?" + urllib.parse.urlencode(sorted((k, str(v)) for k, v in params.items()))
    return f"{kind}-{hashlib.sha1(sig.encode()).hexdigest()[:12]}.json"


def today() -> str:
    return NOW.strftime("%Y-%m-%d")


def pick_keys(d, keys):
    return {k: d[k] for k in keys if isinstance(d, dict) and k in d and d[k] is not None}


# --------------------------------------------------------------------------- HTTP

def trim(kind: str, d: dict) -> dict:
    """Only the fields the engine reads: prices, dates, airlines, durations, hotel names, classes and ratings. No booking
    links, tokens, thumbnails or reviews."""
    d = d or {}
    if kind == "calendar":
        return {"calendar": [pick_keys(x, ["outboundDate", "returnDate", "price"]) for x in d.get("calendar") or []]}
    if kind == "flights":
        its = []
        for x in (d.get("bestFlights") or []) + (d.get("otherFlights") or []) + (d.get("allFlights") or []):
            legs = [{"from": (l.get("departureAirport") or {}).get("id"), "to": (l.get("arrivalAirport") or {}).get("id"),
                     "dep": (l.get("departureAirport") or {}).get("time"), "airline": l.get("airline"), "flight": l.get("flightNumber")}
                    for l in x.get("flights") or []]
            its.append({"price": x.get("price"), "duration": x.get("totalDuration"), "legs": legs, "stops": max(0, len(legs) - 1),
                        "best": x in (d.get("bestFlights") or [])})
        pi = d.get("priceInsights") or {}
        return {"itineraries": its, "priceInsights": pick_keys(pi, ["lowestPrice", "typicalPriceRange", "priceLevel", "priceHistory"])}
    if kind == "hotels":
        out = []
        for p in d.get("properties") or []:
            r, t = p.get("ratePerNight") or {}, p.get("totalRate") or {}
            out.append({"name": p.get("name"), "type": p.get("type"), "stars": p.get("extractedHotelClass"),
                        "rating": p.get("overallRating"), "reviews": p.get("reviews"),
                        "night": r.get("extractedLowest"), "night_before": r.get("extractedBeforeTaxesFees"),
                        "total": t.get("extractedLowest"), "total_before": t.get("extractedBeforeTaxesFees")})
        return {"properties": out}
    if kind == "deals":
        return {"deals": [{"city": (x.get("destination") or {}).get("city"), "country": (x.get("destination") or {}).get("country"),
                           "airport": x.get("arrivalAirport"), "price": (x.get("price") or {}).get("value"),
                           "typical": (x.get("typicalPrice") or {}).get("value"), "discount": x.get("discountPercent"),
                           "out": x.get("outboundDate"), "back": x.get("returnDate"), "days": x.get("tripLengthDays"),
                           "stops": x.get("stops"), "airline": x.get("airline")}
                          for x in d.get("flightDeals") or []]}
    return d


class Client:
    """One request at a time, cached for the day."""

    def __init__(self, demo: bool = False):
        self.demo = demo
        self.key = os.environ.get("HASDATA_API_KEY", "").strip()
        self.calls, self.credits, self.cached = 0, 0, 0

    def need_key(self):
        if not self.demo and not self.key:
            raise TripError("HASDATA_API_KEY is not set.\n"
                            "Get a key at https://app.hasdata.com/sign-up (the free plan gives 1,000 credits a month, no card),\n"
                            "then: export HASDATA_API_KEY=\"your-key\"\nOr try the recorded demo first: add --demo.")

    def get(self, kind: str, params: dict):
        params = {k: v for k, v in params.items() if v not in (None, "", False)}
        name = sig_file(kind, params)
        if self.demo:
            data = load_json(DEMO_DIR / "responses" / name, None)
            if data is None:
                return None, "not in the demo recording; set HASDATA_API_KEY to fetch it live"
            self.cached += 1
            return data, None
        path = HOME / "cache" / today() / name
        data = load_json(path, None)
        if data is not None:
            self.cached += 1
            return data, None
        self.need_key()
        data, err = self.request("GET", PATHS[kind], params)
        if err is None and isinstance(data, dict) and data.get("error"):
            return None, re.sub(r"\s+", " ", str(data["error"]))[:200]
        if err is None:
            self.calls += 1
            self.credits += CREDITS[kind]
            data = trim(kind, data)
            save_json(path, data)
        return data, err

    def monitors(self, method: str, path: str, params: dict | None = None, body: dict | None = None):
        if self.demo:
            if method != "GET":
                return None, "demo mode: nothing is created or changed"
            return load_json(DEMO_DIR / "monitors" / (path.strip("/").replace("/", "-") + ".json"), None), None
        self.need_key()
        return self.request(method, path, params, body)

    def request(self, method, path, params=None, body=None):
        url = API + path + ("?" + urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v not in (None, "")})
                            if params else "")
        data = json.dumps(body).encode() if body is not None else None
        headers = {"x-api-key": self.key, "Content-Type": "application/json", "User-Agent": f"travel-deals-skill/{VERSION}"}
        last = ""
        for attempt in range(4):
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    raw = r.read()
                    return (json.loads(raw) if raw else {}), None
            except urllib.error.HTTPError as e:
                detail = re.sub(r"\s+", " ", e.read()[:200].decode("utf-8", "replace"))
                if e.code == 401:
                    return None, "HTTP 401: the API key was rejected"
                last = f"HTTP {e.code}: {detail}"
                if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                    time.sleep(5 * (attempt + 1))
                    continue
                return None, last
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                last = f"network error: {getattr(e, 'reason', e)}"
                if attempt < 3:
                    time.sleep(4)
                    continue
        return None, last


# --------------------------------------------------------------------------- places and dates

def place(s: str) -> tuple:
    """(airport codes for Google Flights, a city name for hotels or None)."""
    k = (s or "").strip()
    hit = CITIES.get(k.lower())
    if hit:
        return hit
    codes = k.upper().replace(" ", "")
    if re.fullmatch(r"[A-Z]{3}(,[A-Z]{3})*", codes):
        return codes, CODE_CITY.get(codes.split(",")[0])
    raise TripError(f"\"{s}\" is neither an airport code (like LIS or JFK,EWR) nor a city this tool knows. "
                    "Pass the airport codes.")


def a_date(s: str) -> date:
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise TripError(f"\"{s}\" is not a date like 2027-03-01.")


def month_window(month: str) -> tuple:
    try:
        y, m = (int(x) for x in month.split("-"))
        first = date(y, m, 1)
    except (ValueError, AttributeError):
        raise TripError(f"\"{month}\" is not a month like 2027-03.")
    last = date(y, m, calendar.monthrange(y, m)[1])
    start = max(first, NOW.date() + timedelta(days=1))
    if start > last:
        raise TripError(f"{month} is in the past.")
    limit = NOW.date() + timedelta(days=330)
    if start > limit:
        raise TripError("Google Flights prices go up to 330 days ahead; pick an earlier month.")
    return start, min(last, limit)


def money(v) -> str:
    return "—" if v is None else f"${v:,.0f}"


def day_label(d: str | None) -> str:
    if not d:
        return "—"
    x = a_date(d[:10])
    return f"{x:%b} {x.day}"


def weekday(d: str) -> str:
    return a_date(d[:10]).strftime("%a")


# --------------------------------------------------------------------------- hotels

def hotels(client, city: str, cin: str, cout: str, adults: int):
    data, err = client.get("hotels", {"q": f"{city} hotels", "checkInDate": cin, "checkOutDate": cout, "gl": "us", "hl": "en",
                                      "currency": "USD", "adults": adults})
    if err:
        raise TripError(f"Google Hotels for {city}: {err}")
    return [p for p in (data or {}).get("properties") or [] if p.get("name")]


def fee_share(p: dict):
    if p.get("total") and p.get("total_before"):
        return p["total"] / p["total_before"] - 1
    return None


def same_hotels(a: list, b: list) -> list:
    """[(name, stars, total in a, total in b)] for hotels both searches list with a total."""
    bb = {x["name"].lower(): x for x in b if x.get("total")}
    return [(x["name"], x.get("stars"), x["total"], bb[x["name"].lower()]["total"]) for x in a
            if x.get("total") and x["name"].lower() in bb and x.get("type") == "hotel"]


# --------------------------------------------------------------------------- commands

def cmd_dates(args, client):
    org, _ = place(args.origin)
    dst, city = place(args.destination)
    org, dst = org.split(",")[0], dst.split(",")[0]        # the calendar takes one airport a side: a city's main one
    city = args.city or city
    start, last = month_window(args.month)
    data, err = client.get("calendar", {"departureId": org, "arrivalId": dst, "outboundDate": f"{start},{last}",
                                        "tripLength": args.nights, "adults": args.adults, "gl": "us", "hl": "en", "currency": "USD"})
    if err:
        raise TripError(f"Google Flights calendar: {err}")
    cal = sorted((x for x in data.get("calendar") or [] if x.get("price")), key=lambda x: x["outboundDate"])
    if not cal:
        raise TripError("Google Flights shows no prices for this route and month.")
    for x in cal:
        if not x.get("returnDate"):
            x["returnDate"] = (a_date(x["outboundDate"]) + timedelta(days=args.nights)).isoformat()
    lo = min(cal, key=lambda x: (x["price"], x["outboundDate"]))
    hi = max(cal, key=lambda x: (x["price"], -a_date(x["outboundDate"]).toordinal()))       # the earlier day on a tie
    med = statistics.median(x["price"] for x in cal)
    stay = {}
    if city and not args.no_hotels:
        for tag, x in (("cheap", lo), ("dear", hi)):
            try:
                stay[tag] = hotels(client, city, x["outboundDate"], x["returnDate"], args.adults)
            except TripError as e:
                stay[tag + "_error"] = str(e)
    pair = same_hotels(stay.get("cheap") or [], stay.get("dear") or []) if "cheap" in stay and "dear" in stay else []
    four = [p for p in pair if (p[1] or 0) >= 4]
    use = four if len(four) >= 3 else pair
    whole = lambda v: int(v + 0.5)                                   # whole dollars, so the trip adds up as shown
    hotel_lo = whole(statistics.median(p[2] for p in use)) if use else None
    hotel_hi = whole(statistics.median(p[3] for p in use)) if use else None
    rep = {"from": org, "to": dst, "city": city, "month": args.month, "nights": args.nights, "adults": args.adults,
           "calendar": cal, "cheapest": lo, "priciest": hi, "median": med,
           "hotels": {"compared": len(use), "four_star": use is four and bool(four), "cheap_week": hotel_lo, "dear_week": hotel_hi,
                      "pairs": [{"name": n, "stars": s, "cheap_week": a, "dear_week": b} for n, s, a, b in use]}}
    if args.json:
        return json_out(client, rep)
    L = demo_note(client) + [f"# {org} → {dst} · {args.nights} nights · {month_name(args.month)}",
                             f"Google Flights, round trip, {args.adults} adult{'s' if args.adults > 1 else ''}, prices in USD · "
                             f"checked {fmt_date(NOW)} · {cost_line(client)}", ""]
    more = (hi["price"] / lo["price"] - 1) * 100
    L.append(f"**Leave {day_label(lo['outboundDate'])}: {money(lo['price'])}. Leave {day_label(hi['outboundDate'])}: "
             f"{money(hi['price'])}, {more:.0f}% more for the same {args.nights} nights.** The middle of the month: {money(med)}.")
    L += ["", calendar_table(cal, lo, hi), ""]
    if use:
        kind = "hotels of 4 stars and up" if use is four else "hotels"
        L.append(f"**Hotels in {city}:** the same {len(use)} {kind} cost a median {money(hotel_lo)} for the "
                 f"{day_label(lo['outboundDate'])} week and {money(hotel_hi)} for the {day_label(hi['outboundDate'])} week, "
                 f"taxes and fees included.")
        L += ["", "| | Leave " + day_label(lo["outboundDate"]) + " | Leave " + day_label(hi["outboundDate"]) + " |", "|---|---|---|",
              f"| Flight | {money(lo['price'])} | {money(hi['price'])} |",
              f"| Hotel ({args.nights} nights, the median of those {len(use)}) | {money(hotel_lo)} | {money(hotel_hi)} |",
              f"| **Trip** | **{money(lo['price'] + hotel_lo)}** | **{money(hi['price'] + hotel_hi)}** |"]
    elif city and not args.no_hotels:
        L.append(f"Hotels in {city}: no hotel showed a price in both weeks" + (f" ({stay.get('cheap_error') or stay.get('dear_error')})"
                                                                              if stay.get("cheap_error") or stay.get("dear_error") else "") + ".")
    elif not city:
        L.append("Add `--city <name>` to compare hotels for the cheapest and the priciest week.")
    L += ["", "Prices are Google Flights' lowest round-trip fare for each departure day, as of the check; they change often. "
              "`fare` shows the flights behind a date."]
    return "\n".join(L)


def month_name(m: str) -> str:
    y, mm = m.split("-")
    return f"{calendar.month_name[int(mm)]} {y}"


def calendar_table(cal: list, lo: dict, hi: dict) -> str:
    """A month as weeks, Monday first, each day its fare; the cheapest in bold, the priciest marked."""
    days = {x["outboundDate"]: x["price"] for x in cal}
    first = a_date(cal[0]["outboundDate"])
    start = first - timedelta(days=first.weekday())
    end = a_date(cal[-1]["outboundDate"])
    rows = ["| Mon | Tue | Wed | Thu | Fri | Sat | Sun |", "|---|---|---|---|---|---|---|"]
    d = start
    while d <= end:
        cells = []
        for i in range(7):
            x = d + timedelta(days=i)
            k = x.isoformat()
            if k in days:
                v = f"{x.day}: {money(days[k])}"
                if k == lo["outboundDate"]:
                    v = f"**{v}**"
                elif k == hi["outboundDate"]:
                    v += " ▲"
                cells.append(v)
            else:
                cells.append("")
        rows.append("| " + " | ".join(cells) + " |")
        d += timedelta(days=7)
    return "\n".join(rows)


def cmd_fare(args, client):
    org, _ = place(args.origin)
    dst, _ = place(args.destination)
    out = a_date(args.out)
    back = a_date(args.back) if args.back else None
    if back and back <= out:
        raise TripError("the return date must come after the departure date.")
    data, err = client.get("flights", {"departureId": org, "arrivalId": dst, "outboundDate": out.isoformat(),
                                       "returnDate": back.isoformat() if back else None, "type": "roundTrip" if back else "oneWay",
                                       "adults": args.adults, "gl": "us", "hl": "en", "currency": "USD"})
    if err:
        raise TripError(f"Google Flights: {err}")
    its = sorted((x for x in data.get("itineraries") or [] if x.get("price")), key=lambda x: x["price"])
    pi = data.get("priceInsights") or {}
    hist = [(datetime.fromtimestamp(t / 1000 if t > 1e11 else t, timezone.utc).date().isoformat(), p) for t, p in pi.get("priceHistory") or []
            if isinstance(t, (int, float)) and p]
    rep = {"from": org, "to": dst, "out": out.isoformat(), "back": back.isoformat() if back else None, "itineraries": its,
           "insights": {k: v for k, v in pi.items() if k != "priceHistory"}, "history": hist}
    if args.json:
        return json_out(client, rep)
    L = demo_note(client) + [f"# {org} → {dst} · {day_label(out.isoformat())}" + (f" to {day_label(back.isoformat())}" if back else ", one way"),
                             f"Google Flights, {args.adults} adult{'s' if args.adults > 1 else ''}, USD · checked {fmt_date(NOW)} · "
                             f"{cost_line(client)}", ""]
    lowest = pi.get("lowestPrice") or (its[0]["price"] if its else None)
    head = f"**Lowest fare {money(lowest)}"
    if pi.get("priceLevel"):
        head += f"; Google calls it {pi['priceLevel']}"
    if pi.get("typicalPriceRange"):
        r = pi["typicalPriceRange"]
        head += f" (typical {money(r[0])} to {money(r[1])})"
    head += ".**"
    L.append(head)
    if hist:
        lo = min(hist, key=lambda x: (x[1], x[0]))
        hi = max(hist, key=lambda x: (x[1], -a_date(x[0]).toordinal()))     # the earlier day on a tie
        week = [p for d, p in hist if d >= (a_date(hist[-1][0]) - timedelta(days=6)).isoformat()]
        L += ["", f"Google's price history for this search, {day_label(hist[0][0])} to {day_label(hist[-1][0])}: lowest {money(lo[1])} on "
                  f"{day_label(lo[0])}, highest {money(hi[1])} on {day_label(hi[0])}, {money(hist[-1][1])} on the last day"
              + (f"; {money(min(week))} to {money(max(week))} in its last week." if len(week) > 1 else ".")]
    if its:
        L += ["", "| Price | Airlines | Stops | Time | Route |", "|---|---|---|---|---|"]
        for x in its[: args.rows]:
            al = ", ".join(dict.fromkeys(l.get("airline") or "" for l in x["legs"]))
            route = " → ".join([x["legs"][0]["from"]] + [l["to"] for l in x["legs"]]) if x["legs"] else ""
            dur = f"{x['duration'] // 60}h {x['duration'] % 60:02d}m" if x.get("duration") else "—"
            L.append(f"| {money(x['price'])} | {cut(al, 40)} | {x['stops']} | {dur} | {route} |")
    L += [""] + (["The price is for the whole round trip, as Google Flights shows it; the flights listed are the way out."] if back else []) \
        + ["Nothing is booked. Fares change often; open Google Flights to book."]
    return "\n".join(L)


def cmd_hotels(args, client):
    city = args.city
    cin, cout = a_date(args.checkin), a_date(args.checkout)
    if cout <= cin:
        raise TripError("check-out must come after check-in.")
    props = hotels(client, city, cin.isoformat(), cout.isoformat(), args.adults)
    if args.stars:
        props = [p for p in props if (p.get("stars") or 0) >= args.stars]
    nights = (cout - cin).days
    fees = [fee_share(p) for p in props if fee_share(p) is not None]
    rep = {"city": city, "checkin": cin.isoformat(), "checkout": cout.isoformat(), "nights": nights, "properties": props,
           "fees_median": statistics.median(fees) if fees else None}
    if args.json:
        return json_out(client, rep)
    L = demo_note(client) + [f"# Hotels in {city} · {day_label(cin.isoformat())} to {day_label(cout.isoformat())}, {nights} nights",
                             f"Google Hotels, {args.adults} adult{'s' if args.adults > 1 else ''}, USD · checked {fmt_date(NOW)} · "
                             f"{cost_line(client)}", ""]
    if not props:
        return "\n".join(L + ["No hotels with prices for these dates."])
    totals = [p["total"] for p in props if p.get("total")]
    if fees:
        L.append(f"**Taxes and fees add a median {statistics.median(fees) * 100:.0f}% to the price before them** "
                 f"({min(fees) * 100:.0f}% to {max(fees) * 100:.0f}% across {len(fees)} places). "
                 f"The middle total for {nights} nights: {money(statistics.median(totals))}.")
    L += ["", "| Place | Stars | Rating | A night before taxes | A night with taxes and fees | Total |", "|---|---|---|---|---|---|"]
    for p in sorted(props, key=lambda p: p.get("total") or 1e9)[: args.rows]:
        rt = f"{p['rating']:.1f} ({p['reviews']:,})" if p.get("rating") and p.get("reviews") else (f"{p['rating']:.1f}" if p.get("rating") else "—")
        L.append(f"| {cut(p['name'], 40)} | {p.get('stars') or '—'} | {rt} | {money(p.get('night_before'))} | {money(p.get('night'))} | "
                 f"{money(p.get('total'))} |")
    L += ["", "Prices are Google Hotels' lowest offer for each place, for the whole stay. Nothing is booked."]
    return "\n".join(L)


def cmd_deals(args, client):
    org, _ = place(args.origin)
    data, err = client.get("deals", {"q": args.to, "departureId": org.split(",")[0], "gl": "us", "hl": "en", "currency": "USD"})
    if err:
        raise TripError(f"Google Flights deals: {err}")
    ds = [x for x in data.get("deals") or [] if x.get("price")]
    for x in ds:                                      # Google flags only some deals; the cut is measured for every one
        x["cut"] = round((1 - x["price"] / x["typical"]) * 100, 1) if x.get("typical") else None
    ds.sort(key=lambda x: (-(x["cut"] if x["cut"] is not None else -1e9), x["price"]))
    if args.json:
        return json_out(client, {"from": org, "to": args.to, "deals": ds})
    L = demo_note(client) + [f"# Flight deals from {org.split(',')[0]} · {args.to}",
                             f"Google Flights deals, round trip, USD · checked {fmt_date(NOW)} · {cost_line(client)}", ""]
    if not ds:
        return "\n".join(L + ["No deals for this search."])
    under = [x for x in ds if (x["cut"] or 0) > 0]
    flagged = sum(1 for x in ds if (x.get("discount") or 0) > 0)
    top = under[0] if under else ds[0]
    if under:
        L.append(f"**{len(under)} of {len(ds)} destination{'s are' if len(ds) != 1 else ' is'} under their typical price. The deepest "
                 f"cut: {top['city']}, {money(top['price'])}, {top['cut']:.0f}% under its typical {money(top.get('typical'))}.** "
                 f"Google flags {flagged} of them as deals.")
    else:
        L.append(f"**{len(ds)} destination{'s' if len(ds) != 1 else ''}, none under its typical price today.** "
                 f"The cheapest: {min(ds, key=lambda x: x['price'])['city']}.")
    shown = under or sorted(ds, key=lambda x: x["price"])
    L += ["", "| Destination | Price | Typical | Under typical | Dates | Stops | Airline |", "|---|---|---|---|---|---|---|"]
    for x in shown[: args.rows]:
        place_ = x["city"] + (f", {x['country']}" if x.get("country") else "")
        under_ = f"{x['cut']:.0f}%" if (x["cut"] or 0) > 0 else "—"
        L.append(f"| {cut(place_, 40)} | {money(x['price'])} | {money(x.get('typical'))} | {under_} | "
                 f"{day_label(x.get('out'))} to {day_label(x.get('back'))} | {x.get('stops') if x.get('stops') is not None else '—'} | "
                 f"{cut(x.get('airline') or '', 24)} |")
    L += ["", "\"Typical\" is Google's typical price for that trip; \"under typical\" is measured against it. Nothing is booked."]
    return "\n".join(L)


def our_monitors(client):
    data, err = client.monitors("GET", "/monitors", params={"q": MONITOR_PREFIX, "perPage": 100})
    if err:
        raise TripError(f"Could not list monitors: {err}")
    return [m for m in (data or {}).get("data") or [] if (m.get("name") or "").startswith(MONITOR_PREFIX)]


def cmd_watch(args, client):
    if args.action == "add":
        if not (args.origin and args.destination and args.out):
            raise TripError("watch add takes the route and dates: watch add JFK LIS 2027-03-01 2027-03-08")
        org, _ = place(args.origin)
        dst, _ = place(args.destination)
        out_d = a_date(args.out)
        back_d = a_date(args.back) if args.back else None
        if back_d and back_d <= out_d:
            raise TripError("the return date must come after the departure date.")
        if out_d <= NOW.date() or (out_d - NOW.date()).days > 330:
            raise TripError("the departure must be between tomorrow and 330 days ahead.")
        out, back = out_d.isoformat(), (back_d.isoformat() if back_d else None)
        params = {"departureId": org, "arrivalId": dst, "outboundDate": out, "type": "roundTrip" if back else "oneWay",
                  "adults": args.adults, "gl": "us", "hl": "en", "currency": "USD"}
        if back:
            params["returnDate"] = back
        body = {"name": f"{MONITOR_PREFIX} · {org} {dst} {out}" + (f" {back}" if back else ""), "endpoint": "google_flights",
                "resources": [{"params": params}], "fields": [{"path": "priceInsights.lowestPrice"}, {"path": "priceInsights.priceLevel"}],
                "schedule": {"preset": args.every}}
        per_month = 15 * (30 if args.every == "24h" else 52 / 12)
        lines = [f"# Fare watch · {org} → {dst} · {day_label(out)}" + (f" to {day_label(back)}" if back else ""), "",
                 f"One HasData Monitor on Google Flights, every {args.every}: 15 credits a check, about {per_month:,.0f} a month. "
                 "It records the lowest fare and Google's price level; the first check runs right away as a baseline."]
        if args.dry_run or not args.yes or client.demo:
            lines += ["", "Nothing created yet. The request it would send:", "", "```json", json.dumps(body, ensure_ascii=False), "```", "",
                      "The demo creates nothing." if client.demo else "Run the same command with `--yes` to create it."]
            if args.json:
                return json_out(client, {"plan": body, "credits_per_check": 15, "credits_per_month": round(per_month)})
            return "\n".join(demo_note(client) + lines)
        data, err = client.monitors("POST", "/monitors", body=body)
        if err:
            raise TripError(f"Creating the monitor failed: {err}")
        m = (data or {}).get("data") or data or {}
        lines += ["", f"Created · id {m.get('id')}. `changes` lists fare moves after the baseline."]
        return json_out(client, {"created": m}) if args.json else "\n".join(lines)
    mons = our_monitors(client)
    if args.action == "list":
        if args.json:
            return json_out(client, {"monitors": mons})
        if not mons:
            return "No travel-deals monitors. Create one with: trips.py watch add JFK LIS 2027-03-01 2027-03-08 --yes"
        out = demo_note(client, feed=True) + ["# Fare watches", ""]
        for m in mons:
            sched = m.get("schedule") or {}
            out.append(f"- {m.get('name')} · every {sched.get('preset') or sched.get('cron')} · {m.get('status')} · id {m.get('id')}")
        return "\n".join(out)
    if args.action == "remove":
        key = args.origin
        if not key:
            raise TripError("watch remove takes a monitor id, as `watch list` shows it.")
        hits = [m for m in mons if m.get("id") == key]
        if not hits:
            raise TripError(f"No travel-deals monitor has the id {key}.")
        if client.demo:
            raise TripError("demo mode: nothing is changed.")
        out = []
        for m in hits:
            _, err = client.monitors("DELETE", f"/monitors/{m['id']}")
            out.append(f"- {'removed' if not err else 'could not remove (' + err + ')'} {m.get('name')}")
        return json_out(client, {"removed": [m["id"] for m in hits]}) if args.json else "\n".join(out)
    raise TripError("watch takes add, list or remove.")


def cmd_changes(args, client):
    state = {} if client.demo else load_json(HOME / "state.json", {})
    mons = {m["id"]: m for m in our_monitors(client)}
    if not mons:
        return "No travel-deals monitors yet. Create one with `watch add <from> <to> <date> [<return>] --yes`."
    params = {"limit": 100}
    cursor = None if (args.all or client.demo) else state.get("changes_cursor")
    if cursor:
        params["after"] = cursor
    data, err = client.monitors("GET", "/monitors/changes", params=params)
    if err:
        raise TripError(f"Could not read the changes feed: {err}")
    items, errors = [], []
    for r in [r for r in (data or {}).get("data") or [] if r.get("monitorId") in mons]:
        name = (mons[r["monitorId"]].get("name") or "").replace(f"{MONITOR_PREFIX} · ", "")
        if r.get("status") == "error":
            errors.append(f"{name}: {(r.get('error') or {}).get('code', 'error')}")
            continue
        for ch in ((r.get("diff") or {}).get("changes") or []):
            items.append({"watch": name, "path": ch.get("path"), "before": ch.get("before"), "after": ch.get("after"),
                          "when": (r.get("createdAt") or "")[:10]})
    ids = [r.get("id") for r in (data or {}).get("data") or [] if isinstance(r.get("id"), int)]
    nxt = max(ids + ([cursor] if isinstance(cursor, int) else [])) if ids else cursor   # the newest row seen
    if not client.demo and nxt and not args.peek:
        state["changes_cursor"] = nxt
        save_json(HOME / "state.json", state)
    if args.json:
        return json_out(client, {"changes": items, "errors": errors, "cursor": nxt})
    out = demo_note(client, feed=True) + [f"# Fare changes{' (everything recent)' if not cursor else ' since last time'}", ""]
    if not items:
        out.append("No fare changes since the last look. The first check of each watch is a baseline, not a change.")
    for it in items:
        b, a = it["before"], it["after"]
        if "lowestPrice" in (it["path"] or "") and isinstance(b, (int, float)) and isinstance(a, (int, float)) and b:
            out.append(f"- **{it['watch']}** · {money(b)} → {money(a)} ({(a / b - 1) * 100:+.0f}%) · {day_label(it['when'])}")
        else:
            out.append(f"- **{it['watch']}** · {(it['path'] or '').split('.')[-1]}: {b} → {a} · {day_label(it['when'])}")
    for e in errors:
        out.append(f"- check failed: {e}")
    out += ["", "Reading the feed is free; credits are spent only by the scheduled checks."]
    return "\n".join(out)


# --------------------------------------------------------------------------- helpers

def cut(s: str, n: int) -> str:
    s = re.sub(r"\s+", " ", (s or "").replace("|", "/")).strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def fmt_date(dt):
    return f"{dt:%b} {dt.day}, {dt.year}"


def demo_note(client, feed=False):
    if not client.demo:
        return []
    meta = load_json(DEMO_DIR / "meta.json", {})
    note = f"> DEMO · real HasData responses recorded {meta.get('recorded_at', '')[:10]}"
    if feed:
        note += " · the watch list and its feed are recorded responses of the Monitors API"
    return [note + " · no key, no credits", ""]


def cost_line(client):
    if client.demo:
        return "demo data, 0 credits"
    return (f"{client.calls} request{'' if client.calls == 1 else 's'} · {client.credits} credits"
            + (f", {client.cached} from today's cache" if client.cached else ""))


def json_out(client, d):
    return dict(d, demo=client.demo, credits=client.credits)


# --------------------------------------------------------------------------- main

def build_parser():
    p = argparse.ArgumentParser(prog="trips.py", description="Trip prices through HasData APIs: Google Flights and Google Hotels.")
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--demo", action="store_true", help="recorded responses, no key, no credits")
        sp.add_argument("--json", action="store_true")
        sp.add_argument("--adults", type=int, default=1)
        return sp

    s = common(sub.add_parser("dates", help="the cheapest and the priciest days of a month for a round trip, with hotels"))
    s.add_argument("origin", nargs="?", help="airport codes (JFK or JFK,EWR) or a city like \"New York\"")
    s.add_argument("destination", nargs="?")
    s.add_argument("--month", help="2027-03")
    s.add_argument("--nights", type=int, default=7)
    s.add_argument("--city", help="where to look for hotels, when the destination is given as an airport code")
    s.add_argument("--no-hotels", action="store_true", help="flights only (15 credits instead of 35)")
    s = common(sub.add_parser("fare", help="one trip's fares, Google's price level and its price history"))
    s.add_argument("origin", nargs="?")
    s.add_argument("destination", nargs="?")
    s.add_argument("out", nargs="?", help="departure date, 2027-03-01")
    s.add_argument("back", nargs="?", help="return date (leave out for one way)")
    s.add_argument("--rows", type=int, default=8)
    s = common(sub.add_parser("hotels", help="hotels for dates, with the price before and after taxes and fees"))
    s.add_argument("city", nargs="?")
    s.add_argument("checkin", nargs="?")
    s.add_argument("checkout", nargs="?")
    s.add_argument("--stars", type=int, help="4 for 4-star and up")
    s.add_argument("--rows", type=int, default=15)
    s = common(sub.add_parser("deals", help="destinations on sale from an airport"))
    s.add_argument("origin", nargs="?")
    s.add_argument("--to", default="Anywhere", help='a region or theme, like "Europe" or "beaches"')
    s.add_argument("--rows", type=int, default=15)
    s = common(sub.add_parser("watch", help="a HasData Monitor on a trip's fare"))
    s.add_argument("action", choices=["add", "list", "remove"])
    s.add_argument("origin", nargs="?")
    s.add_argument("destination", nargs="?")
    s.add_argument("out", nargs="?")
    s.add_argument("back", nargs="?")
    s.add_argument("--every", choices=["24h", "7d"], default="24h")
    s.add_argument("--yes", action="store_true", help="create the monitor (without it, only the plan and its cost)")
    s.add_argument("--dry-run", action="store_true")
    s = common(sub.add_parser("changes", help="what the fare watches caught"))
    s.add_argument("--all", action="store_true")
    s.add_argument("--peek", action="store_true")
    return p


def main(argv=None) -> int:
    global NOW
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    client = Client(demo=args.demo)
    meta = load_json(DEMO_DIR / "meta.json", {}) if args.demo else {}
    if args.demo:
        try:
            NOW = datetime.fromisoformat(meta.get("recorded_at", "").replace("Z", "+00:00")) or NOW
        except ValueError:
            pass
        first = {"dates": "origin", "fare": "origin", "hotels": "city", "deals": "origin"}.get(args.cmd)
        if first and not getattr(args, first, None):
            for k, v in (meta.get(args.cmd) or {}).items():
                if getattr(args, k, None) in (None, "Anywhere"):
                    setattr(args, k, v)
    need = {"dates": ("origin", "destination", "month"), "fare": ("origin", "destination", "out"), "hotels": ("city", "checkin", "checkout"),
            "deals": ("origin",)}
    missing = [n for n in need.get(args.cmd, ()) if not getattr(args, n, None)]
    if missing:
        print(f"travel-deals: {args.cmd} needs {', '.join(missing)}. See --help.", file=sys.stderr)
        return 2
    try:
        if not args.demo and not (args.cmd == "watch" and args.action == "add" and not args.yes):
            client.need_key()
        fn = {"dates": cmd_dates, "fare": cmd_fare, "hotels": cmd_hotels, "deals": cmd_deals, "watch": cmd_watch,
              "changes": cmd_changes}[args.cmd]
        result = fn(args, client)
    except TripError as e:
        print(f"travel-deals: {e}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=1) if isinstance(result, dict) else result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
