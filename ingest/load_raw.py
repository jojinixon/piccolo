"""Copy every API record into DuckDB as raw JSON, without judging it."""

import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import httpx
import pandas as pd

ENDPOINTS = ("customers", "products", "orders", "order_items", "payments")
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "warehouse.duckdb"
PAGE_SIZE = 500


def fetch_all(client: httpx.Client, endpoint: str) -> list:
    rows = []
    while True:
        response = client.get(
            f"/v1/{endpoint}", params={"limit": PAGE_SIZE, "offset": len(rows)}
        )
        response.raise_for_status()
        page = response.json()["data"]
        rows.extend(page)
        if len(page) < PAGE_SIZE:  # a short page is the last one
            return rows


def load(base_url: str = "http://127.0.0.1:8000", db_path: Path = DB_PATH) -> str:
    # Fetch everything first, so a failed request never leaves half a run.
    with httpx.Client(base_url=base_url, timeout=30) as client:
        fetched = {name: fetch_all(client, name) for name in ENDPOINTS}

    now = datetime.now(timezone.utc)
    run_id = now.strftime("%Y%m%dT%H%M%S%f")  # sorts by time as text
    batch = pd.DataFrame(
        [
            (name, run_id, now, json.dumps(record))
            for name, records in fetched.items()
            for record in records
        ],
        columns=["endpoint", "run_id", "loaded_at", "payload"],
    )

    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as con:
        con.begin()  # all five endpoints are saved, or none
        con.execute("create schema if not exists raw")
        con.execute(
            """
            create table if not exists raw.api_records (
                endpoint varchar, run_id varchar,
                loaded_at timestamptz, payload json
            )
            """
        )
        con.register("batch", batch)
        con.execute("insert into raw.api_records select * from batch")
        con.commit()  # leaving the block without this rolls everything back
    return run_id


if __name__ == "__main__":
    print(f"loaded run {load()}")
