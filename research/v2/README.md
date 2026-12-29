# V2 — Market Responses to Forecast Revisions

Historical Kalshi prices and NOAA/NBM forecast revisions · [Final study report](results/final/V2_FINAL_CLOSURE.md)

## Question and contribution

When NOAA published a revised forecast, did market prices move toward the temperature outcomes that the revision made more likely?

The analysis measured how closely changes in the six market probabilities aligned with changes in forecast probabilities. These estimates describe associations. Hourly observations cannot identify the precise response time or establish causality.

## Historical reconstruction

| Component | Description |
|:--|:--|
| Venues and geography | Kalshi six-bucket daily-high-temperature contracts, NYC / Chicago / Denver |
| Weather data | NOAA/NBM NBS `TXN` and `XND`, timed by the AWS mirror’s `Last-Modified` field |
| Market data | Historical 60-minute candle snapshots mapped to six normalized probability buckets |
| Calendar | 46 consecutive dates |
| Reconstructed weather states | **552** |
| Sequential revision pairs | **414** |
| Pairs changing `TXN` and/or `XND` | **220** |

The historical scripts expect the original root-level `data/` and `results/` layout. The date-deletion check below uses only the published table. The analysis uses the AWS mirror's `Last-Modified` timestamp as a proxy for forecast availability. Publication through another channel may differ. Nominal model initialization time alone does not establish availability.

## Hypothesis and estimator

For event $i$, the weather revision is $\Delta q_i=q_{\mathrm{new},i}-q_{\mathrm{old},i}$, where each $q$ is a six-bucket weather-proxy vector computed using the *V1-frozen* transformation. A later normalized Kalshi midpoint movement $\Delta p_i$ is projected onto this direction:

$$
\widehat\beta=\frac{\sum_i \Delta q_i^\top\Delta p_i}{\sum_i\|\Delta q_i\|^2}.
$$

A positive estimate indicates price movement aligned with the weather revision in the chosen observation window. It is not itself a trading return.

## Two separately specified tests

### H2.1 — First recorded post-publication response

- **Population:** 196 clean weather-changing revision events.
- **Outcome:** normalized six-bucket probability-vector change between the frozen pre-publication state and the first recorded eligible post-publication state.
- **Estimate:** `β = +0.029570`.
- **Primary 3-day moving-block bootstrap 95% CI:** `[-0.012251, +0.084617]`.
- **Result:** no reliable positive first-window response established.

[Market-reaction study protocol](docs/v2_market_reaction_protocol.md) · [Published metrics](results/market_reaction/)

**Date sensitivity.** Three events on 24 September 2026 account for 74.1% of the signed net numerator and 5.86% of the denominator. Omitting that date changes the H2.1 slope from +0.029570 to +0.008130. Opposing signed contributions can cancel. This calculation is distinct from the denominator concentration check in H2.2. [Recompute each omission](../diagnostics/README.md#how-much-does-one-date-matter).

### H2.2 — Later-window directional association

- **Population:** 179 events across 45 dates containing eligible events, analyzed within a fixed 46-calendar-day bootstrap calendar.
- **Weather signal:** revision vector $\Delta q$ constructed without looking at market outcomes.
- **Primary outcome:** `p_POST2 − p_POST1`—the later observed market movement, *not* the immediate pre-to-post change.
- **Estimate:** `β = −0.02813775`.
- **Primary 3-day moving-block bootstrap 95% CI:** `[-0.07276015, +0.03359751]`.
- **Result:** no reliable positive later-window association; the negative estimate does not establish a reversal.

The first- and later-window tests are not interchangeable, and H2.2's endpoint was fixed before valid result inspection.

[Later-window estimates and intervals](results/residual_assimilation/final_h22/v2_h22_final_statistics.csv) · [Compare both windows](../diagnostics/README.md#revision-size-and-timing)

## Falsification and sensitivity checks

| Diagnostic | Estimate | 3-day 95% CI | Why it matters |
|:--|--:|:--|:--|
| Exact pre-publication placebo | `−0.01851410` | `[-0.06127073, +0.01472115]` | Tests whether directional movement is already present before the eligible study window |
| Unnormalized raw-midpoint later-window projection | `−0.02898768` | `[-0.07426099, +0.03362353]` | Checks that the result is not driven by per-snapshot probability normalization |

Further diagnostics examined spread/price-mass changes, time offsets, date concentration, and 1-/7-day alternative bootstrap blocks. These were interpretation checks, **not alternate primary estimands**.

### Important timing limitation

Because the historical market source uses **60-minute candles**, POST1 and POST2 cannot be read as exact +60 and +120 minute quotes. H2.2's recorded POST1 median offset was approximately **+85 minutes**, and POST2's approximately **+145 minutes** from the timestamps on the AWS mirror.

The integer forecast fields also limit resolution. Both `TXN` and `XND` changed by at most 1°F in absolute value in 180/196 first-window events and 164/179 later-window events. These account for 80.11% and 79.89% of the respective projection denominators. Estimating the effect of rounding would require unrounded forecasts for the same targets and release times.

**Sensitivity to timing and revision size.** Among the 16 first-window revisions with a change larger than 1°F in either field, the slope was +0.11406. Excluding September 24 leaves 14 such events and a slope of +0.00350. The later-window slope across all revision sizes barely moved when that date was excluded (−0.02814 to −0.02918). [Compare windows on the published event tables](../diagnostics/README.md#revision-size-and-timing).

## Final conclusion

The confidence intervals for both observation windows included zero. The 179 later-window events occurred on 45 dates. The bootstrap retained all 46 calendar dates to preserve the spacing between observations.

## Research artifacts

| Resource | Location |
|:--|:--|
| Final scientific interpretation | [Final study report](results/final/V2_FINAL_CLOSURE.md) |
| Conceptual hypothesis | [Hypothesis design](docs/v2_hypothesis_design.md) |
| Data/timing feasibility | [Feasibility protocol](docs/v2_feasibility_protocol.md) · [Feasibility results](results/feasibility/) |
| H2.1 test | [Market reaction protocol](docs/v2_market_reaction_protocol.md) · [Results](results/market_reaction/) |
| H2.2 test | [Residual-assimilation protocol](docs/v2_h2_2_residual_assimilation_protocol.md) · [Results and freeze records](results/residual_assimilation/) |
| Code | [Study scripts](code/) |

**Reproduction boundary:** historical market/weather raw data are not distributed; all public result tables and frozen historical protocols are retained. See [Data Policy](../../DATA_POLICY.md).

[← Project overview](../../README.md) · [Research index](../README.md)
