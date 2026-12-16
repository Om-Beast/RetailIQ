# RetailIQ: dbt analytics engineering extension

This independent extension uses RetailIQ's **synthetic** retail data and existing financial contract in [business definitions](../docs/BUSINESS_DEFINITIONS.md). It does not replace the existing pipeline. Seed files are generated from the existing fact_sales and dim_channel CSVs. The example is a portfolio-sized batch pipeline; a production implementation would use warehouse ingestion and incremental models rather than large dbt seeds.

## Local run (DuckDB, no cloud account)
From the repository root (Python 3.11 recommended):

```bash
python -m venv .venv-dbt
source .venv-dbt/bin/activate
pip install "dbt-duckdb>=1.9,<2"
python analytics_dbt/prepare_seeds.py
cd analytics_dbt
dbt debug --profiles-dir .
dbt build --profiles-dir .
dbt docs generate --profiles-dir .
```

If source CSVs are missing, use the existing RetailIQ build instructions first. The full run should consume the complete sales extract; do not claim the full row count until the seed preparation output confirms it.

Lineage: raw_sales → stg_sales → mart_daily_channel; raw_channels → stg_channels → mart_daily_channel.

The model preserves exact integer-paise financial totals, counts distinct fulfilled orders, and returns NULL for ratios with a zero denominator. Tests verify uniqueness, nulls, channel foreign keys, status values, financial identities, valid quantities, mart grain and per-day/channel reconciliation. The mart cannot be summed for distinct order counts across categories or averaged for ratios: recompute from the base grain.

## Optional cloud practice (not executed here)
Use a dedicated sandbox dataset/schema and a small sample. Follow the [Snowflake](https://docs.getdbt.com/guides/snowflake) or [BigQuery](https://docs.getdbt.com/guides/bigquery) connection guide. Create an account/project yourself and review billing, permissions and quotas. Never commit credentials.

1. Install the appropriate adapter in a separate environment (dbt-snowflake or dbt-bigquery).
2. From the repository root run `python analytics_dbt/prepare_seeds.py --limit 1000`.
3. Copy the desired target from profiles.cloud.example.yml into a local profiles.yml outside version control. For BigQuery OAuth, authenticate using Google Cloud CLI application-default credentials. For Snowflake, set environment variables locally.
4. From analytics_dbt run `dbt debug --target snowflake` or `dbt debug --target bigquery`, then `dbt build --target <target>`.
5. Check actual warehouse query history and compare mart totals with the local run over the same sample. Remove practice resources after use.

The cloud profiles are examples only, not evidence of hands-on cloud usage. No cloud resources were provisioned, and no cloud execution or billing is claimed.

## Interview walkthrough
- Why a join can inflate revenue: joining one sales line to multiple dimension rows multiplies facts. The unique channel key and relationship test enforce the expected many-to-one join; the reconciliation test checks the result.
- Why use exact paise: no floating-point rounding on money totals; ratios are derived separately.
- What happens when a test fails: inspect the failing rows, fix the upstream issue or metric contract, rerun the build, and avoid publishing unvalidated data.
