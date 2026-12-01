# RetailIQ

**Fashion Retail Intelligence & Decision Support**  
Turn retail data into profitable business decisions.

An independent business-analytics portfolio by **Om Kesharwani**, IIITDM Jabalpur, B.Tech 2027. RetailIQ helps a fictional fashion retailer understand retained profitability, ageing inventory, supply risk and customer behaviour. Every recommendation is tied to a metric and an explicit assumption.

**155,069 order lines · 12,000 customer records · 1,280 SKUs · 24 months · 32 executed SQL analyses**

This project uses reproducible synthetic data. It has no affiliation with Bene Kleed and contains no real brand transactions or confidential data.

![Actual RetailIQ desktop dashboard](screenshots/dashboard/overview-desktop.jpg)

[Open the deployed demo](https://retailiq-om-fashion-analytics.pluckystingray8.chatgpt.site) · **Private access: ChatGPT sign-in required.**

The hosting operation succeeded. Production browser access stops at its sign-in gate; application interactions were verified in the local desktop/mobile preview.

## Business decisions, not just charts

| Question | Implemented analysis | Decision supported |
|---|---|---|
| Is sales growth improving economics? | Gross-to-contribution bridge; channel/discount mix; returned-order revenue | Review discount depth, fees and channel allocation |
| Which stock locks up capital? | Original FIFO receipt layers, five ageing buckets, dead-stock rules | Pause procurement; assess transfers or controlled clearance |
| Which SKU positions need supply? | 90-day demand including zero days, cover/lead comparison, safety stock and MOQ-rounded orders | Review inbound POs before replenishing |
| Which products need investigation? | SKU profitability, size/colour demand, ABC/Pareto and unit return rates | Protect strong ranges and inspect fit/quality signals |
| Which customers return? | Historical RFM, repeat rate, category affinity and monthly cohorts | Choose a segment-specific retention action |
| Can management trust the report? | Dirty-source audit, exact monetary controls and per-position stock reconciliation | Publish only after validation passes |

The web workspace contains Overview, Sales, Products, Inventory, Customers, Profitability, Forecasting, MIS Reports, Decision Intelligence, Data Quality and Documentation. Global filters, date presets, SKU search, sort, pagination, product/inventory/action detail, CSV export, genuine Excel downloads, theme switching and mobile navigation are implemented.

## Calculated synthetic findings

- Complete-period net revenue: **INR 181,225,300.14**. Contribution after fees, shipping and return processing: **INR 52,999,081.49**. These exclude fixed overhead and tax.
- At 30 Nov 2026, stock cost older than 90 days is **INR 17,934,842**, **62.7%** of the inventory value. That is exposed cost, not promised recoverable cash.
- **211 SKU/warehouse positions**, representing **180 SKUs**, have stock cover below supplier lead time. Suggested replenishment across all positions is **5,496 units**, after including open POs and MOQ rounding.
- In Sep–Nov 2026, Fashion Marketplace has **−8.5% contribution margin**, despite INR 10,439,200.02 retained revenue. Its fees, discounts and return rate require review before further acquisition spend.
- Validation-selected category forecasts have **31.0% mean category test WAPE**, versus **43.3%** for a seasonal-naive baseline. These are unweighted category averages on synthetic data, not production accuracy guarantees.

The [calculated case study](docs/business-case-study/CASE_STUDY.md) explains seven findings, root-cause hypotheses, actions, arithmetic scenarios and limitations. Nothing claims that the recommendations already improved a real company's performance.

## Run the demonstration

The complete downloadable package includes a production build. A GitHub clone starts with the source-development commands below. With the complete package and Python installed:

```bash
python scripts/start_demo.py
```

Open the printed localhost URL. For source development, use Node 24:

```bash
npm ci
npm run dev
```

The compact static extract, Power BI-ready source tables and finished reports are included. Large raw/processed working tables and SQLite are regenerated with `python -m pipelines.build`, keeping the GitHub repository smaller. The interactive demo requires no paid service or database server. The [WSL installation guide](docs/INSTALLATION.md) explains the low-memory setup and optional PostgreSQL path.

## Analytics and API

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pipelines.build
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Open `http://localhost:8000/docs`. There are 13 OpenAPI paths covering KPIs, sales/channels, products, inventory, customers, profitability, forecasts, recommendations, quality and exports. Query parameters are validated; store reads are parameterised. Default mode uses SQLite. Set DATABASE_URL after loading PostgreSQL to use that store.

The delivered UI calculates from a compact static ledger. FastAPI is separately runnable and locally tested; the UI does not pretend to be connected to a live hosted database.

## Architecture and model

![RetailIQ architecture](docs/architecture/architecture.svg)

Python generates and cleans source data; one financial contract feeds SQL, APIs, CSV analytical outputs and compact browser tuples. Facts use explicit grains. Returns are aggregated once per sales line, while inventory stays a point-in-time balance. The demo database is atomically rebuilt and PostgreSQL loading uses a transaction.

See the [ER diagram](docs/architecture/er-diagram.svg), [star schema](docs/architecture/star-schema.svg), [PostgreSQL DDL](database/schema/001_create_tables.sql), [data dictionary](docs/DATA_DICTIONARY.md) and [business definitions](docs/BUSINESS_DEFINITIONS.md). Seven dimensions support sales, return, snapshot, movement, PO and target facts. Remaining receipt layers provide auditable stock age.

## Portfolio deliverables

| Deliverable | Location |
|---|---|
| Main Excel analysis workbook, 14 sheets | [RetailIQ_Business_Analytics.xlsx](reports/excel/RetailIQ_Business_Analytics.xlsx) |
| Eight MIS workbooks and CSV extracts | [reports/mis](reports/mis) |
| Power BI sources, 41 measures, M, theme, relationships and page designs | [Power BI package](reports/powerbi/MODEL.md) |
| 32 SQL questions, solutions, actual samples and actions | [SQL portfolio](database/queries/README.md) |
| One-page recruiter overview PDF | [RetailIQ_Overview.pdf](docs/recruiter-pack/RetailIQ_Overview.pdf) |
| Three-page calculated business case PDF | [RetailIQ_Business_Case_Study.pdf](docs/recruiter-pack/RetailIQ_Business_Case_Study.pdf) |
| Sixty-four interview Q&A and five-day practice plan | [INTERVIEW_GUIDE.md](docs/interview-guide/INTERVIEW_GUIDE.md) |
| HR, product and technical scripts | [DEMO_SCRIPTS.md](docs/recruiter-pack/DEMO_SCRIPTS.md) |
| Honest resume bullets | [RESUME_BULLETS.md](docs/recruiter-pack/RESUME_BULLETS.md) |
| LinkedIn announcement draft | [LINKEDIN_POST.md](docs/recruiter-pack/LINKEDIN_POST.md) |
| Job competency demonstration mapping | [REQUIREMENTS_AND_COMPETENCIES.md](docs/REQUIREMENTS_AND_COMPETENCIES.md) |
| Full status and manual native-tool steps | [IMPLEMENTATION_CHECKLIST.md](docs/IMPLEMENTATION_CHECKLIST.md) |

The Excel workbook contains working scalar formulas, source tables, validation, conditional formatting and regular native charts. It does **not** embed native PivotTables, PivotCharts or Power Query connections. [EXCEL_GUIDE.md](docs/EXCEL_GUIDE.md) explains their precise native setup. Power BI-ready assets are supplied; a genuine PBIX/PBIP is not included or claimed as tested.

## Verification

```bash
python -m unittest discover -s tests -v
node --experimental-strip-types scripts/test_frontend.mts
npm run test:postgres
npm run lint
npm run build
```

Executed evidence is recorded in [docs/validation](docs/validation):

- 15 pipeline controls covering accounting, returns, dates, keys, stock movement and remaining FIFO layers.
- 22 Python regression/API/export checks.
- 14 TypeScript analytical checks against Python controls.
- 39 embedded PostgreSQL checks, including all 32 SQL analyses and a genuine constraint rejection.
- 23 browser interaction checks, including filtering, search, pagination, detail, date presets, empty state, sorting, theme and downloads. Mobile CSS was checked in a **390×844 iframe viewport**, with 375px client width after the scrollbar; this is not a physical-device test.
- Seven workbook totals reconcile to independent Python controls. An input change proved dependent revenue recalculation before the input was restored. Saved XLSX files were checked for formula errors, and a browser-downloaded workbook matched the original SHA256.

SQL ran in **PGlite's actual PostgreSQL engine compiled to WebAssembly**, not a networked PostgreSQL server. GitHub Actions regenerates the data and runs the Python, TypeScript and PostgreSQL checks, lint and production build. See the [successful publication validation](https://github.com/Om-Beast/RetailIQ/actions/runs/46547675165) and the [continuous validation workflow](https://github.com/Om-Beast/RetailIQ/actions/workflows/ci.yml). Microsoft Desktop feature execution and Docker deployment were not available for verification.

## Technology

React 19, TypeScript, Vite, Tailwind CSS, Recharts, Lucide, FastAPI, Pandas, NumPy, PostgreSQL SQL, a SQLite demo and Python reporting orchestration. Versions are pinned. Optional Docker is limited to a local PostgreSQL service; no microservices, Kubernetes or paid LLM are needed.

## Data provenance and limitations

The [data provenance](docs/DATA_PROVENANCE.md) documents seed 42727, seasonality, linked supply/return patterns and 268 controlled quality issues. Raw and cleaned tables remain separate. Trusted operational ledgers support explicit repair; unresolved keys fail the build.

Stock snapshots are monthly; recent returns are immature. Fulfilled demand is censored by availability. Fee/shipping rules are simplified, and forecasting is category-level. GMROI/turnover use sampled inventory averages. Recommendation impacts are cost exposure or explicitly assumed arithmetic scenarios, never realised business improvements.

The tested automatic XLSX builder uses the supplied artifact authoring runtime, which is not on public npm. Fresh XLSX generation on an ordinary WSL installation therefore needs manual setup or an alternative writer; included XLSX files open normally, and the Python/CSV pipeline uses public dependencies. The original resume and Bene Kleed JD were not attached, so the mapping uses the competencies in the project brief.

Source repository: [Om-Beast/RetailIQ](https://github.com/Om-Beast/RetailIQ). Deployment instructions are in [DEPLOYMENT.md](docs/DEPLOYMENT.md). The hosted demo is private; a hosted Python backend is not claimed.

## Next improvements

Validate real stock reservations and payment/tax settlements; model variable supplier lead times and transport cost; investigate censored demand; test promotion causality; benchmark reporting with a real analyst workflow; assemble native Power BI and Excel pivots on Desktop. These are future validation tasks, not completed claims.

MIT licensed. [Technical references](docs/REFERENCES.md).
