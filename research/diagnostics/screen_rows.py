"""Input contract for the archived October 7 Chicago Study 2 replay."""
import csv
from datetime import datetime, timezone
from math import isclose, isfinite

SESSION = "October 7 Chicago Study 2 economic screen"
REQUIRED = set("""
    session_id cycle_id conid response_received_utc event_date local_time_block
    threshold_f side quote_quality_ok supported running_max_f delta_f mu_f scale_f
    q_hat q_L q_U ask verified_fee_and_reserve_cost economic_margin
""".split())


def number(row, field, line):
    try:
        value = float(row[field])
    except (ValueError, TypeError):
        value = None
    if value is None or not isfinite(value):
        raise ValueError(f"Row {line}: expected a finite {field}")
    return value


def read_screen(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        if not fields or len(set(fields)) != len(fields) or "" in fields:
            raise ValueError("Missing, empty or duplicate screen header")
        rows = list(reader)
    if not rows or any(None in r or None in r.values() for r in rows):
        raise ValueError("Expected a nonempty rectangular screen CSV")
    if "supported" not in fields:
        raise ValueError("Missing screen column: supported")
    if any(r["supported"] not in ("True", "False") for r in rows):
        raise ValueError("Invalid supported flag")
    if all(r["supported"] == "False" for r in rows):
        if any(r.get("economic_margin", "").strip() for r in rows):
            raise ValueError("Unsupported rows contain economic margins")
        raise ValueError(f"No supported quotes in {len(rows)} rows. Select the {SESSION}.")
    missing = REQUIRED.difference(fields)
    if missing:
        raise ValueError("Missing screen columns: " + ", ".join(sorted(missing)))
    return rows


def validate_quote(row, strike, line):
    if (row["event_date"] != "2026-10-07" or row["local_time_block"] != "18-24"
            or row["quote_quality_ok"] != "True"):
        raise ValueError(f"Row {line}: unexpected date, block or quote quality")
    if (number(row, "running_max_f", line) != 79
            or number(row, "delta_f", line) != strike - 79
            or number(row, "scale_f", line) <= 0):
        raise ValueError(f"Row {line}: inconsistent temperature state")
    number(row, "mu_f", line)
    lower, point, upper = (number(row, name, line) for name in ("q_L", "q_hat", "q_U"))
    ask = number(row, "ask", line)
    fee = number(row, "verified_fee_and_reserve_cost", line)
    if not (0 <= lower <= point <= upper <= 1 and 0 < ask <= 1 and 0 <= fee <= 1):
        raise ValueError(f"Row {line}: invalid probability, ask or cost")
    side_probability = lower if row["side"] == "Y" else 1 - upper
    margin = number(row, "economic_margin", line)
    if not isclose(side_probability - (ask + fee), margin, rel_tol=0, abs_tol=1e-9):
        raise ValueError(f"Row {line}: archived margin does not match quote inputs")


def load_screen(path):
    """Return the row count and the original supported subset, including nonpositive margins."""
    rows = read_screen(path)
    contracts, seen, supported = {}, set(), []
    session = rows[0]["session_id"]
    for line, row in enumerate(rows, 2):
        cycle, side, contract = row["cycle_id"], row["side"], row["conid"]
        if not all(x.strip() for x in (session, cycle, contract)) or row["session_id"] != session:
            raise ValueError(f"Row {line}: missing or mixed session or contract identifiers")
        try:
            stamp = datetime.fromisoformat(row["response_received_utc"].replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(f"Row {line}: invalid response_received_utc") from None
        # Chicago was on CDT (UTC−5). The recorded polls span 20:16 to 20:26 CDT.
        if (stamp.tzinfo is None or not "2026-10-08 01:16" <=
                stamp.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M") <= "2026-10-08 01:26"
                or row["event_date"] not in ("", "2026-10-07")):
            raise ValueError(f"Row {line}: expected the {SESSION}")
        strike = number(row, "threshold_f", line)
        if strike not in range(72, 83) or side not in ("Y", "N"):
            raise ValueError(f"Row {line}: unexpected strike or side")
        key = cycle, strike, side
        if key in seen or contracts.setdefault((strike, side), contract) != contract:
            raise ValueError(f"Row {line}: duplicate quote or inconsistent contract")
        seen.add(key)
        if row["supported"] == "True":
            validate_quote(row, strike, line)
            supported.append(row)
        elif row["economic_margin"].strip():
            raise ValueError(f"Row {line}: unsupported quote with a margin")
    if (len(rows) != 440 or len({x[0] for x in seen}) != 20
            or len(set(contracts.values())) != 22 or len(supported) != 143
            or sum(float(r["threshold_f"]) == 78 and r["side"] == "N" for r in supported) != 19):
        raise ValueError(f"Expected the {SESSION} with 20 cycles, 22 contracts, 143 supported "
                         "rows and 19 supported 78 F NO quotes")
    return len(rows), supported
