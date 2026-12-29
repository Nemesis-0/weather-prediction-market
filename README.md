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

The fitted market model already had higher log loss than normalized prices (1.0115 versus 0.9752). The 0.0144 increase from adding weather is relative to that weaker fitted baseline. Its 95% block bootstrap interval was −0.0376 to +0.0863.

The later-window response estimate was β = −0.0281 (95% block bootstrap interval −0.0728 to +0.0336). Hourly prices and an archive timestamp used as a release proxy limit the timing resolution. The earlier window used 196 revisions.

In Chicago, both the station feed and the settlement page had reached 79°F. At the first poll, the model still assigned only a 17.57% probability to a final high above 78°F. It allowed the settlement high to fall below the station reading because the two feeds can differ. The model lacked the high already shown on the settlement page, which had resolved that threshold. The two remaining positive margins after costs do not establish a profitable trade.

## When does the temperature model beat a simple forecast?

Across the full day, the historical benchmark had lower mean continuous ranked probability score (CRPS) than the frozen model (2.0412°F versus 2.2663°F, weighting dates equally). The model won on 85 of 279 dates.

On 208 of 279 mornings (06:00–12:00 Chicago time), the frozen model (M0) had lower CRPS than the same benchmark. It did so on just 3 evenings (18:00–24:00). By evening, the daily high has often already occurred, and the historical distribution puts much of its mass near zero remaining warming.

![Date-balanced forecast error in four Chicago time blocks](research/diagnostics/time_blocks.svg)

This exploratory comparison scores temperature forecasts. It cannot establish a trading return. Run `python3 -B research/diagnostics/time_blocks.py` to recompute the figure from [daily scores](research/diagnostics/daily_crps.csv). [Scoring method](research/diagnostics/README.md#time-of-day)

## Which forecasts met the 10 a.m. cutoff?

The Kalshi forecast comparison uses the NOAA archive’s `Last-Modified` timestamp to approximate when a forecast became public. On four of the 138 city-days, the selected forecast had an archive timestamp after 10 a.m. local time. The [correction table](research/v1/results/audits/v1_weather_timing_correction_rows.csv) lists the original forecast cycles and their replacements. The reported log losses use the corrected inputs. The 15 evaluation dates had already been examined when the correction was made.

## Studies and evidence

| Study | Design |
|---|---|
| [V1 · Forecast accuracy](research/v1/README.md) | Six-outcome conditional softmax models, rolling validation over 31 development dates and a three-day moving-block bootstrap |
| [V2 · Forecast revisions](research/v2/README.md) | Two response windows with 196 and 179 eligible revisions, respectively, and a pre-publication placebo for the later window |
| [V3 · Settlement conditions](research/v3/README.md) | Prospective quote collection and a retrospective comparison with daily highs recorded by the settlement source |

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

The [data policy](DATA_POLICY.md) describes the sources, limits on replication and internal review process.
