# Research studies and scientific record

The [project overview](../README.md) summarizes the comparisons. Each study has its own data, code and protocol.

| Research question | Comparison |
|---|---|
| [Do forecasts add information beyond prices?](v1/README.md) | On 15 test dates, adding NOAA forecasts to the fitted Kalshi model gave no clear improvement. |
| [How did prices respond to revisions?](v2/README.md) | The early and later windows contained 196 and 179 eligible revisions. Neither showed a clear positive directional response. |
| [Which apparent price differences survived a settlement check?](v3/README.md) | In one Chicago session, conditioning on a recorded high left 2 of 78 positive modeled margins. The separate threshold consistency study ended before confirmatory collection began. |

## Reading paths

[Public diagnostics](diagnostics/README.md) cover the effect of dropping a date, the timing of forecast releases and distributional forecasts across Chicago hours.

**Original specifications and evidence**

- V1: [predictive model specification](v1/docs/model_specification_pre_weather_results.md), [corrected scientific closure](v1/results/final/V1_FINAL_CLOSURE.md).
- V2: [market-reaction protocol](v2/docs/v2_market_reaction_protocol.md), [later-window protocol](v2/docs/v2_h2_2_residual_assimilation_protocol.md), [final closure](v2/results/final/V2_FINAL_CLOSURE.md).
- V3: [structural pre-D0 protocol](v3/docs/study1_final_frozen_protocol.md), [settlement-aware Study 2 closure](v3/docs/study2_closure.md), [domain closure](v3/docs/weather_alpha_domain_closure_20261008.md).

**Implementation** · [V1 code](v1/code/), [V2 code](v2/code/), [V3 code and tests](v3/README.md#code-and-reading-guide), and [cross-study historical components](shared/README.md).

## Interpretation boundaries

- A better probability forecast does not by itself establish an executable trade.
- A directional association does not establish causation or a replicable economic edge.
- The V3 Study 1 protocol was frozen before D0, but confirmatory collection **did not start**.
- V1/V2 raw data are not fully distributed; public tables, frozen records and code are available under their respective study directories.
- No real-money profitability is claimed by the closed V1–V3 research program.

For data-source provenance and reproducibility limits, see the [Data Policy](../DATA_POLICY.md). Historical repository-path migration and freeze-compatibility evidence remain available in the [technical migration record](REORGANIZATION.md), separate from the scientific overview.
