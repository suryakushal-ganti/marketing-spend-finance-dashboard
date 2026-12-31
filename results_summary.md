# Fictional results summary

All data is fictional (seed 27). Assumptions: gross margin 70%; annual retention Webinars 86%, Search Ads 82%, Partners 80%, Organic 84%, Social Ads 74%; simulator elasticity 0.85.

## Channel efficiency, funnel and unit economics

| Channel | Spend (INR) | Leads | Qualified | Deals | Revenue (INR) | Cost/qualified (INR) | ROAS | Qual rate | Close rate | CAC (INR) | LTV 3yr (INR) | LTV:CAC | Payback (mo) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Webinars | 996,427 | 655 | 196 | 53 | 7,501,022 | 5,084 | 7.53x | 29.9% | 27.0% | 18,801 | 257,543 | 13.70x | 2.3 |
| Search Ads | 704,391 | 391 | 152 | 40 | 4,033,750 | 4,634 | 5.73x | 38.9% | 26.3% | 17,610 | 175,940 | 9.99x | 3.0 |
| Partners | 784,747 | 457 | 138 | 29 | 3,656,036 | 5,687 | 4.66x | 30.2% | 21.0% | 27,060 | 215,328 | 7.96x | 3.7 |
| Organic | 60,101 | 49 | 18 | 2 | 276,141 | 3,339 | 4.59x | 36.7% | 11.1% | 30,050 | 246,031 | 8.19x | 3.7 |
| Social Ads | 473,274 | 285 | 102 | 19 | 1,921,874 | 4,640 | 4.06x | 35.8% | 18.6% | 24,909 | 161,976 | 6.50x | 4.2 |

Total fictional spend: INR 3,018,940. Total fictional revenue: INR 17,388,823. Blended ROAS: 5.76x. Funnel: 1,837 leads -> 606 qualified (33.0%) -> 143 deals (23.6% close rate). Blended CAC: INR 21,111.

## Monthly acquisition cohorts

| Cohort | Spend (INR) | Leads | Qualified | Deals | Revenue (INR) | ROAS | CAC (INR) | Qual rate | Close rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-07 | 591,474 | 300 | 111 | 30 | 2,894,807 | 4.89x | 19,716 | 37.0% | 27.0% |
| 2026-08 | 533,721 | 265 | 91 | 23 | 2,558,644 | 4.79x | 23,205 | 34.3% | 25.3% |
| 2026-09 | 484,826 | 292 | 88 | 17 | 2,588,832 | 5.34x | 28,519 | 30.1% | 19.3% |
| 2026-10 | 452,219 | 361 | 123 | 29 | 4,067,550 | 8.99x | 15,594 | 34.1% | 23.6% |
| 2026-11 | 578,740 | 354 | 102 | 27 | 3,364,053 | 5.81x | 21,435 | 28.8% | 26.5% |
| 2026-12 | 377,960 | 265 | 91 | 17 | 1,914,937 | 5.07x | 22,233 | 34.3% | 18.7% |

## Anomalies (12 flags: >=75% from channel median)

- 2026-08 Social Ads spend: INR 208,492 vs channel median INR 57,924 (+260%)
- 2026-08 Partners ROAS: 12.47x vs channel median 4.64x (+169%)
- 2026-11 Organic cost/qualified: INR 10,762 vs channel median INR 4,152 (+159%)
- 2026-07 Search Ads spend: INR 209,999 vs channel median INR 97,810 (+115%)
- 2026-10 Search Ads ROAS: 8.83x vs channel median 4.47x (+98%)
- 2026-11 Social Ads cost/qualified: INR 8,204 vs channel median INR 4,282 (+92%)
- 2026-09 Organic cost/qualified: INR 7,911 vs channel median INR 4,152 (+91%)
- 2026-11 Partners cost/qualified: INR 10,046 vs channel median INR 5,305 (+89%)
- 2026-07 Partners cost/qualified: INR 9,927 vs channel median INR 5,305 (+87%)
- 2026-07 Social Ads ROAS: 6.27x vs channel median 3.46x (+81%)
- 2026-09 Social Ads ROAS: 6.16x vs channel median 3.46x (+78%)
- 2026-07 Webinars ROAS: 1.99x vs channel median 8.50x (-77%)

## Budget simulator example (budget-neutral)

Move 20% of Social Ads spend (INR 94,655) into Webinars, diminishing returns (elasticity 0.85): projected qualified 604 (base 606), deals 144.0 (base 143), revenue INR 17,658,287 (base INR 17,388,823), ROAS 5.85x (base 5.76x).

