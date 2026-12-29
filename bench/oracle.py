"""Work out the five final tables from truth/ alone and compare them with the warehouse.

Nothing here may import from, or copy, the ingester or the dbt models.
"""

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TRUTH_DIR = ROOT / "truth"
DB_PATH = ROOT / "data" / "warehouse.duckdb"

KEYS = {
    "dim_customers": "customer_id",
    "dim_products": "product_id",
    "fct_orders": "order_id",
    "fct_daily_revenue": "order_date",
    "mart_customer_ltv": "customer_id",
}
TOLERANCE = 0.005  # half a paisa, because pandas adds money as floats


def expected_tables(truth_dir: Path = TRUTH_DIR) -> dict[str, pd.DataFrame]:
    def read(name):
        return pd.read_parquet(truth_dir / f"{name}.parquet")

    customers, products = read("customers"), read("products")
    orders, items, payments = read("orders"), read("order_items"), read("payments")

    items["line_total"] = items["quantity"] * items["unit_price"]
    per_order = items.groupby("order_id")[["quantity", "line_total"]].sum()
    paid = payments.groupby("order_id")["amount"].sum()

    fct = orders.set_index("order_id")
    fct["order_date"] = fct["ordered_at"].dt.normalize()
    fct["item_count"] = per_order["quantity"].reindex(fct.index).fillna(0)
    fct["gross_amount"] = per_order["line_total"].reindex(fct.index).fillna(0)
    fct["paid_amount"] = paid.reindex(fct.index).fillna(0)
    fct["revenue"] = fct["paid_amount"].where(fct["status"] != "cancelled", 0)
    fct = fct.reset_index()

    daily = fct.groupby("order_date", as_index=False).agg(
        order_count=("order_id", "size"), revenue=("revenue", "sum")
    )

    history = fct.groupby("customer_id").agg(
        order_count=("order_id", "size"),
        lifetime_revenue=("revenue", "sum"),
        first_order_at=("ordered_at", "min"),
        last_order_at=("ordered_at", "max"),
    )
    ltv = customers[["customer_id", "name"]].rename(columns={"name": "customer_name"})
    ltv = ltv.join(history, on="customer_id")
    ltv = ltv.fillna({"order_count": 0, "lifetime_revenue": 0})

    return {
        "dim_customers": customers.rename(columns={"name": "customer_name"}),
        "dim_products": products.rename(columns={"name": "product_name"}),
        "fct_orders": fct.drop(columns="ordered_at"),
        "fct_daily_revenue": daily,
        "mart_customer_ltv": ltv,
    }


def compare(expected: pd.DataFrame, actual: pd.DataFrame, key: str) -> dict[str, int]:
    duplicate = int(actual[key].duplicated().sum())
    expected = expected.set_index(key)
    actual = actual.drop_duplicates(key).set_index(key)
    shared = expected.index.intersection(actual.index)

    wrong = 0
    # a column on only one side makes every shared cell in it wrong
    for column in expected.columns.symmetric_difference(actual.columns):
        wrong += len(shared)
    for column in expected.columns.intersection(actual.columns):
        want, got = expected.loc[shared, column], actual.loc[shared, column]
        if pd.api.types.is_numeric_dtype(want) and pd.api.types.is_numeric_dtype(got):
            same = (want - got).abs() < TOLERANCE
        else:
            same = want == got
        same = same.fillna(False).astype(bool) | (want.isna() & got.isna())
        wrong += int((~same).sum())

    return {
        "wrong": wrong,
        "missing": len(expected.index.difference(actual.index)),
        "extra": len(actual.index.difference(expected.index)),
        "duplicate": duplicate,
    }


def main(db_path: Path = DB_PATH) -> int:
    total = 0
    with duckdb.connect(str(db_path), read_only=True) as con:
        for name, expected in expected_tables().items():
            actual = con.execute(f"select * from main.{name}").df()
            counts = compare(expected, actual, KEYS[name])
            differences = sum(counts.values())
            total += differences
            detail = ", ".join(f"{k} {v}" for k, v in counts.items() if v)
            print(f"{name}: {differences} differences" + (f" ({detail})" if detail else ""))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(*map(Path, sys.argv[1:2])))
