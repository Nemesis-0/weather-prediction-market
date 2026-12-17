# V3 — Observed temperatures and ForecastEx contract prices

Study 1 ended before confirmatory data collection. Study 2 examined how temperatures already observed at the settlement station affected quoted opportunities.

[Summary of the weather studies, October 8, 2026](docs/weather_alpha_domain_closure_20261008.md)

## Research question

The first two studies used historical prices. For V3, I collected quotes prospectively and examined the conditions under which a trader could act on them.

> After accounting for fees and contract rules, do quoted prices still look favorable given the temperatures already observed at the time of each quote?

The study used **IBKR / ForecastEx** instrument discovery, quote and settlement-rule auditing, and read-only market observation. This is a different venue/context from the earlier historical Kalshi dataset and **not a record of real executed trades**.

## Data and contract-integrity infrastructure

V3's research pipeline addressed:

1. **Contract identity:** exchange/conid, underlying event, threshold, comparator, trading window, payout and the precise settlement-source definition.
2. **Market state:** broker-observed YES/NO bid/ask, available displayed size, delivery mode and observation time.
3. **Clock semantics:** local wall and monotonic receive times, documented broker timestamps, request latency, stale or delayed feeds, and independent quote alignment.
4. **Economic interpretation:** actual buyable asks and sizes rather than midpoints, explicit fees/reserves, and the distinction between a quote and a realized fill.
5. **Research records** include study configurations, observation logs, checksums, daily counts, and internal review notes.

[IBKR capability audit](docs/api_capability_audit.md) · [Read-only API code](code/ibkr/) · [Public schemas](schemas/)

## Study 1 — Structural consistency across adjacent thresholds

### Hypothesis

For nested daily-high-temperature thresholds, an appropriately selected lower-threshold YES plus higher-threshold NO can have a guaranteed logical payoff **only if** the contract definitions and settlement treatments are truly compatible. Apparent mispricing is irrelevant unless both legs are actually buyable with adequate size and the conservative total cost is below the guaranteed payout.

### Final frozen design

| Dimension | Design |
|:--|:--|
| Universe | Eligible adjacent ForecastEx threshold pairs satisfying semantic constraints |
| Observation protocol | **30-second nominal cadence**, simultaneous two-conid requests within specified sessions |
| Revalidation | Two consecutive globally valid observations of the same pair, 25–35 seconds apart |
| Quote eligibility | Whole-cent executable asks (`$0.01`–`$0.99`) and integer ask size at least 1; structurally invalid feeds excluded |
| Economics | Higher ask across confirmation polls, exchange fees, tick/slippage reserves and conservative funding stress |
| Proposed qualification | Rounded total conservative two-leg cost at most `$0.99` |
| Intended primary endpoint | Fraction of **30 planned dates** with at least one qualifying revalidated basket; date is the unit, not each pair/tick |
| Controls | Protocol fixed before collection, restricted access to results, and checks on data completeness |

**Crucial status:** strategy-blind shakedown, remediation, acceptance and final pre-D0 freeze were completed, but **the 30-date confirmatory collection did not begin**. The design above is a preserved *protocol*, **not a set of realized findings**.

[Frozen confirmatory protocol](docs/study1_final_frozen_protocol.md) · [Pre-D0 acceptance](docs/study1_acceptance_pass_2026-10-06.md) · [Implementation](code/study1/)

## Study 2 — Settlement-aware intraday weather nowcasting

### Hypothesis

A point-in-time weather-observation model for **KMDW** might identify a probability difference from executable ForecastEx asks that remains positive after uncertainty and costs.

The first admissible economic screen contained:

| Initial quote screening | Rows |
|:--|--:|
| Total quote rows | 440 |
| Supported economic rows | 143 |
| Apparent positive conservative-margin rows | 78 |
| Supported nonpositive rows | 65 |
| Model-data-insufficient rows | 77 |
| Invalid executable-quote rows | 220 |

The model omitted the highest temperature already reported that day by the settlement source. For example, the station had recorded 79°F before a quote on whether the high would exceed 78°F. This check ruled out **76 of 78** apparent positive margins. The largest remaining margin was approximately **$0.001624 per contract**.

I applied this diagnostic to the same quotes that prompted the investigation. The two remaining observations provide no independent test of profitability.

[Study 2 report](docs/study2_closure.md) · [M0 and evaluation code](code/study2/) · [Historical-data limitations](docs/study2_historical_backfill_contract.md)

## Separate structural and market-mechanics evidence

A subsequent fast structural/timing screen did not produce any **PROMOTE** candidate among the completed deterministic guaranteed-payoff mechanisms. An observed ForecastEx paired-book property also showed that YES and NO top-of-book fields are **mirrored**, rather than freely independent liquidity:

- `Ask_Y + Bid_N = $1.00`
- `Ask_N + Bid_Y = $1.00`

The overnight diagnostic sample recorded **67/67** valid paired observations as mirror-consistent; it was static over a short inactive-window diagnostic. This does not establish that active daytime order books lack opportunities. It does establish why naive YES/NO double-counting is unsafe.

[Summary of the weather studies](docs/weather_alpha_domain_closure_20261008.md)

## Scientific interpretation

V3 found several ways **apparent** opportunity can fail before or after modeling:

- An event outcome can already be constrained by the **official settlement-source state** even if a model based on fewer observations still assigns uncertainty.
- A mirrored YES/NO quote is not a second independent bid/ask queue.
- A mathematically consistent static basket is not a feasible arbitrage if the legs cannot be bought under synchronized, after-cost conditions.
- A protocol completed before D0 is **not** evidence that the confirmatory experiment was run.
- An archived model's past feature support is not automatically a valid point-in-time feature set for a new venue or product.

The weather studies concluded on October 8, 2026. The observations do not establish a profitable trading strategy.

## Code and reading guide

| Resource | Content |
|:--|:--|
| [Final study report](docs/weather_alpha_domain_closure_20261008.md) | Final conclusion across V1/V2/V3 weather mechanisms |
| [Study 1 frozen protocol](docs/study1_final_frozen_protocol.md) | Exact planned structural consistency design, including endpoint and health rules |
| [Study 2 report](docs/study2_closure.md) | Detailed settlement-state discovery and economic feasibility assessment |
| [IBKR API audit](docs/api_capability_audit.md) | What the broker interface could and could not establish |
| [V3 read-only CLI](code/cli/) | Capability checks, study collectors and historical research utilities |
| [Research code](code/) · [configurations](configs/) · [schemas](schemas/) · [tests](tests/) | Public implementation and deterministic test coverage |

To run the deterministic suite from the repository root:

```bash
python -m pytest -q research/v3/tests
```

Original private broker sessions, raw streams, source archives, and account material are **not included**. The historical freeze files are preserved, and [Data Policy](../../DATA_POLICY.md) documents the public/private boundary.

[← Project overview](../../README.md) · [Research index](../README.md)
