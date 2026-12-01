# Run RetailIQ on Windows with WSL Ubuntu

Use Python **3.12** and Node.js **24 LTS** for the tested dependency set. The lightweight demo needs no paid service, running PostgreSQL process or Docker. Work on one build at a time with about 3 GB of WSL memory available.

## Fastest web demo

The generated extract is included. From the project directory:

```bash
npm ci
npm run dev
```

Open the Vite URL printed in the terminal. Filters, SKU detail, CSV exports, report downloads and all pages work from the supplied static data. No backend is required for this hosted-demo mode. To serve a production build:

```bash
npm run build
python3 scripts/start_demo.py
```

## Python analytics and API

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pipelines.build
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Open `http://localhost:8000/docs` for interactive OpenAPI documentation. Requests such as `/api/kpis?start=2026-09-01&end=2026-11-30&channel=2&category=Jeans&warehouse=1` validate dates, dimensions and query limits. The static web app and API are independent clients of the same analytical definition. The Vite development proxy supports `/api` requests, but the delivered UI intentionally uses the compact extract and does not claim to be connected to a live database.

To regenerate the entire deterministic dataset, use `python -m pipelines.build`. That creates raw/cleaned data, a fresh SQLite database and analytical/static exports. It does not manufacture a Power BI report. XLSX source generation has a separate authoring-runtime requirement documented in EXCEL_GUIDE.md; the included XLSX deliverables open normally on Windows.

## Optional PostgreSQL

PostgreSQL is valuable for SQL review, but the SQLite demo is lighter. If Docker is available:

```bash
docker compose up -d
python scripts/schema.py
psql postgresql://retailiq:retailiq@localhost:5432/retailiq -f database/schema/001_create_tables.sql
psql postgresql://retailiq:retailiq@localhost:5432/retailiq -f database/load.sql
psql postgresql://retailiq:retailiq@localhost:5432/retailiq -f database/views/reporting.sql
```

Run psql on the WSL host from the project root so `\copy` can read local CSV paths. Load is a transactional full refresh. The example credentials are for a local demonstration only. To use this backend store:

```bash
export DATABASE_URL=postgresql://retailiq:retailiq@localhost:5432/retailiq
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Inventory/forecast analytical sources continue reading the generated processed CSVs from the same build; do not mix different database and CSV build versions. A networked PostgreSQL/Docker run was not available for verification in the build environment. `npm run test:postgres` provides executed verification using embedded PostgreSQL without Docker.

## Checks

```bash
python -m unittest discover -s tests -v
node --experimental-strip-types scripts/test_frontend.mts
npm run test:postgres
npm run lint
npm run build
```

The complete test suite expects the included generated workbooks. The GitHub Actions file provides these checks but has not itself run in GitHub until a repository is created and CI executes there. See the actual local evidence in `docs/validation/`.

## Troubleshooting

- Keep date filters inside the provided observation period; undefined rates appear as n.a.
- After rebuilding CSVs while the API is running, restart FastAPI because its full-history inventory helper is cached per process.
- If memory is tight, stop Power BI Desktop and Docker while building the frontend or executing embedded PostgreSQL tests.
- If a changed dependency manifest makes npm ci report a lockfile mismatch, update the lock using npm install before committing both files.
- Do not reuse the same database with a different generated extract. Run a consistent full load and rebuild.
