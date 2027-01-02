# Channel Performance Dashboard

![Channel Performance Dashboard — verdict-first budget decision engine (fictional demo data)](assets/thumbnail.png)

**Live demo:** https://suryakushal-ganti.github.io/marketing-spend-finance-dashboard/
**Repo:** https://github.com/suryakushal-ganti/marketing-spend-finance-dashboard
**Portfolio:** https://suryakushal.com

A clean-room portfolio project by **Surya Kushal Ganti**. Not which
channel performed — **where the next ₹10 lakh should go, what it returns,
and how sure we are.** It is a budget decision engine: constrained
allocation by marginal return, attribution disagreement shown instead of
hidden, and a forecast that publishes its own error rate.

> **All data in this project is fictional.** It is generated deterministically
> in `analysis.py` (seed 27). No company code, data, URLs, internal cost
> figures or customer records are used anywhere.

## For recruiters — 30-second snapshot

- **Verdict first:** same ₹30.19L reallocated by marginal return yields
  +46 qualified leads (+7.6%) at the qualified optimum, but revenue
  barely moves; optimising for revenue instead models +₹28.11L (+16.2%)
  by concentrating on Webinars until caps bind. The objective is the
  decision — the dashboard makes leadership choose it explicitly.
- **Named problem:** the Partners marginal trap — 26% of spend, weakest
  fitted elasticity (0.40), marginal ROAS 1.85x vs Webinars 6.78x.
  Average ROAS hides this; marginal return exposes it.
- **What I built:** a reproducible Python analysis plus an 11-page
  interactive dashboard — funnel quality with Wilson intervals, CAC /
  LTV / payback, cohorts, forecast with prediction intervals and MAPE
  backtest, budget simulator, **constrained Budget Optimizer**,
  **Incrementality** (attribution models, scale/hold/cut readout +
  holdout power calculator),
  anomaly-to-action flags and channel drilldown.
- **Why it matters:** judging channels by raw leads misallocates budget.
  Judging by cost per *qualified* lead and return on ad spend moves money
  toward channels that create pipeline, not just clicks.
- **Proof it works:** one command regenerates the exact same dataset and
  results every time (fixed seed); `python3 -m unittest test_dashboard`
  runs 20 unit tests over every formula; assertions fail loudly if any
  headline number drifts. One currency (INR), one source (seed 27) —
  site, `analysis.py`, `results_summary.md` and this README all reconcile
  to spend INR 3,018,940, revenue INR 17,388,823, ROAS 5.76x,
  606 qualified, 143 deals, CAC INR 21,111.
- **Skills shown:** Python, JavaScript, data modelling, funnel metrics,
  channel finance (CPQL, ROAS, CAC, LTV, payback), cohort and anomaly
  analysis, clear reporting for non-technical readers.
- **Try it in 1 minute:** `python3 analysis.py` — no dependencies.

## Problem

Channel teams often report leads and spend separately, so a channel that
generates many cheap, unqualified leads looks better than a channel that
generates fewer, sales-ready ones. Finance then cannot tell which spend
actually returns revenue. This project joins spend -> leads -> qualified
leads -> deals won -> revenue per channel and ranks channels on efficiency,
not volume.

## Features

- Deterministic fictional dataset: 6 months x 5 channels (Search Ads,
  Social Ads, Webinars, Partners, Organic) with spend, leads, qualified
  leads, deals won and revenue
- Per-channel rollup: total spend, leads, qualified leads, deals, revenue
- **Cost per qualified lead** (spend / qualified leads) per channel
- **ROAS** (revenue / spend) per channel, ranked best to worst
- Blended totals and blended ROAS across all channels
- **Funnel**: leads -> qualified -> deals, qualification / close /
  lead-to-deal rates per channel (33.0% qualify, 23.6% close overall)
- **Unit economics**: CAC, average contract value, 3-year gross-margin
  LTV, LTV:CAC and CAC payback months, with margin/retention assumptions
  stated openly (70% margin; retention 74-86% by channel, fictional)
- **Monthly acquisition cohorts**: each month's spend, funnel, ROAS and
  CAC, heat-mapped (Oct 2026 best at 8.99x ROAS; Sep 2026 weakest CAC)
- **Budget simulator**: per-channel sliders and presets with diminishing
  returns (output scale = spend-ratio ** 0.85)
- **Anomaly detection**: channel-months >=75% from that channel's own
  median spend / cost-per-qualified / ROAS (12 flags in the demo data)
- **Channel drilldown**: click any channel for its monthly ROAS trend,
  funnel, unit economics, best/worst month and a scale/hold/watch call
- **Sensitivity**: margin and retention sliders stress-test LTV:CAC and
  payback live, so conclusions are not hostage to one assumption set
- **Confidence intervals**: 95% Wilson intervals on close rates expose
  small-sample channels (Organic: 11.1% close, CI 3%-33%, n=18)
- **Forecast with honesty**: OLS trend on 6 cohorts with R-squared shown;
  revenue R-squared is 0.01, so the dashboard explicitly says not to
  budget on it — volatile pipeline, plan on unit economics instead
