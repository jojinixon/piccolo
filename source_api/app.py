"""Mock API that serves the truth data: the upstream system we will break later."""

import json
from functools import lru_cache

import pandas as pd
from fastapi import FastAPI, HTTPException, Query

from source_api.generate import TRUTH_DIR

ENDPOINTS = ("customers", "products", "orders", "order_items", "payments")

app = FastAPI(title="Piccolo source API")


@lru_cache  # read each file once; restart the API after regenerating the data
def records(endpoint: str) -> list[dict]:
    table = pd.read_parquet(TRUTH_DIR / f"{endpoint}.parquet")
    return json.loads(table.to_json(orient="records", date_format="iso"))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/v1/{endpoint}")
def list_records(
    endpoint: str,
    limit: int = Query(500, ge=1, le=1000),
    offset: int = Query(0, ge=0),
) -> dict:
    if endpoint not in ENDPOINTS:
        raise HTTPException(status_code=404, detail="Unknown endpoint")
    rows = records(endpoint)
    return {"total": len(rows), "data": rows[offset : offset + limit]}
