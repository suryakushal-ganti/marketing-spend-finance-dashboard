"""Clean-room marketing spend / finance dashboard demo.
All data is fictional and generated deterministically in this file.
No company code, data, URLs or cost figures are used.
"""
import csv
import random
from collections import defaultdict
from pathlib import Path

random.seed(27)
BASE = Path(__file__).parent
CHANNELS = ["Search Ads", "Social Ads", "Webinars", "Partners", "Organic"]
MONTHS = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]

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

by_channel = defaultdict(lambda: {"spend": 0, "leads": 0, "qualified": 0, "deals": 0, "revenue": 0})
for r in rows:
    c = by_channel[r["channel"]]
    c["spend"] += r["spend_inr"]; c["leads"] += r["leads"]
    c["qualified"] += r["qualified_leads"]; c["deals"] += r["deals_won"]
    c["revenue"] += r["revenue_inr"]

lines = ["# Fictional results summary", "",
         "| Channel | Spend (INR) | Leads | Qualified | Deals | Revenue (INR) | Cost/qualified (INR) | ROAS |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
for channel, c in sorted(by_channel.items(), key=lambda x: x[1]["revenue"] / max(x[1]["spend"], 1), reverse=True):
    lines.append(
        f"| {channel} | {c['spend']:,} | {c['leads']} | {c['qualified']} | {c['deals']} | "
        f"{c['revenue']:,} | {round(c['spend'] / max(c['qualified'], 1)):,} | {c['revenue'] / c['spend']:.2f}x |"
    )
total_spend = sum(c["spend"] for c in by_channel.values())
total_revenue = sum(c["revenue"] for c in by_channel.values())
lines += ["", f"Total fictional spend: INR {total_spend:,}. Total fictional revenue: INR {total_revenue:,}. "
              f"Blended ROAS: {total_revenue / total_spend:.2f}x.",
          "", "Method: cost per qualified lead and ROAS by channel, so budget shifts follow qualified pipeline, not raw lead volume."]
(BASE / "results_summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
