"""Prepare narrow, reproducible dbt seed CSVs from RetailIQ's processed data."""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIELDS = {
    "raw_sales": ("fact_sales.csv", ["line_id", "order_id", "order_date", "channel_id", "status",
        "fulfilled_qty", "returned_qty", "gross_sales_paise", "discount_paise", "refund_paise",
        "net_revenue_paise", "cogs_paise", "gross_profit_paise", "channel_fee_paise",
        "shipping_paise", "return_cost_paise", "contribution_paise"]),
    "raw_channels": ("dim_channel.csv", ["channel_id", "channel"]),
}

def locate(name):
    for base in (ROOT / "data/processed", ROOT / "reports/powerbi/data"):
        path = base / name
        if path.is_file():
            return path
    raise FileNotFoundError(f"{name} not found; run python -m pipelines.build in the repo root.")

def prepare(limit=None):
    if limit is not None and limit <= 0:
        raise ValueError("limit must be positive")
    dest = HERE / "seeds"
    dest.mkdir(exist_ok=True)
    for table, (filename, fields) in FIELDS.items():
        source = locate(filename)
        count = 0
        with source.open(newline="", encoding="utf-8-sig") as inp, (dest / f"{table}.csv").open("w", newline="", encoding="utf-8") as out:
            reader = csv.DictReader(inp)
            missing = set(fields) - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"{source}: missing {sorted(missing)}")
            writer = csv.DictWriter(out, fieldnames=fields)
            writer.writeheader()
            for row in reader:
                if table == "raw_sales" and limit is not None and count >= limit:
                    break
                writer.writerow({key: row[key] for key in fields})
                count += 1
        if not count:
            raise ValueError(f"{source} is empty")
        print(f"{table}: {count:,} rows from {source.relative_to(ROOT)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="Optional sales row cap for a small cloud practice run")
    prepare(parser.parse_args().limit)
