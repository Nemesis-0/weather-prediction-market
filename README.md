# Weather Information and Prediction-Market Efficiency

**Do public weather forecasts improve predictions of daily maximum temperatures beyond market prices? How do prices respond to forecast revisions?**

This study combines forecasts from NOAA’s National Blend of Models (NBM) with historical Kalshi prices for New York City, Chicago, and Denver. A separate analysis examines how temperatures already observed at the settlement station affect apparent pricing discrepancies in ForecastEx quotes collected through Interactive Brokers.

## Key findings

- **Kalshi forecasts.** On 15 evaluation dates, adding weather to the fitted market model raised mean log loss by 0.0144. The uncertainty interval included zero.
- **Kalshi revisions.** Across 179 eligible revisions, prices showed no clear tendency to follow the new forecast in the later observation window.
- **ForecastEx quotes.** In one Chicago session, 76 of 78 positive modeled margins came from repeated NO quotes on four thresholds already crossed according to the settlement page.

The Kalshi sample spans 46 dates, 138 city-days and 828 contracts. Each city-day has six possible outcomes. On the 15 evaluation dates, lower mean log loss indicates better forecasts.

| Prediction | Mean log loss |
|---|---:|
| Normalized market prices | 0.9752 |
| Fitted market model | 1.0115 |
| Fitted model with weather | 1.0259 |

The 95% block bootstrap interval for the difference between the two fitted models was −0.0376 to +0.0863. The later-window response estimate was β = −0.0281 (95% block bootstrap interval −0.0728 to +0.0336). Hourly prices and an archive timestamp used as a release proxy limit the timing resolution. The earlier window used 196 revisions.

In Chicago, the documented settlement high was 79°F. The model tracked a separate station feed, which can differ from the settlement source. The two remaining positive margins after costs do not establish a profitable trade.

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

Use Python 3.12 for the environment below.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q research/v3/tests
python -B research/diagnostics/test_screen_rows.py
python research/v3/code/cli/run_ibkr_capability_audit.py --help
```

See the [data policy](DATA_POLICY.md) for sources and limits on replication.