- **Ranked next actions**: budget moves priced at marginal (not average)
  return under diminishing returns, e.g. Webinars +20% at 6.31x marginal
- **Budget Optimizer**: per-channel log-log elasticity fit (qualified ~
  spend, 6 months), clamped to [0.35, 0.90] with raw fit + R² shown;
  greedy marginal allocation under total-budget, floor and cap sliders
  (live); objective selector (qualified / deals / revenue); current vs
  optimal with elasticity ±0.15 scenario band; infeasible constraints
  are warned, never silently broken
- **Incrementality honesty**: last-touch vs first-touch proxy
  (lead-origin share, stated assumption) vs linear attribution side by
  side — Organic model spread 68%, Social Ads 40% — plus a holdout
  power/duration calculator (a +10% lift test needs ~640 days at
  current lead volume: underpowered, said plainly)
- **Incrementality readout (scale / hold / cut)**: modelled +20% step
  per channel — lift in qualified/deals/revenue, incremental ROAS vs
  reported ROAS with an elasticity ±0.15 band, incremental CAC,
  plain-words confidence, and a decision against a stated hurdle
  (Scale only if the pessimistic band clears 70% of blended ROAS with
  attribution spread <25%; Cut if even the optimistic band stays under
  half of blended). Verdict: Scale Webinars (6.71x incremental vs
  7.53x reported) and Search Ads (5.11x vs 5.73x) in staged steps;
  Hold Social Ads and Organic (attribution disagreement 40%/68% —
  buy proof first); Cut Partners toward its floor (1.75x incremental,
  incremental CAC INR 72,227 vs blended 21,111). Labelled honestly as
  a modelled pre/post-style read, not a run geo holdout
- **Funnel quality**: Wilson 95% intervals on qualification *and* close
  rates, cost per qualified, qualified-share ÷ spend-share efficiency
- **Anomaly → action**: all 12 flags carry severity, likely-cause
  checklist, owner role and a pause / investigate / scale call
- **Forecast with error bars**: 95% prediction intervals (revenue
  interval includes zero) and rolling-origin MAPE backtest (revenue
  53%, qualified 22%) with an explicit do-not-budget verdict
- **CSV export** of channel unit economics from the dashboard
- Outputs a CSV dataset plus a readable Markdown results summary;
  `analysis.py` asserts every headline number so drift fails loudly

## Dashboard

The display name is **Channel Performance Dashboard** (the repository
slug is unchanged). The interface uses a navy glassmorphism design —
frosted, translucent panels over soft glows — with darker table backing
and high-contrast text so dense numbers stay readable.

Open the live demo (link at top) or `index.html` locally: slim pinned
header, sidebar navigation with a separate page per nav click (11 pages:
Overview with verdict-first landing, Funnel, CAC · LTV · Payback,
Cohorts, Forecast, Budget Simulator, Budget Optimizer, Incrementality,
Anomalies, Channel Drilldown, Method), dim glassmorphism, Poppins
throughout — all computed in the browser from the same 30 fictional rows
`analysis.py` generates, with identical formulas (verified: JS and
Python optima match to the rupee).

## Results (fictional data — demonstration only)

From `results_summary.md`, generated from the fictional dataset:

| Channel | Spend (INR) | Qualified | Revenue (INR) | Cost/qualified (INR) | ROAS | CAC (INR) | LTV:CAC | Payback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Webinars | 996,427 | 196 | 7,501,022 | 5,084 | 7.53x | 18,801 | 13.70x | 2.3 mo |
| Search Ads | 704,391 | 152 | 4,033,750 | 4,634 | 5.73x | 17,610 | 9.99x | 3.0 mo |
| Partners | 784,747 | 138 | 3,656,036 | 5,687 | 4.66x | 27,060 | 7.96x | 3.7 mo |
| Organic | 60,101 | 18 | 276,141 | 3,339 | 4.59x | 30,050 | 8.19x | 3.7 mo |
| Social Ads | 473,274 | 102 | 1,921,874 | 4,640 | 4.06x | 24,909 | 6.50x | 4.2 mo |

Total fictional spend INR 3,018,940; total fictional revenue INR 17,388,823;
blended ROAS 5.76x. **These are invented numbers that demonstrate the
method — they are not results from any real company or campaign.**

Reading the demo: Webinars return the most per rupee in this fictional
data, while Social Ads return the least — so a budget shift toward
Webinars/Search and away from Social is the kind of decision this analysis
supports. The simulator's budget-neutral example (move 20% of Social Ads
spend, INR 94,655, into Webinars) projects revenue INR 17,658,287 versus
INR 17,388,823 base (ROAS 5.85x versus 5.76x) after diminishing returns.
In real use, the same tables would be built from actual CRM and
ad-platform exports.

