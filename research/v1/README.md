# V1 — Weather Forecasts and Market Probabilities

Historical Kalshi markets for daily high temperatures · [Final study report](results/final/V1_FINAL_CLOSURE.md)

## Question and contribution

At **10:00 AM local time**, does publicly available NOAA/NBM `TXN`/`XND` forecast information provide **incremental predictive or economic value** beyond the probability distribution already implied by the Kalshi market?

This is an incremental-information experiment, not a general test of the value of numerical weather prediction. The central comparison is **M2 (Market + Weather) vs. M0 (Market-only)**, evaluated at a fixed information time with a fixed model family.

## Research design

| Element | Frozen specification |
|:--|:--|
| Markets | Daily maximum-temperature, six mutually exclusive ordered buckets |
| Cities | New York City, Chicago, Denver |
| Historical coverage | 46 dates; 138 city-day events; 828 bucket contracts |
| Decision time | 10:00 AM **local** per market |
| Statistical unit | One six-outcome city-day; all six buckets modeled jointly |
| Primary metric | Multiclass log loss, summarized by calendar date |
| Secondary metric | Multiclass Brier score |
| Model-selection procedure | Rolling-origin development, common L2 grid, no evaluation-data tuning |
| Economic checks | Frozen historical trade-selection/cost rules and adverse-execution scenarios |
| Uncertainty | Date-aware moving-block bootstrap; primary 3-day blocks |

### Features and models

Let $m_{ij}$ be the normalized market midpoint probability for bucket $j$ of city-day $i$, and let $w_{ij}$ be a weather-derived proxy probability.

The proxy transforms NBM `TXN` and `XND` into six bucket masses using a latent Gaussian CDF. This is a **feature-engineering proxy**, not a claim about the true settlement distribution.

The fitted logits share ordered-bucket intercepts and an L2-regularized conditional-softmax architecture:

- **M0 — Market-only:** bucket intercept + coefficient on `log(market probability)`.
- **M1 — Weather-only:** bucket intercept + coefficient on `log(weather proxy probability)`.
- **M2 — Market + Weather:** both terms, with the same model family.

The common regularization grid was `0.001, 0.01, 0.1, 1, 10`. Development used rolling-origin fitting on earlier dates and next-date prediction; the final evaluation was not used for model selection.

**Frozen specification:** [Predictive Model Specification](docs/model_specification_pre_weather_results.md) · [Development Protocol](docs/historical_development_protocol.md) · [Historical Evaluation Protocol](docs/historical_holdout_freeze.md)

### Publication-time validity

A model cycle identifies when a forecast was initialized. The [timing audit for all 138 city-days](results/audits/v1_noaa_publication_timing_census.csv) uses the NOAA archive’s S3 `Last-Modified` timestamp as a proxy for public availability. The archive does not establish when a trader first saw a forecast.

Four original forecasts had timestamps after the 10 a.m. local cutoff. Each was replaced with the latest eligible forecast. The cities, dates, model family, selection grid, scoring and execution rules stayed fixed.

The final audit found no remaining forecast or market snapshot beyond its cutoff. Because the outcomes had already been inspected, the 15 evaluation dates constitute a **corrected historical evaluation**. The [corrected manifest](results/audits/v1_final_corrected_manifest.txt) identifies the files behind these estimates.

[Timing correction protocol](docs/v1_source_timing_correction_protocol.md) · [Point-in-time implementation audit](docs/v1_point_in_time_implementation_audit.md)

## Results

### Corrected historical predictive comparison

| Model | Multiclass log loss | Role |
|:--|--:|:--|
| M0 | `1.0115` | Fitted market baseline |
| M1 | `1.5413` | Weather proxy only |
| M2 | `1.0259` | Market and weather proxy |
| Raw normalized market | `0.9752` | Descriptive market-price comparator |

Primary contrast: **M2 − M0 calendar-date mean log-loss difference = `+0.0144`**; 3-day moving-block bootstrap **95% CI `[-0.0376, +0.0863]`**. Negative would favor M2. The interval crosses zero, so the experiment did not establish incremental predictive value from the static weather proxy.

### Corrected historical economic comparison

| Scenario | M0 total PnL | M2 total PnL |
|:--|--:|--:|
| Frozen baseline historical evaluation | `+$0.42` | `+$0.48` |
| One-cent adverse execution | About `$0.00` | `+$0.05` |
| Two-cent adverse execution | `−$0.42` | `−$0.37` |

The baseline **M2 − M0 PnL difference was only `+$0.06` total**, and the date-block uncertainty around the economic difference included zero. These simulated historical execution scenarios are **not evidence of actual fills or live profitability**.

## Interpretation

Adding NBM forecast features to the 10 a.m. market model did not reliably improve probability scores or simulated returns in the corrected evaluation.

The evaluation covers 15 dates in three cities. Its findings apply to this forecast representation, observation time, and sample.

## Research artifacts

| Resource | Location |
|:--|:--|
| Final records | [Freeze manifest](results/final/V1_FINAL_MANIFEST.txt) |
| Model specification | [Frozen conditional-softmax specification](docs/model_specification_pre_weather_results.md) |
| Predictive and economic code | [Modeling and evaluation code](code/modeling/) |
| Additional original methods | [V1 protocols](docs/) |
| Published final tables | [Final results](results/final/) |

Full historical reconstruction requires untracked raw inputs under `data/` and local outputs under `results/` at the repository root. The [data policy](../../DATA_POLICY.md) describes the limits of the public archive.

### Rebuild the corrected tables

From the repository root, run `python -m research.v1.rebuild_corrected` with
`market_panel_preclose.csv` and the corrected `weather_panel_primary.csv` in
`data/processed/`. These inputs are not distributed. The [rebuild script](rebuild_corrected.py)
uses a temporary directory and writes the five comparison files to
`results/corrected_historical/final/`, leaving the published tables untouched.

The [master builder](../shared/code/market/build_modeling_master.py) assigns all three cities
to development through September 13, 2026 (93 city-days) and to evaluation from
September 14 through 28 (45 city-days). It carries the timing fields into both tables.
The export labels the same 15 dates `corrected_historical_evaluation` in the economic
tables. The original calculations use `historical_holdout` internally.
Run `python -m pytest -q research/v1/tests` to test the split and export with synthetic inputs.

[← Project overview](../../README.md) · [Research index](../README.md)
