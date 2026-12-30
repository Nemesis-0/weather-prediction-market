"""V1 calendar and export checks using synthetic data."""
import pandas as pd
import pytest

from research.shared.code.market.build_modeling_master import attach_history
from research.v1.rebuild_corrected import check_weather, export_table


@pytest.fixture
def panels():
    days = pd.date_range("2026-08-14", periods=46).strftime("%Y-%m-%d")
    events = pd.MultiIndex.from_product(
        [days, ["NYC", "Chicago", "Denver"]], names=["event_date_local", "city"]
    ).to_frame(index=False)
    contracts = events.loc[events.index.repeat(6)].reset_index(drop=True)
    contracts["market_ticker"] = contracts.index
    return events, contracts, events.iloc[::-1].copy()


def test_split_uses_local_date_on_both_tables(panels):
    events, contracts = attach_history(*panels)
    for table, n in ((events, 3), (contracts, 18)):
        by_date = table.groupby("event_date_local")["historical_split"]
        assert by_date.nunique().eq(1).all()
        assert by_date.size().eq(n).all()
        assert by_date.first().tolist() == ["development"] * 31 + ["historical_holdout"] * 15


def test_rejects_missing_or_duplicate_keys(panels):
    events, contracts, weather = panels
    with pytest.raises(ValueError, match="local date"):
        attach_history(events.iloc[:-1], contracts, weather)
    weather.iloc[0] = weather.iloc[1]
    with pytest.raises(ValueError, match="local date"):
        attach_history(events, contracts, weather)


def test_rejects_duplicate_contract(panels):
    events, contracts, weather = panels
    contracts.loc[0, "market_ticker"] = contracts.loc[1, "market_ticker"]
    with pytest.raises(ValueError, match="six contracts"):
        attach_history(events, contracts, weather)


def test_rejects_late_forecast(tmp_path):
    path = tmp_path / "weather.csv"
    path.write_text("v1_timing_corrected,source_available_at_utc,decision_time_utc\n"
                    "True,2026-09-14T15:01:00Z,2026-09-14T15:00:00Z\n")
    with pytest.raises(ValueError, match="cutoff"):
        check_weather(path)


@pytest.mark.parametrize("field", ["segment", "economic_segment"])
def test_only_export_label_changes(tmp_path, field):
    src, dst = tmp_path / "work.csv", tmp_path / "final.csv"
    text = f"{field},pnl\nrolling_development,0.0100\nhistorical_holdout,0.2800\n"
    src.write_text(text)
    export_table(src, dst, field)
    assert src.read_text() == text
    assert dst.read_text() == text.replace("historical_holdout", "corrected_historical_evaluation")