Decision-layer results (same fictional data, from `results_summary.md`):
qualified-objective optimum 652 qualified / 151.6 deals / INR 17,433,306
revenue (scenario band +38 to +46 qualified); deals optimum 641 / 158.8 /
INR 18,776,142 (+8.0%); revenue optimum 620 / 154.5 / INR 20,199,476
(+16.2%, caps bind — direction, not a one-step prescription). Partners
sits at its 50% floor under every objective. Attribution spread: Organic
68%, Social Ads 40%, Partners 18%, Webinars 17%, Search Ads 8% — ROAS
here is attributed, not incremental. Incrementality readout (+20%
step): Webinars incremental ROAS 6.71x (band 5.52–7.12x) Scale;
Search Ads 5.11x (4.20–5.41x) Scale; Organic 4.10x Hold (very low
confidence, 68% spread); Social Ads 3.60x Hold; Partners 1.75x
(1.07–2.44x) Cut — same direction as the optimizer, priced
incrementally.

## Tech stack

Python 3 (standard library only) for generation/verification — zero
dependencies, runs anywhere — plus a single-file HTML/CSS/JavaScript
dashboard (`index.html`, no build step) that recomputes every metric
from the embedded fictional rows. The CSV output is ready to load into
SQL, Power BI or a spreadsheet.

## How to run

```bash
cd marketing-spend-finance-dashboard
python3 analysis.py
```

This regenerates `fictional_marketing_spend.csv` and `results_summary.md`
and prints the channel table. Because the seed is fixed, results are
identical on every run.

Open `index.html` in a browser (or serve this folder with any static host,
e.g. GitHub Pages) for the full dashboard: funnel, CAC/LTV/payback,
cohorts, budget simulator, anomalies and channel drilldown.

## Files

```
analysis.py                     Data generation + decision layer + assertions
test_dashboard.py               20 unit tests (python3 -m unittest test_dashboard)
fictional_marketing_spend.csv   Generated fictional dataset (30 rows)
results_summary.md              Generated funnel / unit-economics / cohort /
                                optimizer / attribution / incrementality-readout /
                                anomaly-action /
                                forecast-backtest summary
index.html                      Single-file interactive dashboard (11 pages)
README.md                       This file
```

## Method notes

- Qualified leads, not raw leads, are the denominator that matters:
  cost per qualified lead exposes channels that buy volume without intent.
- ROAS here is revenue attributed to deals won divided by channel spend;
  in production this needs an attribution window and CRM deal linkage.
- Organic spend is modelled as small content/tooling cost, which is why
  its cost per qualified lead looks low — a known modelling choice, stated
  openly rather than hidden.
- LTV uses a 3-year horizon, 70% gross margin and fictional per-channel
  annual retention (74-86%); payback divides CAC by monthly gross profit.
  These are assumptions to replace with real retention/margin in production.
- The simulator applies diminishing returns (elasticity 0.85) instead of
  linear scaling, so large budget increases are not over-promised.
- Anomalies compare each channel-month with that channel's own median
  (not mean), so one wild month cannot mask itself; a zero median
  (e.g. Organic ROAS) produces no flag rather than an infinite deviation.
- Elasticity is fitted per channel (log-log, qualified on spend) then
  clamped to [0.35, 0.90]: raw fits reach 1.44, and six confounded
  months cannot prove increasing returns. Raw fit, R² and the clamp are
  all displayed; the scenario band re-prices the optimum at ±0.15.
- First-touch attribution is a proxy (lead-origin share) because journey
  data is not in this dataset. It bounds model disagreement; none of the
  three models proves incrementality — only a holdout does, and the
  calculator shows that proof is underpowered at this lead volume.
- The forecast publishes its backtest MAPE and prediction interval next
  to the point estimate. Revenue MAPE is 53% and the interval includes
  zero, so the dashboard says do not budget on it — plan on unit
  economics and staged optimizer moves instead.

## Roadmap / Suggestions

1. SQL version of the same metrics for warehouse data
2. Retention-cohort revenue curves once multi-year data exists
3. Journey-level attribution once touch data exists (replaces the
   first-touch proxy); replace the modelled readout with a real
   geo-holdout readout once a holdout can be powered
4. Production backend example: the demo is a static file with embedded
   fictional rows; a real deployment would put spend/CRM data in a
   managed Postgres (e.g. Supabase or similar — example only) with
   foreign keys, constraints, Auth + row-level security, an audit log of
   allocation decisions, and scheduled imports — one source of truth so
   finance and marketing cannot diverge
5. Build-log post explaining the method

Interview defence, in one line: "I optimise marginal return under
constraints and show attribution disagreement, instead of reporting
blended ROAS and hoping." 

## Skills demonstrated

Python - JavaScript - channel analytics - funnel metrics (CPQL, ROAS,
CAC, LTV, payback) - constrained optimisation - elasticity modelling -
attribution & incrementality - Wilson intervals - forecast backtesting -
cohort/anomaly analysis - reproducible analysis - unit testing -
business reporting

Built by Surya Kushal Ganti. Fictional demo data only.

## License

Credit-and-Notice License — see [LICENSE](LICENSE). You may use, modify,
and sell this project, but wherever you use it you must give clear credit
to Surya Kushal Ganti, and if you use it publicly, upgrade/change it,
redistribute it, or sell it, you must briefly inform him where/how it is
being used and what upgrades/changes you made.
