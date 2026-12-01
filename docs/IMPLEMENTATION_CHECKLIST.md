# Delivery and verification checklist

Use this list with the execution evidence in `docs/validation/`. A generated source file is not proof that its native application was tested.

| Area | Status | Evidence / remaining work |
|---|---|---|
| Seeded retail dataset at requested scale | Implemented and verified | 155,069 lines, 12,000 customer records, 1,280 SKUs, 24 months |
| Raw/clean/analytical separation | Implemented and verified | Raw exports, processed facts, manifests and compact demo extract |
| Dirty-source audit and recovery | Implemented and verified | 268 exceptions; authoritative operational ledgers preserved |
| Revenue, returns and COGS | Implemented and verified | Exact paise accounting bridges and partial/damaged-return checks |
| Inventory movements and FIFO ageing | Implemented and verified | Per-position movement and layer reconciliation; original receipt dates |
| Safety stock/reorder/MOQ/cover | Implemented and verified | Zero-day demand, on-order stock and calculation detail |
| Turnover/GMROI/sell-through | Implemented and verified | Executed SQL; documented sampled inventory mean and period basis |
| Customer RFM/cohorts/affinity | Implemented and verified | Historical segments and observed cohort periods; no predictive CLV |
| Deterministic recommendations | Implemented and verified | Replenishment, ageing, returns, channel margin and advisory transfer rules |
| Category demand forecasts | Implemented and verified | Chronological model selection, untouched 56-day test, MAE/WAPE |
| PostgreSQL DDL/constraints/loading/SQL | Implemented and verified | Real embedded PostgreSQL (PGlite), 32 executed analyses |
| Networked PostgreSQL and Docker setup | Implemented but not verified | Scripts supplied; local Docker/psql run required |
| FastAPI and OpenAPI | Implemented and verified | Validated combined filters, pagination, exports and error cases |
| Static React dashboard | Implemented and verified | Build/lint, analytical filter checks and browser checks in validation report |
| Excel workbook and 8 MIS exports | Implemented and verified | Formula evaluation, input-change test, error scan, XLSX integrity and controls |
| Microsoft Excel Desktop execution | Requires manual setup | Open supplied workbook locally and verify intended Excel version |
| Native Excel PivotTables/PivotCharts | Requires manual setup | Genuine source tables and exact assembly instructions; not embedded |
| Native Excel Power Query connections | Requires manual setup | Typed M instructions and CSV sources; not embedded |
| Power BI datasets/DAX/M/theme/model/page assets | Implemented but not verified in Desktop | Source package and reconciliation controls supplied |
| Genuine PBIX/PBIP | Not implemented | Power BI Desktop unavailable; assemble and save using MODEL.md |
| XLSX regeneration on ordinary WSL | Requires manual setup | Tested authoring builder depends on provided artifact runtime; CSV pipeline is portable |
| Case study and recruiter scripts | Implemented and verified | Generated from actual synthetic analytical outputs |
| Interview preparation | Implemented | 64 Q&A, simple explanation and five-day practice plan |
| Public GitHub repository | Published under Om-Beast/RetailIQ | Public visibility explicitly approved by the owner |
| GitHub Actions run | Implemented but not verified in GitHub | Workflow file supplied; local constituent checks executed |
| Vercel/Render-specific deployment | Requires manual setup | Provider instructions supplied; no paid resources provisioned |
| Hosted static demo | See DEPLOYMENT_STATUS.md | Final native deployment result recorded there |
| Hosted FastAPI/database | Not implemented | Local API is tested; not claimed as a deployed backend |
| Original JD/resume comparison | Not implemented | Those files were not attached; mapping uses supplied competency list |
| Causal promotion lift / actual business improvement | Not implemented | No experiment, production adoption or realised improvement is claimed |

The core portfolio implementation is designed to work with its included static data and workbooks. The manual items above are explicit native-tool/account requirements, not hidden placeholder pages.
