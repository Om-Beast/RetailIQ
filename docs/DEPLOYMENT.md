# Deployment and GitHub publication

The delivered website is a static Vite build and can run on free static hosting. The Python API is independently runnable and is not implicitly hosted with the web demo.

## Vercel frontend

Import the GitHub repository in Vercel. Use framework preset Vite, install command `npm ci`, build command `npm run build` and output directory `dist`. The data and downloads live in `frontend/public`; ensure those generated files are committed before the build. There are no paid services or environment secrets in demo mode. Verify the generated URL, channel/category/warehouse filtering and an Excel download.

## Render backend, optional

Create a Python web service from the repository, install `requirements.txt`, and run `python -m pipelines.build` during build to create the SQLite file. Start with `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`. Regeneration after an ephemeral filesystem restart may be necessary. Verify `/api/health`, `/docs` and a combined filter. Configure allowed CORS origins if serving a separate live API client. The supplied static UI does not call this backend by default.

Free-tier availability and quotas can change. No paid account or hosted database was provisioned. A separate Render or Vercel deployment is not claimed unless the final delivery status records a verified URL.

## Publish to the intended GitHub account

The source is published under Om-Beast/RetailIQ. To work with the repository in your own WSL terminal:

```bash
gh auth login
gh api user --jq .login
```

Continue only if the returned login is **Om-Beast**. If the source folder already contains a Git history, preserve it; otherwise run `git init -b main`, add the files and commit them. Then:

```bash
gh repo create Om-Beast/RetailIQ --public --source . --remote github --push --description "Fashion retail decision support: FIFO inventory ageing, return-adjusted profitability, 32 SQL analyses, Excel MIS and an interactive dashboard. Synthetic data."
gh repo edit Om-Beast/RetailIQ --add-topic retail-analytics --add-topic business-intelligence --add-topic data-analysis --add-topic postgresql --add-topic excel --add-topic powerbi --add-topic fastapi --add-topic react --add-topic inventory-management
```

Public publication is a deliberate step. If you prefer a private repository, replace `--public` with `--private`. Confirm that all data is synthetic and no local credentials or `.env` files are committed. The included `.env.example` contains only local demo values.