## Funnel quality (Wilson 95% intervals)

| Channel | Qual rate | 95% CI | Close rate | 95% CI | Cost/qualified (INR) |
|---|---:|---|---:|---|---:|
| Organic | 36.7% | 24.7%-50.7% | 11.1% | 3.1%-32.8% | 3,339 |
| Search Ads | 38.9% | 34.2%-43.8% | 26.3% | 20.0%-33.8% | 4,634 |
| Social Ads | 35.8% | 30.4%-41.5% | 18.6% | 12.3%-27.3% | 4,640 |
| Webinars | 29.9% | 26.5%-33.5% | 27.0% | 21.3%-33.7% | 5,084 |
| Partners | 30.2% | 26.2%-34.6% | 21.0% | 15.0%-28.6% | 5,687 |

## Budget Optimizer (same INR total, floors 50%, caps 200% / Organic 150%)

Elasticity = log-log fit of qualified on spend (6 months/channel), clamped to [0.35, 0.90]; raw fit and R2 shown so the clamp is visible.

| Channel | Elasticity raw | R2 | Used | Current (INR) | Optimal for qualified (INR) | Change |
|---|---:|---:|---:|---:|---:|---:|
| Search Ads | 1.25 | 0.84 | 0.90 | 704,391 | 1,163,196 | +65% |
| Social Ads | 0.90 | 0.67 | 0.90 | 473,274 | 721,637 | +52% |
| Webinars | 1.05 | 0.73 | 0.90 | 996,427 | 651,684 | -35% |
| Partners | 0.40 | 0.20 | 0.40 | 784,747 | 392,374 | -50% |
| Organic | 1.44 | 0.52 | 0.90 | 60,101 | 90,050 | +50% |

Qualified-objective optimum: 652 qualified (current 606, +46), 151.6 deals (current 143), revenue INR 17,433,306 (current INR 17,388,823). Elasticity scenario band (+/-0.15): qualified gain +38 to +46. Maximising qualified volume barely moves revenue -- objective choice is a leadership decision, not a modelling detail.
- deals-objective optimum: 641 qualified, 158.8 deals, revenue INR 18,776,142 (+8.0% vs current); caps bind, so treat as direction, not a one-step prescription.
- revenue-objective optimum: 620 qualified, 154.5 deals, revenue INR 20,199,476 (+16.2% vs current); caps bind, so treat as direction, not a one-step prescription.

## Attribution sensitivity (ROAS is not incremental)

Last-touch = observed. First-touch proxy = revenue redistributed by lead-origin share (stated assumption; no journey data in this set). Linear = mean. None of these proves the spend caused the revenue.

| Channel | Last-touch ROAS | First-touch ROAS | Linear ROAS | Model spread |
|---|---:|---:|---:|---:|
| Webinars | 7.53x | 6.22x | 6.88x | 17% |
| Search Ads | 5.73x | 5.25x | 5.49x | 8% |
| Partners | 4.66x | 5.51x | 5.09x | 18% |
| Organic | 4.59x | 7.72x | 6.16x | 68% |
| Social Ads | 4.06x | 5.70x | 4.88x | 40% |

Holdout sizing: detecting a +10% relative lift in qualification rate (33.0% baseline, 80% power, alpha 0.05) needs 3,265 leads per arm -- about 640 days at the current 10.2 leads/day. Underpowered at this volume: pool channels, accept a larger minimum detectable effect, or run a geo split on a bigger base. Do not call an underpowered test 'no effect'.

## Incrementality readout (modelled +20% step -- not a run holdout)

What the next +20% of spend is modelled to add per channel, under the fitted clamped elasticity. Incremental ROAS prices only the extra spend; reported ROAS is the attributed average. Band = elasticity +/-0.15. Decision rule: Scale only if the pessimistic band end clears 4.03x (70% of blended reported ROAS 5.76x) with attribution spread under 25%; Cut if even the optimistic end stays under 2.88x (half of blended); otherwise Hold and buy proof first. This is a modelled pre/post-style read, not causal proof -- the holdout sizing above is the real test.

