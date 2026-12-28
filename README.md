# Channel Performance Dashboard

Live demo: https://suryakushal-ganti.github.io/marketing-spend-finance-dashboard/

A clean-room portfolio project by **Surya Kushal Ganti** that answers one
budget question: **which channels produce qualified pipeline for
the money spent — and where should the next rupee go?**

> **All data in this project is fictional.** It is generated deterministically
> in `analysis.py` (seed 27). No company code, data, URLs, internal cost
> figures or customer records are used anywhere.

## For recruiters — 30-second snapshot

- **What I built:** a reproducible Python analysis plus an interactive
  dashboard that turns raw channel spend into decision metrics — funnel
  conversion, cost per qualified lead, ROAS, CAC, LTV:CAC, payback,
  monthly cohorts, anomaly flags and a budget-shift simulator.
- **Why it matters:** judging channels by raw leads misallocates budget.
  Judging by cost per *qualified* lead and return on ad spend moves money
  toward channels that create pipeline, not just clicks.
- **Proof it works:** one command regenerates the exact same dataset and
  results every time (fixed seed), so anyone can verify the numbers.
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
- **CSV export** of channel unit economics from the dashboard
- Outputs a CSV dataset plus a readable Markdown results summary;
  `analysis.py` asserts every headline number so drift fails loudly

## Dashboard

The display name is **Channel Performance Dashboard** (the repository
slug is unchanged). The interface uses a navy glassmorphism design —
frosted, translucent panels over soft glows — with darker table backing
and high-contrast text so dense numbers stay readable.

Open the live demo (link at top) or `index.html` locally: sidebar
navigation, topbar search / ROAS-band filter, KPI cards, ROAS bars,
funnel with confidence intervals, unit-economics table with sensitivity
sliders, cohort heatmap, forecast with R-squared, ranked actions,
budget simulator, anomaly list and channel drilldown — all computed in the browser from
the same 30 fictional rows `analysis.py` generates.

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
analysis.py                     Data generation + advanced analysis + assertions
fictional_marketing_spend.csv   Generated fictional dataset (30 rows)
results_summary.md              Generated funnel / unit-economics / cohort /
                                anomaly / simulator summary
index.html                      Single-file interactive dashboard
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

## Roadmap

1. SQL version of the same metrics for warehouse data
2. Retention-cohort revenue curves once multi-year data exists
3. Build-log post explaining the method

## Skills demonstrated

Python - JavaScript - channel analytics - funnel metrics (CPQL, ROAS,
CAC, LTV, payback) - cohort/anomaly analysis - reproducible analysis -
business reporting

Built by Surya Kushal Ganti. Fictional demo data only.
