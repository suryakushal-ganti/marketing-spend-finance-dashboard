"""Clean-room marketing spend / finance dashboard demo (advanced).

All data is fictional and generated deterministically in this file (seed 27).
No company code, data, URLs or cost figures are used.

Beyond the original channel ROAS / cost-per-qualified-lead rollup, this
computes, from the same 30 channel-month rows:
  * full funnel conversion (leads -> qualified -> deals) per channel
  * CAC, average contract value, 3-year gross-margin LTV, LTV:CAC and
    CAC payback months (explicit fictional assumptions, see below)
  * monthly acquisition cohorts (quality of each month's cohort)
  * anomaly flags: channel-months deviating >=75% from that channel's
    own median spend / cost-per-qualified / ROAS
  * a budget-shift simulator example with diminishing returns
    (output scale = spend-ratio ** 0.85)
  * a constrained Budget Optimizer: per-channel log-log elasticity fit
    (qualified ~ spend), clamped to [0.35, 0.90] as a diminishing-returns
    prior, greedy marginal allocation under total + min/max constraints
  * attribution sensitivity: last-touch (observed) vs first-touch proxy
    (lead-origin share) vs linear (mean of the two) -- ROAS is not
    incremental; a holdout power/duration calculator
  * incrementality readout: modelled +20% step per channel -- lift,
    incremental ROAS (vs reported ROAS) with an elasticity scenario
    band, plain-words confidence, and a scale / hold / cut decision
    against an explicit hurdle. Modelled, NOT a run geo holdout.
  * Wilson 95% intervals on qualification and close rates
  * anomaly -> action: severity, likely-cause checklist, owner role and
    pause / investigate / scale recommendation for every flag
  * forecast prediction intervals + rolling-origin MAPE backtest

ONE currency (INR), ONE source: the seed-27 rows generated above.
Any $ figure seen elsewhere is not from this project.

Run:  python3 analysis.py
Regenerates fictional_marketing_spend.csv and results_summary.md and
prints the summary. Fixed seed => identical results on every run.
"""
import csv
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

random.seed(27)
BASE = Path(__file__).parent
CHANNELS = ["Search Ads", "Social Ads", "Webinars", "Partners", "Organic"]
MONTHS = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]

# --- Explicit fictional modelling assumptions (stated, not hidden) ---
GROSS_MARGIN = 0.70          # gross margin on contract revenue
RETENTION = {"Webinars": 0.86, "Search Ads": 0.82, "Partners": 0.80,
             "Organic": 0.84, "Social Ads": 0.74}  # annual, fictional
ELASTICITY = 0.85            # diminishing-returns exponent in the simulator
ANOMALY_THRESHOLD = 0.75     # >=75% deviation from channel median = flag

rows = []
for month in MONTHS:
    for channel in CHANNELS:
        spend = random.randint(40000, 220000) if channel != "Organic" else random.randint(5000, 20000)
        leads = max(5, int(spend / random.randint(900, 2600)))
        qualified = int(leads * random.uniform(0.25, 0.55))
        deals = int(qualified * random.uniform(0.12, 0.35))
        revenue = deals * random.randint(60000, 180000)
        rows.append({
            "month": month, "channel": channel, "spend_inr": spend,
            "leads": leads, "qualified_leads": qualified,
            "deals_won": deals, "revenue_inr": revenue,
        })

