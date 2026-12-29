"""Post-study comparison of stored forecasts with historical residual draws."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
from datetime import date, datetime, timedelta
from itertools import accumulate
from math import isfinite
from pathlib import Path
from statistics import mean


def score_function(values):
    ordered = sorted(values)
    n = len(ordered)
    if not n or not all(map(isfinite, ordered)):
        raise ValueError("Missing empirical sample")
    sums = list(accumulate(ordered, initial=0.0))
    correction = sum((2*j+1-n)*x for j, x in enumerate(ordered))/(n*n)

    def score(y):
        k = bisect_right(ordered, y)
        return ((2*k-n)*y + sums[n] - 2*sums[k])/n - correction

    return score


def index(row, minutes):
    minute = int(row["local_minute_of_day"])
    if not 0 <= minute < 1440:
        raise ValueError("Invalid Chicago minute")
    return minute // minutes


DAYS = [(date(2026, 1, 1) + timedelta(days=k)).isoformat() for k in range(279)]
BLOCKS = ("00-06", "06-12", "12-18", "18-24")
TABLE = Path(__file__).with_name("daily_crps.csv")


def read(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def rebuild(states, validation):
    """Check each held-out key and independently score the two historical benchmarks."""
    from zoneinfo import ZoneInfo
    chicago = ZoneInfo("America/Chicago")
    pools = defaultdict(list)
    expected = {}
    keys = set()
    for r in read(states):
        stamp = r["decision_utc"]
        if not stamp or stamp in keys:
            raise ValueError("Missing or duplicate decision time")
        keys.add(stamp)
        d = date.fromisoformat(r["event_date"])
        utc = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if utc.utcoffset() != timedelta(0):
            raise ValueError("Expected a UTC decision")
        local = utc.astimezone(chicago)
        if local.date() != d or local.hour * 60 + local.minute != index(r, 1):
            raise ValueError("Chicago date or local minute mismatch")
        period = {2024: "train", 2025: "calibration", 2026: "historical_validation"}
        if period.get(d.year) != r["split"] or d.year not in period:
            raise ValueError("Unexpected reference period")
        if r["state_available"].lower() == "false":
            continue
        if r["state_available"].lower() != "true":
            raise ValueError("Invalid availability flag")
        y = float(r["target_residual_f"])
        if d.year == 2026:
            expected[stamp] = (d.isoformat(), index(r, 1), y)
        else:
            for width in (60, 360):
                pools[width, index(r, width)].append(y)
    if len(expected) != 12864 or len(pools) != 28 or sum(map(len, pools.values())) != 2 * 33679:
        raise ValueError("State coverage changed")
    forecast = {key: score_function(draws) for key, draws in pools.items()}
    groups = defaultdict(list)
    for r in read(validation):
        y, model = float(r["target_residual_f"]), float(r["crps"])
        key = r["event_date"], index(r, 1), y
        if expected.pop(r["decision_utc"], None) != key or not isfinite(model) or model < 0:
            raise ValueError("Duplicate, misaligned or invalid forecast")
        block = index(r, 360)
        groups[key[0], block].append((model, forecast[360, block](y), forecast[60, index(r, 60)](y)))
    if expected or len(groups) != 4 * 279:
        raise ValueError("Incomplete validation sample")
    for (day, block), scores in sorted(groups.items()):
        yield (day, BLOCKS[block], len(scores), *(mean(x) for x in zip(*scores)))


def published():
    for r in read(TABLE):
        yield (r["date"], r["block"], int(r["states"]), float(r["m0"]),
               float(r["empirical_6h"]), float(r["empirical_1h"]))


def summarize(rows, hourly=False):
    calendar = [(day, block) for day in DAYS for block in BLOCKS]
    if [(r[0], r[1]) for r in rows] != calendar:
        raise ValueError("Expected one row per date and block")
    if any(r[2] <= 0 or not all(isfinite(v) and v >= 0 for v in r[3:]) for r in rows):
        raise ValueError("Invalid daily summary")
    def pool(chunk):
        n = sum(r[2] for r in chunk)
        return n, *(sum(r[2] * r[k] for r in chunk) / n for k in (3, 5 if hourly else 4))
    daily = [pool(rows[i:i+4]) for i in range(0, len(rows), 4)]
    out = []
    for j, label in enumerate((*BLOCKS, "all")):
        sample = daily if j == 4 else [pool([r]) for r in rows[j::4]]
        n, a, b = zip(*sample)
        if sum(n) != (2820, 3348, 3348, 3348, 12864)[j]:
            raise ValueError("State counts differ")
        out.append((label, sum(n), len(n), mean(a), mean(b), sum(x < y for x, y in zip(a, b))))
    return out


def run(states=None, validation=None, hourly=False):
    stored = list(published())
    rows = stored
    if states is not None:
        rows = list(rebuild(states, validation))
        if len(rows) != len(stored) or any(
                a[:3] != b[:3] or max(abs(x - y) for x, y in zip(a[3:], b[3:])) > 1e-9
                for a, b in zip(rows, stored)):
            raise ValueError("Local calculation differs from the published summary")
        print("All date-block scores matched.")
    print("Chicago hours | states | dates | M0 | empirical | M0 wins")
    result = summarize(rows, hourly)
    for label, n, days, a, b, wins in result:
        print(f"{label:>5} {n:6d} {days:4d} {a:.6f} {b:.6f} {wins:4d}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("states", type=Path, nargs="?")
    parser.add_argument("validation", type=Path, nargs="?")
    parser.add_argument("--hourly", action="store_true", help="Match the local hour")
    opts = parser.parse_args()
    if (opts.states is None) != (opts.validation is None):
        parser.error("Supply both input paths or neither")
    run(opts.states, opts.validation, opts.hourly)
