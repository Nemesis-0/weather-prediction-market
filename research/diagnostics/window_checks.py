"""Post-study sensitivity to date, revision size and quote parsing. Offline only."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import median


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def totals(data):
    num = sum(float(r["projection_numerator"]) for r in data)
    den = sum(float(r["projection_denominator"]) for r in data)
    return num/den, den


def windows(root):
    revision = root/"residual_assimilation"
    first = rows(root/"market_reaction/v2_market_reaction_event_metrics_1h.csv")
    later = rows(revision/"final_h22/v2_h22_primary_event_metrics.csv")
    states = rows(root/"feasibility/v2_full_forecast_states.csv")
    date = "2026-09-24"
    lags = {}
    for r in states:
        raw = r["publication_time_utc"]
        if raw:
            cycle = r["cycle_time_utc"]
            lag = (datetime.fromisoformat(raw)-datetime.fromisoformat(cycle)).total_seconds()/60
            if not isclose(lag, float(r["publication_lag_minutes"]), abs_tol=1e-6):
                raise ValueError("Time mismatch")
            if lags.setdefault(cycle, lag) != lag:
                raise ValueError("Inconsistent cycle time")
    print("Distinct cycles, median mirror lag in minutes", len(lags), median(lags.values()))
    print("24 Sep, UTC", sorted((k, round(v, 3)) for k, v in lags.items() if k.startswith(date)))

    def key(r):
        return r["event_date_local"], r["city"], r["transition"]
    sizes = rows(revision/"v2_residual_events.csv")
    index = {key(r):r for r in sizes}
    if len(index) != len(sizes) or len(sizes) != len(later) or set(index) != set(map(key, later)):
        raise ValueError("Revision join is not one-to-one")
    def small(r):
        return max(abs(float(r[k])) for k in ("delta_txn", "delta_xnd")) <= 1
    for name, data in (("first", first), ("later", later)):
        _, denom = totals(data)
        def low(r):
            return small(r if name == "first" else index[key(r)])
        other = [r for r in data if r["event_date_local"] != date]
        if len(data)-len(other) != 3:
            raise ValueError("Unexpected September 24 events")
        print(name, "sample, events, denominator share, slope")
        for label, sub in [
            ("all", data), ("omit Sep 24", other),
            ("small", [r for r in data if low(r)]), ("large", [r for r in data if not low(r)]),
            ("large outside Sep 24", [r for r in other if not low(r)])]:
            beta, den = totals(sub)
            print(label, len(sub), round(den/denom, 6), round(beta, 7))


def acceptance(path=None):
    # First recorded failure per pair. Neither exception identifies a field.
    counts = [(13, 19, 0), (13, 19, 0), (12, 19, 1), (12, 19, 1), (12, 19, 1)]
    if path is not None:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != (
                "6cc9234b97cfa2f5348db91fd2a3b4c318f93128895b8021602e211f53b7ea70"):
            raise ValueError("Expected October 6 run 2 aggregate")
        report = json.loads(raw)
        got = [(x["valid_pair_snapshots"], x["failure_counts"].get("not a numeric value", 0),
                x["failure_counts"].get("invalid numeric value", 0))
               for x in report["cycle_summaries"]]
        if (report["version"] != "v3_s1_prefreeze_acceptance_2" or got != counts or
                report["coverage"]["structural_failure_checks"] != 0):
            raise ValueError("Unexpected acceptance counts")
    eligible, missing, invalid = map(sum, zip(*counts))
    print("Acceptance checks", eligible+missing+invalid, "eligible", eligible,
          "unavailable", missing+invalid, "possible gains from grouped size alone", (0, invalid))


def replay(path):
    # Conditional on the separately documented settlement high. Preserve the
    # original support mask and the existing prices, fees and calibration bounds.
    screen = [r for r in rows(path) if r["economic_margin"]]
    if (len(screen) != 143 or any(r["event_date"] != "2026-10-07" or
            float(r["running_max_f"]) != 79 or r["side"] not in {"N", "Y"} for r in screen)):
        raise ValueError("Expected the October 7 supported rows")
    probs = [float(r["q_hat"]) for r in sorted(screen, key=lambda r:r["response_received_utc"])
             if float(r["threshold_f"]) == 78 and r["side"] == "N"]
    if len(probs) != 19:
        raise ValueError("Unexpected 78 degree poll count")
    print("78 F model probability of strict exceedance, first / min / max",
          probs[0], min(probs), max(probs))
    before, after = [], []
    for r in screen:
        yes = r["side"] == "Y"
        p = float(r["q_L"]) if yes else 1-float(r["q_U"])
        cost = float(r["ask"]) + float(r["verified_fee_and_reserve_cost"])
        if not isclose(p-cost, float(r["economic_margin"]), abs_tol=1e-9):
            raise ValueError("Archived margin does not match quote inputs")
        before.append(p-cost)
        # Strict exceedance. A strike equal to 79 is still undecided.
        if float(r["threshold_f"]) < 79:
            p = float(yes)
        after.append(p-cost)
    print("Positive margins before/after settlement condition",
          sum(x > 0 for x in before), sum(x > 0 for x in after), "largest remaining", max(after))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acceptance", type=Path, help="Optional private run 2 summary JSON")
    parser.add_argument("--screen", type=Path, help="Optional private Study 2 screen CSV")
    args = parser.parse_args()
    windows(Path(__file__).resolve().parents[1]/"v2/results")
    acceptance(args.acceptance)
    if args.screen:
        replay(args.screen)