with open(BASE / "fictional_marketing_spend.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)


def rollup(key):
    out = defaultdict(lambda: {"spend": 0, "leads": 0, "qualified": 0, "deals": 0, "revenue": 0})
    for r in rows:
        c = out[r[key]]
        c["spend"] += r["spend_inr"]; c["leads"] += r["leads"]
        c["qualified"] += r["qualified_leads"]; c["deals"] += r["deals_won"]
        c["revenue"] += r["revenue_inr"]
    return out


by_channel = rollup("channel")
by_month = rollup("month")
total = {k: sum(c[k] for c in by_channel.values())
         for k in ("spend", "leads", "qualified", "deals", "revenue")}


def unit_economics(channel, c):
    cac = c["spend"] / c["deals"]
    acv = c["revenue"] / c["deals"]
    r = RETENTION[channel]
    ltv = acv * GROSS_MARGIN * (1 + r + r ** 2)
    payback = cac / (acv * GROSS_MARGIN / 12)
    return cac, acv, ltv, ltv / cac, payback


def anomalies():
    def metrics(r):
        return {"spend": r["spend_inr"],
                "cost/qualified": r["spend_inr"] / max(r["qualified_leads"], 1),
                "ROAS": r["revenue_inr"] / r["spend_inr"]}
    flags = []
    for channel in CHANNELS:
        chan_rows = [r for r in rows if r["channel"] == channel]
        for metric in ("spend", "cost/qualified", "ROAS"):
            median = statistics.median(metrics(r)[metric] for r in chan_rows)
            for r in chan_rows:
                value = metrics(r)[metric]
                deviation = (value - median) / median if median else 0
                if abs(deviation) >= ANOMALY_THRESHOLD:
                    flags.append({"month": r["month"], "channel": channel,
                                  "metric": metric, "value": value,
                                  "median": median, "deviation": deviation})
    return sorted(flags, key=lambda x: abs(x["deviation"]), reverse=True)


def simulate(shifts):
    projected = {}
    for channel, c in by_channel.items():
        new_spend = c["spend"] + shifts.get(channel, 0)
        scale = (new_spend / c["spend"]) ** ELASTICITY if new_spend > 0 else 0
        projected[channel] = {"spend": new_spend,
                              "qualified": c["qualified"] * scale,
                              "deals": c["deals"] * scale,
                              "revenue": c["revenue"] * scale}
    return projected



# --- Decision layer (same formulas as index.html; tests in test_dashboard.py) ---
ELASTICITY_MIN, ELASTICITY_MAX = 0.35, 0.90  # diminishing-returns prior clamp


def wilson(success, n, z=1.96):
    """95% Wilson score interval for a proportion. Returns (lo, hi)."""
    if not n:
        return (0.0, 0.0)
    p = success / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def _ols(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
             / sum((x - mx) ** 2 for x in xs))
    intercept = my - slope * mx
    ss_res = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot else 0.0
    resid_sd = math.sqrt(ss_res / max(len(xs) - 2, 1))
    return intercept, slope, r2, resid_sd


def fit_elasticity(channel):
    """Log-log fit qualified ~ spend over the channel's 6 months.

    Raw fits can exceed 1 (spend and quality move together in a tiny,
    confounded sample), which would imply increasing returns forever.
    The optimizer therefore clamps elasticity to [0.35, 0.90] and the
    raw fit + R^2 are reported so the clamp is never hidden.
    """
    chan = [r for r in rows if r["channel"] == channel]
    _, slope, r2, _ = _ols([math.log(r["spend_inr"]) for r in chan],
                           [math.log(max(r["qualified_leads"], 1)) for r in chan])
    return {"raw": slope, "r2": r2,
            "used": min(ELASTICITY_MAX, max(ELASTICITY_MIN, slope))}


ELASTICITIES = {c: fit_elasticity(c) for c in CHANNELS}


def outcome(alloc, elasticity_shift=0.0):
    """Expected qualified / deals / revenue at an allocation (INR dict).

    Response: output_c(x) = output_c0 * (x / spend_c0) ** e_c, so the
    current allocation reproduces the observed totals exactly.
    """
    q = deals = revenue = 0.0
    for channel, x in alloc.items():
        c = by_channel[channel]
        e = min(0.95, max(0.20, ELASTICITIES[channel]["used"] + elasticity_shift))
        scale = (x / c["spend"]) ** e if x > 0 else 0.0
        q += c["qualified"] * scale
        deals += c["deals"] * scale
        revenue += c["revenue"] * scale
    return {"qualified": q, "deals": deals, "revenue": revenue}


def optimize(objective="qualified", total_budget=None, min_frac=0.50,
             max_frac=None, step=1000):
    """Greedy marginal allocation: start every channel at its floor, then
    hand each next INR `step` to the channel with the highest marginal
    objective per rupee, respecting per-channel caps. With concave
    response curves (e < 1) this water-filling is the constrained optimum
    up to the step size. Returns (allocation, unallocated)."""
    max_frac = max_frac or {c: (1.50 if c == "Organic" else 2.00) for c in CHANNELS}
    total_budget = total["spend"] if total_budget is None else total_budget
    mins = {c: by_channel[c]["spend"] * min_frac for c in CHANNELS}
    maxs = {c: by_channel[c]["spend"] * max_frac[c] for c in CHANNELS}
    if sum(mins.values()) > total_budget:
        raise ValueError("infeasible: sum of channel floors exceeds total budget")
    alloc = dict(mins)
    remaining = total_budget - sum(mins.values())

    def marginal(channel, x):
        c = by_channel[channel]
        e = ELASTICITIES[channel]["used"]
        base = {"qualified": c["qualified"], "deals": c["deals"],
                "revenue": c["revenue"]}[objective]
        return base * e / x * (x / c["spend"]) ** e

    while remaining >= step:
        candidates = [c for c in CHANNELS if alloc[c] + step <= maxs[c] + 1e-9]
        if not candidates:
            break
        best = max(candidates, key=lambda c: marginal(c, alloc[c] + step / 2))
        alloc[best] += step
        remaining -= step
    if remaining > 0:
        candidates = [c for c in CHANNELS if alloc[c] + remaining <= maxs[c] + 1e-9]
        if candidates:
            best = max(candidates, key=lambda c: marginal(c, alloc[c]))
            alloc[best] += remaining
            remaining = 0.0
    return alloc, remaining


def attribution():
    """Attribution sensitivity -- NOT incrementality.

    Last-touch = observed channel revenue. First-touch proxy = total
    revenue redistributed by lead-origin share (journey data is not in
    this dataset; the proxy is a stated assumption). Linear = mean.
    Disagreement between models is the honest uncertainty band.
    """
    out = {}
    for channel, c in by_channel.items():
        last = c["revenue"]
        first = total["revenue"] * c["leads"] / total["leads"]
        out[channel] = {"last": last, "first": first,
                        "linear": (last + first) / 2}
    return out


def holdout_n_per_arm(baseline_rate, relative_mde, power=0.80):
    """Two-proportion sample size per arm (normal approximation,
    alpha=0.05 two-sided). z for power 0.80 is 0.8416, 0.90 is 1.2816."""
    z_alpha = 1.96
    z_beta = {0.80: 0.8416, 0.90: 1.2816}[power]
    p1 = baseline_rate
    p2 = baseline_rate * (1 + relative_mde)
    p_bar = (p1 + p2) / 2
    numerator = (z_alpha * math.sqrt(2 * p_bar * (1 - p_bar))
                 + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return numerator / (p2 - p1) ** 2


def incrementality_readout(step=0.20):
    """Modelled incrementality readout for the next budget step.

    For each channel: what a +`step` spend increase is modelled to add
    (lift in qualified / deals / revenue) under the fitted, clamped
    elasticity, the incremental ROAS on that extra spend versus the
    reported (average, attributed) ROAS, an elasticity +/-0.15 scenario
    band, a plain-words confidence read, and a scale / hold / cut call.

    Decision rule (stated, not hidden): the next rupee must clear a
    hurdle of 70% of blended reported ROAS even at the pessimistic end
    of its band, with attribution models not in open disagreement
    (spread < 25%), to earn a SCALE. If even the optimistic end cannot
    reach half of blended ROAS, CUT toward the optimizer floor.
    Everything else is HOLD: keep spend, buy proof (holdout) before
    scaling. This is a modelled pre/post-style read from the fitted
    response curves -- it is NOT a run geo holdout and does not prove
    causality; holdout_n_per_arm() sizes the real test. Totals are
    untouched: the readout prices the *next* step, it does not restate
    observed spend / revenue.
    """
    blended_roas = total["revenue"] / total["spend"]
    scale_hurdle = 0.70 * blended_roas
    cut_hurdle = 0.50 * blended_roas
    attr = attribution()
    out = {}
    for channel, c in by_channel.items():
        e = ELASTICITIES[channel]["used"]
        r2 = ELASTICITIES[channel]["r2"]
        extra_spend = c["spend"] * step

        def lift(elasticity):
            return (1 + step) ** elasticity - 1

        def inc_roas(elasticity):
            return c["revenue"] * lift(elasticity) / extra_spend

        band_lo = inc_roas(min(0.95, max(0.20, e - 0.15)))
        band_hi = inc_roas(min(0.95, max(0.20, e + 0.15)))
        spread = abs(attr[channel]["first"] - attr[channel]["last"]) / attr[channel]["last"]
        if band_lo >= scale_hurdle and spread < 0.25:
            decision = "Scale"
        elif band_hi < cut_hurdle:
            decision = "Cut"
        else:
            decision = "Hold"
        if spread >= 0.50:
            confidence = "Very low -- attribution models disagree by " \
                         f"{spread:.0%}; ranking could flip"
        elif spread >= 0.25:
            confidence = "Low -- attribution disagreement " \
                         f"({spread:.0%}) is larger than the ranking gap"
        elif r2 < 0.35:
            confidence = f"Low -- weak response fit (R2 {r2:.2f}); direction only"
        elif spread < 0.10 and r2 >= 0.70:
            confidence = "Higher -- models agree and the response fit is strong"
        else:
            confidence = "Moderate -- some model disagreement; stage the move"
        extra_deals = c["deals"] * lift(e)
        out[channel] = {
            "reported_roas": c["revenue"] / c["spend"],
            "elasticity": e, "r2": r2, "spread": spread,
            "extra_spend": extra_spend,
            "lift_qualified": c["qualified"] * lift(e),
            "lift_deals": extra_deals,
            "lift_revenue": c["revenue"] * lift(e),
            "lift_pct": lift(e),
            "incremental_roas": inc_roas(e),
            "band_lo": band_lo, "band_hi": band_hi,
            "incremental_cac": extra_spend / extra_deals if extra_deals else float("inf"),
            "confidence": confidence, "decision": decision,
        }
    return {"channels": out, "blended_roas": blended_roas,
            "scale_hurdle": scale_hurdle, "cut_hurdle": cut_hurdle,
            "step": step}


OWNERS = {"Search Ads": "Paid Search Lead", "Social Ads": "Paid Social Lead",
          "Webinars": "Webinar Lead", "Partners": "Partnerships Lead",
          "Organic": "Content Lead"}


def anomaly_action(flag):
    """Severity, likely-cause checklist, owner and pause/investigate/scale
    for one anomaly flag. An anomaly without an action is decoration."""
    dev = flag["deviation"]
    severity = ("Critical" if abs(dev) >= 1.50 else
                "High" if abs(dev) >= 1.00 else "Medium")
    metric = flag["metric"]
    if metric == "spend":
        causes = ["budget push / flighting change", "auction price spike",
                  "tracking or invoice double-count"]
        action = "Investigate"
        why = "confirm pipeline followed the extra spend before repeating it"
    elif metric == "cost/qualified":
        causes = ["targeting / audience drift", "creative fatigue",
                  "qualification bar or routing changed"]
        action = "Pause" if severity in ("Critical", "High") else "Investigate"
        why = "qualified leads cost far above the channel norm; fix quality before spending more"
    elif dev > 0:  # ROAS spike
        causes = ["one or two large deals in a small month",
                  "deal pulled forward / attribution timing",
                  "genuinely better cohort quality"]
        action = "Investigate, then scale"
        why = "verify deal size and repeatability; only then raise budget in steps"
    else:  # ROAS collapse
        causes = ["deals slipped to the next month", "weak cohort quality",
                  "spend continued after demand dropped"]
        action = "Pause"
        why = "return collapsed versus its own norm; stop and diagnose that month"
    return {"severity": severity, "causes": causes,
            "owner": OWNERS[flag["channel"]], "action": action, "why": why}


def forecast(series):
    """OLS trend + 95% prediction interval for next month + rolling-origin
    backtest MAPE (train on >=3 months, predict the next, Oct-Dec)."""
    n = len(series)
    intercept, slope, r2, resid_sd = _ols(list(range(n)), series)
    mx = (n - 1) / 2
    sxx = sum((x - mx) ** 2 for x in range(n))
    t_crit = 2.776  # t(0.975, df=4) for n=6
    point = intercept + slope * n
    half = t_crit * resid_sd * math.sqrt(1 + 1 / n + (n - mx) ** 2 / sxx)
    backtest = []
    for t in range(3, n):
        a, b, _, _ = _ols(list(range(t)), series[:t])
        pred = a + b * t
        backtest.append({"month": MONTHS[t], "actual": series[t],
                         "predicted": pred,
                         "ape": abs(series[t] - pred) / series[t] if series[t] else 0})
    mape = sum(b["ape"] for b in backtest) / len(backtest)
    return {"slope": slope, "point": point, "lo": max(0.0, point - half),
            "hi": point + half, "r2": r2, "mape": mape, "backtest": backtest}


# --- Verification: fail loudly if any headline number drifts ---
assert total == {"spend": 3018940, "leads": 1837, "qualified": 606,
                 "deals": 143, "revenue": 17388823}, total
assert sum(c["spend"] for c in by_month.values()) == total["spend"]
assert sum(c["revenue"] for c in by_month.values()) == total["revenue"]
flags = anomalies()
assert len(flags) == 12, len(flags)
shift = by_channel["Social Ads"]["spend"] * 0.20
sim = simulate({"Social Ads": -shift, "Webinars": shift})
sim_total = {k: sum(p[k] for p in sim.values()) for k in ("spend", "qualified", "deals", "revenue")}
assert abs(sim_total["spend"] - total["spend"]) < 1

# Decision-layer assertions: optimizer respects budget + floors/caps and
# beats the current allocation on its own objective; attribution models
# each redistribute exactly the observed revenue; every anomaly has an
# action; forecast interval contains its point; holdout n falls as the
# detectable effect grows.
opt_alloc, opt_unalloc = optimize("qualified")
assert opt_unalloc < 1 and abs(sum(opt_alloc.values()) - total["spend"]) < 1
for _c in CHANNELS:
    _cap = 1.50 if _c == "Organic" else 2.00
    assert by_channel[_c]["spend"] * 0.50 - 1 <= opt_alloc[_c] <= by_channel[_c]["spend"] * _cap + 1
opt_out = outcome(opt_alloc)
cur_out = outcome({c: by_channel[c]["spend"] for c in CHANNELS})
assert abs(cur_out["qualified"] - total["qualified"]) < 1e-6
assert opt_out["qualified"] > cur_out["qualified"]
attr = attribution()
for _model in ("last", "first", "linear"):
    assert abs(sum(v[_model] for v in attr.values()) - total["revenue"]) < 1
assert all(anomaly_action(f)["action"] for f in flags) and len(flags) == 12
_rev_fc = forecast([by_month[m]["revenue"] for m in MONTHS])
assert _rev_fc["lo"] <= _rev_fc["point"] <= _rev_fc["hi"] and _rev_fc["mape"] > 0.30
assert holdout_n_per_arm(0.33, 0.20) < holdout_n_per_arm(0.33, 0.10)
_readout = incrementality_readout()
for _c, _r in _readout["channels"].items():
    # Diminishing returns: the next rupee earns less than the average
    # rupee, and the scenario band must bracket the central estimate.
    assert _r["incremental_roas"] < _r["reported_roas"], _c
    assert _r["band_lo"] <= _r["incremental_roas"] <= _r["band_hi"], _c
    assert _r["decision"] in ("Scale", "Hold", "Cut"), _c
assert {c: r["decision"] for c, r in _readout["channels"].items()} == {
    "Search Ads": "Scale", "Social Ads": "Hold", "Webinars": "Scale",
    "Partners": "Cut", "Organic": "Hold"}
_lo, _hi = wilson(2, 18)
assert _lo < 2 / 18 < _hi

lines = ["# Fictional results summary", "",
         "All data is fictional (seed 27). Assumptions: gross margin "
         f"{GROSS_MARGIN:.0%}; annual retention " +
         ", ".join(f"{k} {v:.0%}" for k, v in RETENTION.items()) +
         f"; simulator elasticity {ELASTICITY}.", "",
         "## Channel efficiency, funnel and unit economics", "",
         "| Channel | Spend (INR) | Leads | Qualified | Deals | Revenue (INR) | Cost/qualified (INR) | ROAS | Qual rate | Close rate | CAC (INR) | LTV 3yr (INR) | LTV:CAC | Payback (mo) |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for channel, c in sorted(by_channel.items(), key=lambda x: x[1]["revenue"] / x[1]["spend"], reverse=True):
    cac, acv, ltv, ratio, payback = unit_economics(channel, c)
    lines.append(
        f"| {channel} | {c['spend']:,} | {c['leads']} | {c['qualified']} | {c['deals']} | "
        f"{c['revenue']:,} | {round(c['spend'] / c['qualified']):,} | {c['revenue'] / c['spend']:.2f}x | "
        f"{c['qualified'] / c['leads']:.1%} | {c['deals'] / c['qualified']:.1%} | {round(cac):,} | "
        f"{round(ltv):,} | {ratio:.2f}x | {payback:.1f} |")
lines += ["",
          f"Total fictional spend: INR {total['spend']:,}. Total fictional revenue: "
          f"INR {total['revenue']:,}. Blended ROAS: {total['revenue'] / total['spend']:.2f}x. "
          f"Funnel: {total['leads']:,} leads -> {total['qualified']} qualified "
          f"({total['qualified'] / total['leads']:.1%}) -> {total['deals']} deals "
          f"({total['deals'] / total['qualified']:.1%} close rate). "
          f"Blended CAC: INR {round(total['spend'] / total['deals']):,}.",
          "", "## Monthly acquisition cohorts", "",
          "| Cohort | Spend (INR) | Leads | Qualified | Deals | Revenue (INR) | ROAS | CAC (INR) | Qual rate | Close rate |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for month in MONTHS:
    c = by_month[month]
    lines.append(
        f"| {month} | {c['spend']:,} | {c['leads']} | {c['qualified']} | {c['deals']} | "
        f"{c['revenue']:,} | {c['revenue'] / c['spend']:.2f}x | {round(c['spend'] / c['deals']):,} | "
        f"{c['qualified'] / c['leads']:.1%} | {c['deals'] / c['qualified']:.1%} |")
lines += ["", f"## Anomalies ({len(flags)} flags: >=75% from channel median)", ""]
for fl in flags:
    fmt = (lambda v: f"{v:.2f}x") if fl["metric"] == "ROAS" else (lambda v: f"INR {round(v):,}")
    lines.append(f"- {fl['month']} {fl['channel']} {fl['metric']}: {fmt(fl['value'])} "
                 f"vs channel median {fmt(fl['median'])} ({fl['deviation']:+.0%})")
lines += ["", "## Budget simulator example (budget-neutral)", "",
          f"Move 20% of Social Ads spend (INR {round(shift):,}) into Webinars, "
          f"diminishing returns (elasticity {ELASTICITY}): projected qualified "
          f"{sim_total['qualified']:.0f} (base {total['qualified']}), deals "
          f"{sim_total['deals']:.1f} (base {total['deals']}), revenue "
          f"INR {round(sim_total['revenue']):,} (base INR {total['revenue']:,}), "
          f"ROAS {sim_total['revenue'] / sim_total['spend']:.2f}x "
          f"(base {total['revenue'] / total['spend']:.2f}x).",
]
# --- Decision-layer summary sections ---
lines += ["", "## Funnel quality (Wilson 95% intervals)", "",
          "| Channel | Qual rate | 95% CI | Close rate | 95% CI | Cost/qualified (INR) |",
          "|---|---:|---|---:|---|---:|"]
for channel, c in sorted(by_channel.items(), key=lambda x: x[1]["spend"] / x[1]["qualified"]):
    qlo, qhi = wilson(c["qualified"], c["leads"])
    clo, chi = wilson(c["deals"], c["qualified"])
    lines.append(f"| {channel} | {c['qualified'] / c['leads']:.1%} | {qlo:.1%}-{qhi:.1%} | "
                 f"{c['deals'] / c['qualified']:.1%} | {clo:.1%}-{chi:.1%} | "
                 f"{round(c['spend'] / c['qualified']):,} |")
lines += ["", "## Budget Optimizer (same INR total, floors 50%, caps 200% / Organic 150%)", "",
          "Elasticity = log-log fit of qualified on spend (6 months/channel), "
          "clamped to [0.35, 0.90]; raw fit and R2 shown so the clamp is visible.", "",
          "| Channel | Elasticity raw | R2 | Used | Current (INR) | Optimal for qualified (INR) | Change |",
          "|---|---:|---:|---:|---:|---:|---:|"]
for channel in CHANNELS:
    e = ELASTICITIES[channel]
    lines.append(f"| {channel} | {e['raw']:.2f} | {e['r2']:.2f} | {e['used']:.2f} | "
                 f"{by_channel[channel]['spend']:,} | {round(opt_alloc[channel]):,} | "
                 f"{opt_alloc[channel] / by_channel[channel]['spend'] - 1:+.0%} |")
_gains = [outcome(opt_alloc, sh)["qualified"] - cur_out["qualified"]
          for sh in (-0.15, 0.0, +0.15)]
_band_lo, _band_hi = min(_gains), max(_gains)
lines += ["",
          f"Qualified-objective optimum: {opt_out['qualified']:.0f} qualified "
          f"(current {cur_out['qualified']:.0f}, {opt_out['qualified'] - cur_out['qualified']:+.0f}), "
          f"{opt_out['deals']:.1f} deals (current {cur_out['deals']:.0f}), revenue "
          f"INR {round(opt_out['revenue']):,} (current INR {total['revenue']:,}). "
          f"Elasticity scenario band (+/-0.15): qualified gain "
          f"{_band_lo:+.0f} to {_band_hi:+.0f}. "
          "Maximising qualified volume barely moves revenue -- objective choice "
          "is a leadership decision, not a modelling detail."]
for _obj in ("deals", "revenue"):
    _alloc, _ = optimize(_obj)
    _out = outcome(_alloc)
    lines.append(f"- {_obj}-objective optimum: {_out['qualified']:.0f} qualified, "
                 f"{_out['deals']:.1f} deals, revenue INR {round(_out['revenue']):,} "
                 f"({(_out['revenue'] / total['revenue'] - 1):+.1%} vs current); "
                 "caps bind, so treat as direction, not a one-step prescription.")
lines += ["", "## Attribution sensitivity (ROAS is not incremental)", "",
          "Last-touch = observed. First-touch proxy = revenue redistributed by "
          "lead-origin share (stated assumption; no journey data in this set). "
          "Linear = mean. None of these proves the spend caused the revenue.", "",
          "| Channel | Last-touch ROAS | First-touch ROAS | Linear ROAS | Model spread |",
          "|---|---:|---:|---:|---:|"]
for channel, c in sorted(by_channel.items(), key=lambda x: x[1]["revenue"] / x[1]["spend"], reverse=True):
    a = attr[channel]
    spread = abs(a["first"] - a["last"]) / a["last"]
    lines.append(f"| {channel} | {a['last'] / c['spend']:.2f}x | {a['first'] / c['spend']:.2f}x | "
                 f"{a['linear'] / c['spend']:.2f}x | {spread:.0%} |")
_n10 = holdout_n_per_arm(total["qualified"] / total["leads"], 0.10)
_days = 2 * _n10 / (total["leads"] / 180)
lines += ["",
          f"Holdout sizing: detecting a +10% relative lift in qualification rate "
          f"({total['qualified'] / total['leads']:.1%} baseline, 80% power, alpha 0.05) needs "
          f"{round(_n10):,} leads per arm -- about {_days:.0f} days at the current "
          f"{total['leads'] / 180:.1f} leads/day. Underpowered at this volume: pool "
          "channels, accept a larger minimum detectable effect, or run a geo split "
          "on a bigger base. Do not call an underpowered test 'no effect'."]
_ro = incrementality_readout()
lines += ["", "## Incrementality readout (modelled +20% step -- not a run holdout)", "",
          "What the next +20% of spend is modelled to add per channel, under the "
          "fitted clamped elasticity. Incremental ROAS prices only the extra "
          "spend; reported ROAS is the attributed average. Band = elasticity "
          f"+/-0.15. Decision rule: Scale only if the pessimistic band end "
          f"clears {_ro['scale_hurdle']:.2f}x (70% of blended reported ROAS "
          f"{_ro['blended_roas']:.2f}x) with attribution spread under 25%; Cut "
          f"if even the optimistic end stays under {_ro['cut_hurdle']:.2f}x "
          "(half of blended); otherwise Hold and buy proof first. This is a "
          "modelled pre/post-style read, not causal proof -- the holdout "
          "sizing above is the real test.", "",
          "| Channel | Reported ROAS | Incremental ROAS (band) | Lift at +20% spend | Incremental CAC (INR) | Confidence | Decision |",
          "|---|---:|---:|---|---:|---|---|"]
for channel in sorted(_ro["channels"], key=lambda c: -_ro["channels"][c]["incremental_roas"]):
    r = _ro["channels"][channel]
    lines.append(f"| {channel} | {r['reported_roas']:.2f}x | "
                 f"{r['incremental_roas']:.2f}x ({r['band_lo']:.2f}-{r['band_hi']:.2f}x) | "
                 f"+{r['lift_qualified']:.0f} qualified, +{r['lift_deals']:.1f} deals, "
                 f"+INR {round(r['lift_revenue']):,} (+{r['lift_pct']:.1%}) on "
                 f"+INR {round(r['extra_spend']):,} | {round(r['incremental_cac']):,} | "
                 f"{r['confidence']} | {r['decision']} |")
lines += ["",
          "Readout verdict: Scale Webinars and Search Ads in staged ~20% steps "
          "(re-measure after each); Hold Social Ads and Organic -- attribution "
          "disagreement is too large to scale on ROAS alone, so run/pool a "
          "holdout first; Cut Partners toward its 50% optimizer floor -- even "
          "the optimistic incremental band cannot clear half of blended ROAS. "
          "Same direction as the Budget Optimizer, now priced incrementally."]
lines += ["", "## Anomaly actions (severity / owner / pause-investigate-scale)", ""]
for fl in flags:
    act = anomaly_action(fl)
    lines.append(f"- {fl['month']} {fl['channel']} {fl['metric']} ({fl['deviation']:+.0%}): "
                 f"{act['severity']} - {act['action']} - owner {act['owner']}; "
                 f"check: {'; '.join(act['causes'])}.")
lines += ["", "## Forecast with prediction interval + backtest (do not budget on this alone)", "",
          "| Series | Next-month point | 95% prediction interval | R2 | Backtest MAPE |",
          "|---|---:|---|---:|---:|"]
for _label, _key, _fmt in (("Spend (INR)", "spend", lambda v: f"{round(v):,}"),
                           ("Qualified leads", "qualified", lambda v: f"{v:.0f}"),
                           ("Deals", "deals", lambda v: f"{v:.1f}"),
                           ("Revenue (INR)", "revenue", lambda v: f"{round(v):,}")):
    _fc = forecast([by_month[m][_key] for m in MONTHS])
    lines.append(f"| {_label} | {_fmt(_fc['point'])} | {_fmt(_fc['lo'])} to {_fmt(_fc['hi'])} | "
                 f"{_fc['r2']:.2f} | {_fc['mape']:.0%} |")
lines += ["",
          "Backtest: rolling origin, train on 3+ months, predict Oct-Dec 2026. "
          "Revenue MAPE above 50% and R2 near zero mean the trend carries almost "
          "no information -- plan on unit economics and the optimizer, collect "
          "more months, then forecast."]

lines += ["", "Method: budget follows qualified pipeline and unit economics "
          "(CAC, LTV:CAC, payback), not raw lead volume. Fictional demo only."]
(BASE / "results_summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
