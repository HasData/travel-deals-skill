"""Build the demo from a recorded run: the trimmed responses a live run cached, and meta.json with the arguments --demo
fills in for each command. demo/monitors comes from a live watch, recorded separately.

    TRAVEL_DEALS_HOME=/tmp/rec python skills/trip-dates/scripts/trips.py dates JFK Lisbon --month 2027-03 --nights 7
    ... (fare, hotels, deals on the same home)
    python tools/make_demo.py /tmp/rec
"""
import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "skills" / "trip-dates" / "demo"
DEFAULTS = {
    "dates": {"origin": "JFK", "destination": "Lisbon", "month": "2027-03", "nights": 7},
    "fare": {"origin": "JFK", "destination": "LIS", "out": "2027-03-01", "back": "2027-03-08"},
    "hotels": {"city": "Lisbon", "checkin": "2027-03-01", "checkout": "2027-03-08"},
    "deals": {"origin": "JFK", "to": "Europe"},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("home")
    ap.add_argument("--day", help="the cache day to take (default: the latest)")
    a = ap.parse_args()
    home = Path(a.home)
    day = a.day or sorted(p.name for p in (home / "cache").iterdir())[-1]
    src = home / "cache" / day
    resp = DEMO / "responses"
    if resp.exists():
        shutil.rmtree(resp)
    resp.mkdir(parents=True)
    for f in sorted(src.glob("*.json")):
        shutil.copyfile(f, resp / f.name)                 # the engine caches responses already trimmed
    t0 = min(f.stat().st_mtime for f in src.glob("*.json"))
    meta = {"recorded_at": datetime.fromtimestamp(t0, timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")}
    meta.update(DEFAULTS)
    (DEMO / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"demo: {len(list(resp.glob('*.json')))} responses, monitors: {'yes' if (DEMO / 'monitors' / 'monitors.json').exists() else 'missing'}")


if __name__ == "__main__":
    main()
