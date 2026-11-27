import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pandas as pd
import pytest

from src.sales_processing import run_pipeline
from src.storage import export_to_sqlite


@pytest.fixture
def database() -> Iterator[sqlite3.Connection]:
    """Fixture database."""
    connection = sqlite3.connect(":memory:")
    yield connection
    connection.close()


def test_summary_can_be_written_and_read_from_sqlite(
    database: sqlite3.Connection,
) -> None:
    """Vérifier test summary can be written and read from sqlite."""
    summary = pd.DataFrame(
        {
            "product_category": ["Books"],
            "total_revenue": [25.0],
            "order_count": [2],
            "total_quantity": [3],
        }
    )
    export_to_sqlite(summary, database)
    assert database.execute(
        "SELECT product_category, total_revenue FROM summary"
    ).fetchall() == [("Books", 25.0)]


def test_pipeline_sqlite_roundtrip(
    database: sqlite3.Connection, sales_data: pd.DataFrame, tmp_path: Path
) -> None:
    """Vérifier test pipeline sqlite roundtrip."""
    source = tmp_path / "sales.csv"
    sales_data.loc[1, "product_category"] = "Games"
    sales_data.to_csv(source, index=False)
    summary = run_pipeline(source, tmp_path / "summary.csv")
    export_to_sqlite(summary, database)
    restored = pd.read_sql_query(
        "SELECT * FROM summary ORDER BY product_category", database
    )
    pd.testing.assert_frame_equal(
        summary.sort_values("product_category").reset_index(drop=True), restored
    )
    assert len(restored) == 2
    assert restored.total_revenue.sum() == 25.0
