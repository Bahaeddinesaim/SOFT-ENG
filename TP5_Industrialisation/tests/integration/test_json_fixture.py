"""Fixture JSON utilisée comme frontière de fichier supplémentaire."""

import json
from pathlib import Path

import pandas as pd

from src.sales_processing import run_pipeline


def test_json_fixture_to_pipeline(tmp_path: Path, sales_data: pd.DataFrame) -> None:
    """Vérifier test json fixture to pipeline."""
    fixture = tmp_path / "sales.json"
    fixture.write_text(sales_data.to_json(orient="records"), encoding="utf-8")
    records = json.loads(fixture.read_text(encoding="utf-8"))
    source = tmp_path / "sales.csv"
    pd.DataFrame(records).to_csv(source, index=False)
    result = run_pipeline(source, tmp_path / "summary.csv")
    assert result.loc[0, "total_revenue"] == 25.0
