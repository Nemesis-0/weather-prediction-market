# Weather Forecast Information and Prediction-Market Efficiency

**Do public weather forecasts improve predictions of daily high temperatures beyond what market prices already tell us? How do prices respond when forecasts change?**

I studied these questions using forecasts from NOAA’s National Blend of Models (NBM) and historical Kalshi prices for New York City, Chicago, and Denver. A separate study used ForecastEx quotes collected through Interactive Brokers to check how temperatures already observed at the settlement station affected apparent trading opportunities.

## Key findings

- **Forecast accuracy.** Across 46 dates, 828 contracts represented 138 city-days, each with six possible outcomes. On the 15 evaluation dates, adding NBM information to the market-only model increased mean log loss by 0.0144 (95% block bootstrap CI −0.0376 to +0.0863). The sample showed no reliable improvement.
- **Forecast revisions.** Among 179 eligible revisions, prices in the later observation window showed no clear tendency to move in the direction implied by the new forecast (β = −0.0281, 95% block bootstrap CI −0.0728 to +0.0336). Hourly prices limit how precisely we can measure response times.
- **Observed temperatures.** Of 78 ForecastEx quote observations with apparent positive margins after costs, 76 involved thresholds the settlement source had already recorded as exceeded. The remaining two observations provided no evidence of realized profit.

## Which forecast was available at the decision time?

A forecast’s model cycle can precede its public release. I checked the publication timestamps for all 138 city-days and found four cases in which the selected forecast was unavailable at 10 a.m. local time. I replaced those inputs with the latest eligible releases and recomputed the evaluation. The estimates above reflect this retrospective correction.

[Publication-time audit](research/v1/results/audits/v1_noaa_publication_timing_census.csv) · [Four corrected inputs](research/v1/results/audits/v1_weather_timing_correction_rows.csv)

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

See the [data and review notes](DATA_POLICY.md) for source details, internal checks, and limits on replication.
