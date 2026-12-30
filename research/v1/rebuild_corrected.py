"""Rebuild the five final V1 files from the two local historical panels."""
from contextlib import chdir
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import pandas as pd

from research.shared.code.market import build_modeling_master as master
from research.shared.code.modeling import build_model_features as features
from research.v1.code.modeling import (
    evaluate_corrected_execution_stress as stress,
    evaluate_corrected_historical as predictive,
    evaluate_corrected_historical_economics as economics,
    run_development,
)


def check_weather(path):
    weather = pd.read_csv(path)
    required = {"v1_timing_corrected", "source_available_at_utc", "decision_time_utc"}
    if not required.issubset(weather.columns):
        raise ValueError("Use the corrected V1 weather panel")
    available = pd.to_datetime(weather["source_available_at_utc"], utc=True)
    decision = pd.to_datetime(weather["decision_time_utc"], utc=True)
    if not available.le(decision).all():
        raise ValueError("A weather timestamp is missing or past the decision cutoff")

    audit = Path(__file__).parent / "results/audits/v1_weather_timing_correction_rows.csv"
    key = ["city", "event_date_local"]
    cols = ["cycle_time_utc", "source_available_at_utc", "txn", "xnd"]
    expected = pd.read_csv(audit).set_index(key).sort_index()
    expected = expected.rename(columns=lambda c: c.removeprefix("corrected_"))
    actual = weather.loc[weather["v1_timing_corrected"].eq(True)].set_index(key).sort_index()
    if not actual[cols].equals(expected[cols]):
        raise ValueError("Forecast replacements differ from the V1 correction record")


def export_table(source, target, column):
    # Keep numeric strings unchanged. Only the published segment name differs.
    table = pd.read_csv(source, dtype=str, keep_default_na=False)
    if set(table[column]) != {"historical_holdout", "rolling_development"}:
        raise ValueError(f"Unexpected segments in {source}")
    table.loc[table[column] == "historical_holdout", column] = "corrected_historical_evaluation"
    table.to_csv(target, index=False)


def main():
    destination = (predictive.RESULTS / "final").resolve()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / master.OUTPUT_DIR).mkdir(parents=True)
        for path in (master.MARKET_PATH, master.WEATHER_PATH):
            copyfile(path, work / path)
        check_weather(work / master.WEATHER_PATH)

        with chdir(work):
            master.main()
            features.main()
            checks = (
                (master.RESULTS_DIR / "modeling_master_audit.txt", "FINAL MASTER STATUS: PASS"),
                (features.AUDIT, "FINAL FEATURE STATUS: PASS"),
            )
            for report, status in checks:
                if status not in report.read_text(encoding="utf-8").splitlines():
                    raise ValueError(f"V1 quality check failed in {report}")
            run_development.main()
            predictive.main()
            economics.main()
            stress.main()

            destination.mkdir(parents=True, exist_ok=True)
            summary = "corrected_historical_summary.txt"
            copyfile(predictive.RESULTS / summary, destination / summary)
            for src, dst, segment in (
                ("historical_economic_summary.csv", "corrected_economic_summary.csv", "segment"),
                ("historical_trade_decisions.csv", "corrected_trade_decisions.csv", "economic_segment"),
                ("corrected_execution_stress_summary.csv", "corrected_execution_stress_summary.csv", "segment"),
            ):
                export_table(economics.OUTDIR / src, destination / dst, segment)
            comparison = "corrected_execution_stress_m2_vs_m0.csv"
            copyfile(stress.OUTDIR / comparison, destination / comparison)
    print(f"Rebuilt V1 tables in {destination}")


if __name__ == "__main__":
    main()