| Channel | Reported ROAS | Incremental ROAS (band) | Lift at +20% spend | Incremental CAC (INR) | Confidence | Decision |
|---|---:|---:|---|---:|---|---|
| Webinars | 7.53x | 6.71x (5.52-7.12x) | +35 qualified, +9.5 deals, +INR 1,337,580 (+17.8%) on +INR 199,285 | 21,086 | Moderate -- some model disagreement; stage the move | Scale |
| Search Ads | 5.73x | 5.11x (4.20-5.41x) | +27 qualified, +7.1 deals, +INR 719,297 (+17.8%) on +INR 140,878 | 19,751 | Higher -- models agree and the response fit is strong | Scale |
| Organic | 4.59x | 4.10x (3.37-4.34x) | +3 qualified, +0.4 deals, +INR 49,241 (+17.8%) on +INR 12,020 | 33,704 | Very low -- attribution models disagree by 68%; ranking could flip | Hold |
| Social Ads | 4.06x | 3.60x (2.96-3.84x) | +18 qualified, +3.4 deals, +INR 340,916 (+17.7%) on +INR 94,655 | 28,084 | Low -- attribution disagreement (40%) is larger than the ranking gap | Hold |
| Partners | 4.66x | 1.75x (1.07-2.44x) | +10 qualified, +2.2 deals, +INR 273,951 (+7.5%) on +INR 156,949 | 72,227 | Low -- weak response fit (R2 0.20); direction only | Cut |

Readout verdict: Scale Webinars and Search Ads in staged ~20% steps (re-measure after each); Hold Social Ads and Organic -- attribution disagreement is too large to scale on ROAS alone, so run/pool a holdout first; Cut Partners toward its 50% optimizer floor -- even the optimistic incremental band cannot clear half of blended ROAS. Same direction as the Budget Optimizer, now priced incrementally.

## Anomaly actions (severity / owner / pause-investigate-scale)

- 2026-08 Social Ads spend (+260%): Critical - Investigate - owner Paid Social Lead; check: budget push / flighting change; auction price spike; tracking or invoice double-count.
- 2026-08 Partners ROAS (+169%): Critical - Investigate, then scale - owner Partnerships Lead; check: one or two large deals in a small month; deal pulled forward / attribution timing; genuinely better cohort quality.
- 2026-11 Organic cost/qualified (+159%): Critical - Pause - owner Content Lead; check: targeting / audience drift; creative fatigue; qualification bar or routing changed.
- 2026-07 Search Ads spend (+115%): High - Investigate - owner Paid Search Lead; check: budget push / flighting change; auction price spike; tracking or invoice double-count.
- 2026-10 Search Ads ROAS (+98%): Medium - Investigate, then scale - owner Paid Search Lead; check: one or two large deals in a small month; deal pulled forward / attribution timing; genuinely better cohort quality.
- 2026-11 Social Ads cost/qualified (+92%): Medium - Investigate - owner Paid Social Lead; check: targeting / audience drift; creative fatigue; qualification bar or routing changed.
- 2026-09 Organic cost/qualified (+91%): Medium - Investigate - owner Content Lead; check: targeting / audience drift; creative fatigue; qualification bar or routing changed.
- 2026-11 Partners cost/qualified (+89%): Medium - Investigate - owner Partnerships Lead; check: targeting / audience drift; creative fatigue; qualification bar or routing changed.
- 2026-07 Partners cost/qualified (+87%): Medium - Investigate - owner Partnerships Lead; check: targeting / audience drift; creative fatigue; qualification bar or routing changed.
- 2026-07 Social Ads ROAS (+81%): Medium - Investigate, then scale - owner Paid Social Lead; check: one or two large deals in a small month; deal pulled forward / attribution timing; genuinely better cohort quality.
- 2026-09 Social Ads ROAS (+78%): Medium - Investigate, then scale - owner Paid Social Lead; check: one or two large deals in a small month; deal pulled forward / attribution timing; genuinely better cohort quality.
- 2026-07 Webinars ROAS (-77%): Medium - Pause - owner Webinar Lead; check: deals slipped to the next month; weak cohort quality; spend continued after demand dropped.

## Forecast with prediction interval + backtest (do not budget on this alone)

| Series | Next-month point | 95% prediction interval | R2 | Backtest MAPE |
|---|---:|---|---:|---:|
| Spend (INR) | 406,645 | 140,171 to 673,119 | 0.40 | 22% |
| Qualified leads | 98 | 40 to 156 | 0.02 | 22% |
| Deals | 19.7 | 0.0 to 42.6 | 0.14 | 43% |
| Revenue (INR) | 2,797,697 | 0 to 5,941,217 | 0.01 | 53% |

Backtest: rolling origin, train on 3+ months, predict Oct-Dec 2026. Revenue MAPE above 50% and R2 near zero mean the trend carries almost no information -- plan on unit economics and the optimizer, collect more months, then forecast.

Method: budget follows qualified pipeline and unit economics (CAC, LTV:CAC, payback), not raw lead volume. Fictional demo only.
