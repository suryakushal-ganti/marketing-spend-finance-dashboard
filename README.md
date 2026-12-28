# Marketing Spend / Finance Dashboard (clean-room demo)

Clean-room portfolio demo by Surya Kushal Ganti. All data is fictional.

## Problem
Marketing teams often judge channels by raw leads. This demo judges each channel
by cost per qualified lead and return on ad spend (ROAS), so budget moves toward
channels that produce qualified pipeline.

## Data
Fully fictional, generated deterministically by `analysis.py` (seed 27):
6 months x 5 channels (Search Ads, Social Ads, Webinars, Partners, Organic)
with spend, leads, qualified leads, deals won and revenue.
No company code, data, URLs, internal cost figures or customer records.

## Run
`python3 analysis.py` writes `fictional_marketing_spend.csv` and
`results_summary.md` and prints the channel table.

## Next steps
1. Add charts/dashboard view and screenshots.
2. Draft a build-log post.
