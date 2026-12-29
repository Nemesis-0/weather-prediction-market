# Forecast revisions and threshold support

These checks were developed after the original studies closed. They leave the original estimates, dates and stopping decisions in place.

## How much does one date matter?

From the repository root, `python3 -B research/diagnostics/weather_checks.py` uses the public [H2.1 contributions](../v2/results/market_reaction/v2_market_reaction_date_contributions.csv). For each date it subtracts that date's numerator and denominator from their totals before dividing. The full estimate is +0.029570, falling to +0.008130 without September 24. No dates are dropped from the primary estimate.

## Revision size and timing

Run `python3 -B research/diagnostics/window_checks.py` from the repository root. This calculation sums the event numerators and divides by the sum of the event denominators within each subset. The first window uses [H2.1 events](../v2/results/market_reaction/v2_market_reaction_event_metrics_1h.csv). The later window joins [H2.2 events](../v2/results/residual_assimilation/final_h22/v2_h22_primary_event_metrics.csv) to [forecast changes](../v2/results/residual_assimilation/v2_residual_events.csv) by date, city and cycle transition.

| Subset | First window, n | Slope | Later window, n | Slope |
|---|---:|---:|---:|---:|
| All revisions | 196 | +0.02957 | 179 | −0.02814 |
| Omit September 24 | 193 | +0.00813 | 176 | −0.02918 |
| Both changes at most 1°F in magnitude | 180 | +0.00859 | 164 | −0.03238 |
| At least one change above 1°F in magnitude | 16 | +0.11406 | 15 | −0.01131 |
| Same larger changes, omitting September 24 | 14 | +0.00350 | 13 | −0.00813 |

The [forecast archive](../v2/results/feasibility/v2_full_forecast_states.csv) has 184 unique cycle times after collapsing repeated station rows. The median delay to the AWS mirror timestamp was 76.3 minutes. On September 24, 2026, the 00, 06 and 12 UTC cycles lagged by 857.2, 571.9 and 250.2 minutes. The next 18 UTC cycle lagged by 43.15 minutes. The three included events that day share a 06 to 12 UTC transition. The mirror alone cannot date first availability on another feed.

The larger-revision result depends on two events from this date. These descriptive splits were chosen after inspecting the data. They change the event mix and cannot measure attenuation from rounding. That would require unrounded versions of the same fields with matching locations, issue times and valid times.

## What could a size parser change?

The [October 6 acceptance report](../v3/docs/study1_acceptance_pass_2026-10-06.md) summarizes a five-cycle check. Its archived run 2 log records the first exception category for each failed pair. The table uses the corresponding pre-freeze parser `v3_s1_prefreeze_acceptance_2`.

| Cycle | Eligible | Null or Boolean | Failed decimal conversion |
|---|---:|---:|---:|
| 1 | 13 | 19 | 0 |
| 2 | 13 | 19 | 0 |
| 3 | 12 | 19 | 1 |
| 4 | 12 | 19 | 1 |
| 5 | 12 | 19 | 1 |
| Total | 62 | 95 | 3 |

The parser read the price (field 86) and then the quantity (85) for each leg. A null or Boolean input would still fail if the only change were to allow correctly grouped integer quantities such as `7,520`. A failed conversion could also have come from a price or a different malformed string. A later check might still fail after the first error was fixed.

The possible gain is therefore **0 to 3 pair checks** out of 160. The number of underlying comma-formatted strings remains unknown. The default command sums the published table. Passing `--acceptance PATH` verifies the original run 2 summary against its digest and the five rows. No raw quotes are reconstructed. The frozen implementation and study status are unchanged.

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

Use the October 7, 2026 Chicago output of the [Study 2 economic screen](../v3/code/study2/economic_kill.py), generated after the model and support checks. A different session can have the same filename and row count. The [shared reader](screen_rows.py) checks the session window, identifiers, strike and side, the support flag and the quote inputs. Supported rows need the temperature state, probability bounds, ask, costs and `economic_margin`. The full set of required headers appears in `REQUIRED`.

Both commands expect 440 rows from 20 cycles, 22 contracts and 143 supported quotes. The original screen gives 78 positive margins. An unsupported file, a missing field or the wrong session stops the check. A valid screen with no positive margins reports zero. Run the offline tests without private data using `python3 -B research/diagnostics/test_screen_rows.py`.

The separate `python3 -B -m research.diagnostics.size_adapter` test uses synthetic quotes and the V3 dependencies. It does not start a session. See [Study 1 status](../v3/README.md).

## Replay of the settlement condition

Run `python3 -B research/diagnostics/window_checks.py --screen economic_screen_rows.csv` with the same local file. The calculation first reproduces every margin on the 143 rows that originally had an economic margin. It retains the original support mask, prices, fees and reserves. Given a previously displayed settlement high of 79°F, strict exceedance is already certain for strikes below 79°F. A strike of 79°F remains unresolved. The calculation changes the conservative side probability only for crossed strikes.

Positive margins fall from 78 to 2. The largest remaining value is $0.001624 per contract. The displayed high is a separate historical observation supplied to this replay. The station maximum in the CSV also equals 79°F, but cannot establish what the settlement page displayed. This single-session calculation does not estimate execution or profit.

## Time of day

The target is the final settlement-source high minus the running station high in °F. Each reference distribution uses the available states in the corresponding Chicago time block during training and calibration in 2024–25. For each validation date and block, average the continuous ranked probability scores (CRPS) over available states. Then give each date one vote. A win requires a strictly lower daily score. The four blocks cover the same 279 dates from January 1 to October 6, 2026.

| Chicago hours | States | M0 | Empirical | Days M0 wins |
|---|---:|---:|---:|---:|
| 00–06 | 2,820 | 3.9376 | 4.0313 | 178 |
| 06–12 | 3,348 | 2.9821 | 3.4178 | 208 |
| 12–18 | 3,348 | 1.1923 | 0.9491 | 108 |
| 18–24 | 3,348 | 1.2187 | 0.0787 | 3 |
| Full day | 12,864 | 2.2663 | 2.0412 | 85 |

The full-day calculation averages all available states within each date. The morning advantage therefore coexists with a higher full-day error. Matching the historical distribution by individual hour instead reduces its full-day CRPS to 1.9261°F. These comparisons were selected after examining the data. Adjacent dates can be dependent.

**Check the numbers without the original feeds.** The [daily scores](daily_crps.csv) contain one row per date and six-hour block, with the number of available states and three mean scores. They contain no individual observations or quotes. From the root, run

    python3 -B research/diagnostics/time_blocks.py
    python3 -B research/diagnostics/time_blocks.py --hourly

The [script](time_blocks.py) weights blocks by their available state counts within each date, then averages over dates. Against the hourly reference M0 wins 175 mornings, 3 evenings and 50 full days. The aggregate check cannot validate the underlying feeds.

**Rebuild the daily table.** With authorized copies of both Study 2 tables, the same program checks the UTC timestamp against the Chicago date and minute (Python 3.9+ with IANA time zone data), then checks the residual and split for each available validation state. It uses the stored M0 CRPS and recalculates the two empirical scores from 33,679 earlier states. The historical pools give equal weight to each available state within the relevant time bin. It compares all 1,116 rows with the published summary.

    python3 -B research/diagnostics/time_blocks.py model_ready_states.csv validation_predictions.csv
    python3 -B research/diagnostics/time_blocks.py model_ready_states.csv validation_predictions.csv --hourly
