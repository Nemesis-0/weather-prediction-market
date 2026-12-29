# Weather Information and Prediction-Market Efficiency

**Do public weather forecasts improve predictions of daily maximum temperatures beyond market prices? How do prices respond to forecast revisions?**

This study combines forecasts from NOAA’s National Blend of Models (NBM) with historical Kalshi prices for New York City, Chicago, and Denver. A separate analysis examines how temperatures already observed at the settlement station affect apparent pricing discrepancies in ForecastEx quotes collected through Interactive Brokers.

## Key findings

- **Forecast accuracy.** Across 46 dates, 828 contracts represented 138 city-days, each with six possible outcomes. On the 15 evaluation dates, adding NBM information to the market-only model increased mean log loss by 0.0144 (95% block bootstrap CI −0.0376 to +0.0863). Mean log loss was 0.9752 for normalized market prices, 1.0115 for the fitted market model and 1.0259 with weather added. Lower is better. The interval above compares the two fitted models.
- **Forecast revisions.** Among 179 eligible revisions, prices in the later observation window showed no clear tendency to move in the direction implied by the new forecast (β = −0.0281, 95% block bootstrap CI −0.0728 to +0.0336). With hourly prices and an archive timestamp as a proxy for publication, the exact response time is unknown.
- **Observed temperatures.** One Chicago session produced 78 positive modeled margins after costs. Given the documented 79°F high on the settlement page, 76 were repeated NO quotes on four thresholds that had already been crossed. The model used a station high from a separate feed. The two remaining quotes cannot establish profitability.

[Recheck the estimates](research/diagnostics/README.md)

## When does the temperature model beat a simple forecast?

On 208 of 279 mornings (06:00–12:00 Chicago time), the frozen model (M0) gave a lower distributional forecast error than a historical benchmark. It did so on just 3 evenings (18:00–24:00). By evening, the daily high has often already occurred, and the historical distribution puts much of its mass near zero remaining warming.

![Date-balanced forecast error in four Chicago time blocks](research/diagnostics/time_blocks.svg)

This exploratory comparison scores temperature forecasts. It cannot establish a trading return. Run `python3 -B research/diagnostics/time_blocks.py` to recompute the figure from [daily scores](research/diagnostics/daily_crps.csv). [Scoring method](research/diagnostics/README.md#time-of-day)

## Which forecast was available at the decision time?

A forecast’s model cycle can precede its public release. An audit of publication times across 138 city-days identified four forecasts unavailable at 10 a.m. local time. The revised analysis used the latest eligible forecasts for those four cases. In the separate revision study, the AWS mirror timestamp approximates when traders could access each release. The estimates above reflect this retrospective correction.

[Initial publication-time audit](research/v1/results/audits/v1_noaa_publication_timing_census.csv) · [Four corrected inputs](research/v1/results/audits/v1_weather_timing_correction_rows.csv)

[Final corrected manifest](research/v1/results/audits/v1_final_corrected_manifest.txt)

## Studies and evidence

| Study | Design | Results |
|---|---|---|
| [V1 · Forecast accuracy](research/v1/README.md) | Six-outcome conditional softmax models, rolling validation over 31 development dates, and a three-day moving-block bootstrap | [Corrected evaluation](research/v1/results/final/corrected_historical_summary.txt) |
| [V2 · Forecast revisions](research/v2/README.md) | Two response windows with 196 and 179 eligible revisions, respectively, and a pre-publication placebo for the later window | [Later-window estimates](research/v2/results/residual_assimilation/final_h22/v2_h22_final_statistics.csv) |
| [V3 · Settlement conditions](research/v3/README.md) | Prospective quote collection and a retrospective check against observed daily highs | [Settlement analysis](research/v3/docs/study2_closure.md) |

V3 also includes a protocol for testing consistency across adjacent temperature thresholds. Confirmatory data collection for that study never began. The quote analysis above comes from the separate settlement study.

## Reproducibility

The [research index](research/README.md) links to code, protocols, and selected results. The public archive omits the full market and weather feeds and local broker records. The commands below run the V3 tests and display help for a read-only tool. They do not reproduce the full historical analysis or place orders.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q research/v3/tests
python research/v3/code/cli/run_ibkr_capability_audit.py --help
```

See the [data policy](DATA_POLICY.md) for sources and limits on replication.
