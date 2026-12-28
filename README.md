# Pipeline CRM — Kanban Dashboard

A clean-room CRM dashboard built as a personal portfolio project: deals Kanban
with drag-and-drop, probability-weighted forecasting, funnel reporting, and
global search — in vanilla HTML/CSS/JS with zero dependencies and no build step.

> **All data in this project is fictional demo data.** Every company, person,
> email (`.example` domain) and amount was invented for this demo. Nothing here
> is copied from any employer system.

## For recruiters — 30-second snapshot

- **What I built:** a working CRM pipeline product, not a static mockup —
  dashboard KPIs, drag-and-drop Kanban, companies/contacts/tasks, funnel
  reports, owner leaderboard and Ctrl+K global search.
- **Why it matters:** it shows product thinking plus analytics: stage
  probabilities turn pipeline into a weighted forecast a manager can act on.
- **Proof it works:** `node scripts/verify.mjs` checks data integrity and
  metric math; every KPI on screen is computed by the same pure functions
  under test (`js/metrics.js`).
- **Skills shown:** JavaScript, data modelling (Postgres schema + RLS design),
  funnel/forecast analytics, UX for sales workflows, testing/verification.
- **Try it in 1 minute:** `python3 -m http.server 8000`, open
  http://localhost:8000 — no install, no build step, works offline.

## Screenshots

> Placeholder — add real screenshots before sharing widely:
> 1. Run the app (below), open Dashboard, Deals (Kanban) and Reports.
> 2. Capture each view at ~1440px wide, save as
>    `assets/screenshots/dashboard.png`, `assets/screenshots/kanban.png`,
>    `assets/screenshots/reports.png`.
> 3. Uncomment the lines below.

<!-- ![Dashboard](assets/screenshots/dashboard.png) -->
<!-- ![Deals Kanban](assets/screenshots/kanban.png) -->
<!-- ![Reports](assets/screenshots/reports.png) -->

## Results (fictional demo data)

Demo dataset only — 14 fictional companies, 20 contacts, 24 deals, 12 tasks.
The dashboard computes open pipeline, probability-weighted forecast, win rate,
average deal age and stage-by-stage funnel conversion from that fictional
data. These numbers demonstrate the calculations; they are not business
results from any company.

## Problem

Sales teams drown in spreadsheets: pipeline value is stale, forecasts are
gut-feel, and nobody can answer "what will we actually close this quarter?"
This project explores the core of a modern CRM — a visual pipeline where every
deal carries a stage probability, so the forecast is arithmetic, not optimism.

## Features

- **Dashboard** — open pipeline, weighted forecast, win rate, average deal age,
  deals-by-stage chart, recent activity feed
- **Deals Kanban** — six stages (Prospecting → Won/Lost) with probabilities,
  drag-and-drop between stages, live weighted-forecast updates, search + owner filter
- **Companies** — searchable/filterable accounts with contact counts and open-pipeline rollups
- **Contacts** — lifecycle stages (Lead / MQL / SQL / Customer), role and company
- **Tasks** — Overdue / Today / Upcoming / Done grouping, priority, toggle complete
- **Reports** — stage funnel conversion (step + overall) and an owner leaderboard
  ranked by weighted forecast
- **Global search** — `Ctrl+K` command palette across companies, contacts, deals and modules
- **Multiple pipelines** — Core / Enterprise / SMB / Partner switcher, Kanban + list
  view, saved views
- **Record detail drawer** — click any deal/company/contact for Overview, activity
  timeline, Notes, Files and Email tabs
- **Lead Inbox** — scored inbound leads, qualify and convert to contact
- **Newsletter** — subscribers, lists and consent status
- **Careers** — applications inbox with hiring-stage pipeline
- **Quotes, Settings, Privacy & Security** — teams/users, roles & permissions,
  products, custom fields, email templates, automations, import/export, API keys,
  webhooks, audit log, consent/data-requests/TOTP
- **Custom report builder** — metric × grouping chart with saved reports;
  notifications panel; role switcher (own/team/all visibility); create-record modal
- Demo mutations persist in `localStorage` (Reset demo data in the sidebar)
- Dark, responsive UI; works fully offline (no CDNs, charts are hand-rolled)

Demo dataset: 14 companies · 20 contacts · 24 deals · 12 tasks, with task/deal
dates generated relative to today so the demo always looks alive.

## Run locally

No build step, no dependencies. Any static server works:

```bash
cd crm-kanban-dashboard
python3 -m http.server 8000
# open http://localhost:8000
```

Or simply open `index.html` in a browser.

Verify the metric math and data integrity:

```bash
node scripts/verify.mjs
```

## Architecture

```
index.html          Shell: sidebar, topbar, view containers, search modal
css/styles.css      Dark theme, Kanban, tables, responsive layout
js/data.js          Fictional seed data (companies, contacts, deals, tasks)
js/metrics.js       Pure metric functions shared by UI + tests
js/app.js           Rendering, drag-and-drop, filters, global search
scripts/verify.mjs  Data-integrity + metric-math checks
docs/schema.sql     Postgres/Supabase schema design for a real backend
docs/FEATURE_CHECKLIST.md  Implemented vs planned generic CRM features
```

State is in-memory for the demo; every render recomputes metrics from the
single `data` object, so a drag-and-drop stage change flows through the KPI
cards, charts, funnel and leaderboard consistently.

## Data model

`companies 1—n contacts`, `companies 1—n deals`, `contacts 1—n deals`,
`deals 1—n tasks`, plus `pipeline_stages` (label + probability + order) and an
`activities` feed. The full relational design — including quotes/products,
automation rules, API keys, webhooks, email templates, custom fields, teams
and roles — is in [`docs/schema.sql`](docs/schema.sql), with Row Level Security
policy examples (admin/manager see all; members see own + team records).

## Design decisions

- **Probabilities live on stages, not deals.** One source of truth; the weighted
  forecast is `SUM(value × stage_probability)` — in SQL that's a join + aggregate
  (see the `deal_forecast` view in the schema), in JS it's one `reduce`.
- **Money as integer cents in the schema** (`value_cents bigint`) to avoid
  floating-point drift; the demo seed uses whole dollars for readability.
- **Funnel honesty:** the demo doesn't record the stage at which lost deals died,
  so lost deals are excluded from funnel conversion rather than guessed. The
  schema adds `deal_stage_history` to fix this properly in a backend version.
- **Metrics as pure functions** (`js/metrics.js`) shared between the UI and the
  verification script — the numbers on screen are the numbers under test.
- **Zero dependencies** for the MVP: instant load, works offline, nothing to
  break. The roadmap swaps the data layer, not the product thinking.

## Tech stack

Vanilla HTML/CSS/JavaScript (this MVP) · Node (verification script) ·
Postgres/Supabase schema design (`docs/schema.sql`)

## Roadmap

1. **Backend:** Supabase/Postgres using `docs/schema.sql`, Auth + RLS, realtime stage updates
2. **Quotes UI:** quote builder from a deal, product catalog, PDF export
3. **Import/export:** CSV import with column mapping, per-module export
4. **Automations:** trigger → condition → action rules with run history
5. **Notifications & audit log:** stage-change/task-due events, before/after history
6. **Custom fields & email templates** with merge fields
7. **API keys & webhooks** management UI
8. React + TypeScript frontend once the data layer is live

See [`docs/FEATURE_CHECKLIST.md`](docs/FEATURE_CHECKLIST.md) for the full
implemented-vs-planned map.

## License

MIT — see [LICENSE](LICENSE). Built by Surya Kushal Ganti.
