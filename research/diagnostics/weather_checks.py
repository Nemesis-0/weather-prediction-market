"""Post-study checks. V2 uses the public table. V3 needs four local archived CSVs."""
import argparse
import csv
from bisect import bisect_right
from collections import defaultdict, Counter
from itertools import accumulate
from pathlib import Path
from statistics import mean

if __package__:
    from .screen_rows import load_screen
else:
    from screen_rows import load_screen


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def influence(path):
    rows = read(path)
    num = sum(float(r["numerator"]) for r in rows)
    den = sum(float(r["denominator"]) for r in rows)
    print("H2.1 pooled", round(num/den, 6))
    for r in rows:
        a, b = float(r["numerator"]), float(r["denominator"])
        print("omit", r["event_date_local"], r["events"], "events",
              "net numerator share", round(a/num, 5),
              "denominator share", round(b/den, 5), "slope", round((num-a)/(den-b), 6))


def empirical_crps(sample):
    """E|X-y| - E|X-X'|/2 for the empirical distribution, in Fahrenheit."""
    x = sorted(sample)
    n = len(x)
    s = list(accumulate(x, initial=0.0))
    half = sum((2*i+1-n)*a for i,a in enumerate(x))/(n*n)
    def score(y):
        i = bisect_right(x, y)
        return ((2*i-n)*y + s[n]-2*s[i])/n - half
    return score


def v3(states, validation, residuals, quotes):
    total, screen = load_screen(quotes)
    sample = defaultdict(list)
    for r in read(states):
        if r["split"] in {"train", "calibration"} and r["state_available"].lower()=="true":
            if r["event_date"] >= "2026-01-01":
                raise ValueError("Reference period overlaps validation")
            sample[int(r["local_minute_of_day"])//360].append(float(r["target_residual_f"]))
    scores = {k:empirical_crps(v) for k,v in sample.items()}
    raw = sorted((float(r["standardized_residual_z"]),
                  float(r["date_balanced_probability_weight"])) for r in read(residuals))
    z, weights = zip(*raw)
    tail = list(accumulate(reversed(weights), initial=0.0))[::-1]
    def prob(r, d):
        return tail[bisect_right(z, (d-float(r["mu_f"]))/float(r["scale_f"]))]/tail[0]
    obs = read(validation)
    by_day = defaultdict(list)
    evening = defaultdict(list)
    cells = defaultdict(lambda: defaultdict(list))
    neg = []
    for r in obs:
        y = float(r["target_residual_f"])
        if y < 0:
            neg.append(y)
        day = r["event_date"]
        if not "2026-01-01" <= day <= "2026-10-06":
            raise ValueError("Unexpected validation dates")
        block = int(r["local_minute_of_day"])//360
        by_day[day].append((float(r["crps"]), scores[block](y)))
        if r["local_time_block"] != "18-24":
            continue
        evening[day].append(by_day[day][-1])
        for d in range(-10, 21):
            p = prob(r,d)
            j = int(p*20)
            for sign in ("pooled", "below" if d < 0 else "at/above"):
                cells[sign,j][day].append((p, int(y>d)))
    if len(obs)!=12864 or len(by_day)!=279:
        raise ValueError("Unexpected validation sample")
    def averages(table):
        return [mean(mean(a[i] for a in rows) for rows in table.values()) for i in (0,1)]
    print("M0 and time-block empirical CRPS", averages(by_day))
    print("Evening CRPS", averages(evening))
    print("Row 80% coverage", mean(float(r["covered_80"]) for r in obs))
    print("Negative residuals", len(neg), "minimum", min(neg, default=None))
    for sign in ("pooled", "below", "at/above"):
        v = cells[sign,3]
        print("0.15 to <0.20", sign, sum(map(len,v.values())), len(v), averages(v))
    pos = [r for r in screen if float(r["economic_margin"]) > 0]
    counts = Counter()
    for r in pos:
        d = float(r["delta_f"])
        p = prob(r,d)
        if abs(p-float(r["q_hat"])) > 1e-9 or r["local_time_block"] != "18-24":
            raise ValueError("Quote does not match the original calibration distribution")
        key = ("below" if d<0 else "at/above", int(p*20))
        counts[r["event_date"],r["side"],r["threshold_f"],len(cells[key])<100] += 1
    print("Screen rows, supported rows, positive rows", total, len(screen), len(pos))
    for key, n in sorted(counts.items()):
        print("date, side, threshold, <100 dates after split", key, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study2", nargs=4, type=Path,
                        metavar=("STATES","VALIDATION","RESIDUALS","QUOTES"))
    args = parser.parse_args()
    influence(Path(__file__).resolve().parents[1] /
              "v2/results/market_reaction/v2_market_reaction_date_contributions.csv")
    if args.study2:
        try:
            v3(*args.study2)
        except (OSError, csv.Error, KeyError, TypeError, ValueError, ArithmeticError) as exc:
            parser.error(f"Invalid --study2 input: {exc}")
