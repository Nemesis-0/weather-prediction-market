"""Offline candidate for future acceptance testing. No feed access or order logic."""
import re

_GROUPED = re.compile(r"[1-9][0-9]{0,2}(?:,[0-9]{3})+")


def candidate_payload(payload):
    """Normalize strictly grouped ask quantities only. Preserve structural errors."""
    if not isinstance(payload, list):
        return payload
    rows = []
    for original in payload:
        if not isinstance(original, dict):
            rows.append(original)
            continue
        row = original.copy()
        value = row.get("85")
        if isinstance(value, str) and _GROUPED.fullmatch(value.strip()):
            row["85"] = value.strip().replace(",", "")
        rows.append(row)
    return rows


def validate_candidate(payload, **timing):
    from research.v3.code.study1.confirmatory import validate_pair_snapshot
    return validate_pair_snapshot(candidate_payload(payload), **timing)


def test_candidate():
    from research.v3.code.study1.confirmatory import (
        ConfirmatoryEligibilityError, QuoteUnavailableError, validate_pair_snapshot)
    timing = dict(expected_conids=(1, 2), request_elapsed_seconds=.3,
                  response_received_epoch=1800000000.)
    def pair(size):
        return [{"conid": i, "85": size, "86": "0.30", "_updated": 1800000000000,
                 "6509": "R"} for i in (1, 2)]
    def reject(func, payload, expected):
        try:
            func(payload, **timing)
        except ConfirmatoryEligibilityError as exc:
            if type(exc) is expected:
                return
            raise
        raise AssertionError("Unexpected acceptance")
    for value, want in [("7,521",7521), (" 1,234,567 ",1234567), (1,1), ("2.0",2)]:
        before = pair(value)
        if validate_candidate(before,**timing)["rows"][0]["ask_size"] != want or before != pair(value):
            raise AssertionError("Size mismatch or input mutated")
    reject(validate_pair_snapshot,pair("7,521"), QuoteUnavailableError)
    for value in ("1,2", "1,234.5", "01,000", "-1,500", "0,000", 0, None, True, "NaN"):
        reject(validate_candidate,pair(value),QuoteUnavailableError)
    for value in (-1, 1.5):
        reject(validate_candidate,pair(value),ConfirmatoryEligibilityError)
    rows = pair("2,000")
    rows[0]["86"] = "0,300"
    reject(validate_candidate,rows,QuoteUnavailableError)
    rows[1]["conid"] = 1
    reject(validate_candidate,rows,ConfirmatoryEligibilityError)
    print("Offline candidate passed. Live acceptance remains separate.")


if __name__ == "__main__":
    test_candidate()
