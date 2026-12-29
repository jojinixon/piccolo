from bench.oracle import compare, expected_tables
from source_api.generate import write


def test_oracle_notices_one_wrong_value(tmp_path):
    write(out_dir=tmp_path)
    expected = expected_tables(tmp_path)["fct_orders"]
    actual = expected.copy()
    assert not any(compare(expected, actual, "order_id").values())

    actual.loc[0, "revenue"] += 0.01  # one paisa

    counts = compare(expected, actual, "order_id")
    assert counts == {"wrong": 1, "missing": 0, "extra": 0, "duplicate": 0}
