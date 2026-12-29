import pandas as pd
from fastapi.testclient import TestClient

from source_api import app as source
from source_api.generate import write


def test_every_endpoint_matches_truth_row_counts(tmp_path, monkeypatch):
    write(out_dir=tmp_path)  # fresh truth data, so the test needs no setup
    monkeypatch.setattr(source, "TRUTH_DIR", tmp_path)
    source.records.cache_clear()
    client = TestClient(source.app)

    for endpoint in source.ENDPOINTS:
        rows = []
        while True:
            response = client.get(f"/v1/{endpoint}", params={"offset": len(rows)})
            response.raise_for_status()
            page = response.json()
            if not page["data"]:
                break
            rows.extend(page["data"])

        expected = len(pd.read_parquet(tmp_path / f"{endpoint}.parquet"))
        assert len(rows) == page["total"] == expected, endpoint

    source.records.cache_clear()  # don't leave test data cached
