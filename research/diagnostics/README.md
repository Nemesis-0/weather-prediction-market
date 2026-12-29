# Forecast revisions and threshold support

These checks were developed after the original studies closed. They leave the original estimates, dates and stopping decisions in place.

## How much does one date matter?

From the repository root, `python3 -B research/diagnostics/weather_checks.py` uses the public [H2.1 contributions](../v2/results/market_reaction/v2_market_reaction_date_contributions.csv). For each date it subtracts that date's numerator and denominator from their totals before dividing. The full estimate is +0.029570, falling to +0.008130 without September 24. No dates are dropped from the primary estimate.

## Does the same probability mean the same thing on both sides of the running high?

The target is the final WU high minus the running IEM/ASOS maximum. For each evening state, vary the threshold relative to the station high from −10 to +20°F by 1°F. Use the frozen empirical distribution of standardized residuals to compute the probability of strict exceedance. Within the 18:00–24:00 Chicago block and the [0.15, 0.20) probability bin, average within each event date first, then over dates.

| Threshold relative to running station high | State–threshold rows | Dates | Mean forecast | Observed exceedance |
|---|---:|---:|---:|---:|
| All | 1,704 | 279 | 17.45% | 6.84% |
| Below | 125 | 49 | 17.87% | 98.98% |
| At or above | 1,579 | 279 | 17.42% | 0.35% |

Rows can share a date, so the date counts overlap. Pooling hides large errors in opposite directions. With a sign split and the original 100-date minimum, 38 NO rows at 77–78°F would lose support. This is a diagnostic on the original screen, not a revised trading rule. The recorded residual is negative in 104 of 12,864 states and reaches −2°F. The station series alone cannot serve as an exact floor for WU.

## Forecast skill

On 279 validation dates from January 1 through October 6, 2026, date-balanced CRPS was **2.2663°F** for M0 and **2.0412°F** for a simpler empirical distribution. Lower is better. The comparator pools available residuals from 2024–25 within the same six-hour local block, giving equal mass to each historical state. Its CRPS is the mean absolute error against the empirical draws less half the mean pairwise distance. Both scores give each validation date equal weight. For the evening block alone the corresponding CRPS values are 1.2187°F and 0.0787°F. By evening most historical residuals in this block equal zero. M0's nominal 80% interval covered 77.48% of states, a row-weighted statistic. This comparison was added after seeing the results.

Historical METAR timestamps approximate availability. Backfilled WU values do not reconstruct each live page revision. The full time series and broker observations are outside the public checkout. With authorized local copies, pass these four paths in order.

```bash
python3 -B research/diagnostics/weather_checks.py --study2 \
  model_ready_states.csv validation_predictions.csv \
  calibration_standardized_residuals.csv economic_screen_rows.csv
```

The separate `python3 -B -m research.diagnostics.size_adapter` test uses synthetic quotes and the V3 dependencies. It does not start a session. See [Study 1 status](../v3/README.md).
