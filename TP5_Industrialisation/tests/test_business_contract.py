"""Contrats hérités du TP1 et cas limites de traitement."""

import os
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest
import requests

from src.sales_processing import (
    calculate_order_revenue,
    clean_sales_data,
    load_exchange_rate,
    run_pipeline,
    summarize_revenue_by_category,
)


@pytest.mark.parametrize("discount,expected", [(None, 20.0), (0.0, 20.0), (1.0, 0.0)])
def test_discount_boundaries(
    sales_data: pd.DataFrame, discount: float, expected: float
) -> None:
    """Vérifier test discount boundaries."""
    sales_data.loc[0, "discount"] = discount
    cleaned = clean_sales_data(sales_data)
    result = calculate_order_revenue(cleaned)
    assert result.loc[0, "revenue"] == expected


def test_zero_price_is_kept(sales_data: pd.DataFrame) -> None:
    """Vérifier test zero price is kept."""
    sales_data.loc[0, "unit_price"] = 0
    assert len(clean_sales_data(sales_data)) == 2


def test_bad_date_removed(sales_data: pd.DataFrame) -> None:
    """Vérifier test bad date removed."""
    sales_data.loc[0, "order_date"] = "invalid"
    assert clean_sales_data(sales_data).order_id.tolist() == [2]


def test_mixed_date_formats(sales_data: pd.DataFrame) -> None:
    """Vérifier test mixed date formats."""
    sales_data.loc[0, "order_date"] = "2026/01/01"
    assert len(clean_sales_data(sales_data)) == 2


def test_quantity_conversion_matches_tp1(sales_data: pd.DataFrame) -> None:
    """Vérifier test quantity conversion matches tp1."""
    sales_data["quantity"] = [2.8, 1.0]
    assert clean_sales_data(sales_data).quantity.tolist() == [2, 1]


def test_summary_counts_unique_orders(sales_data: pd.DataFrame) -> None:
    """Vérifier test summary counts unique orders."""
    sales_data["order_id"] = [1, 1]
    result = summarize_revenue_by_category(calculate_order_revenue(sales_data))
    assert result.loc[0, "order_count"] == 1
    assert result.loc[0, "total_revenue"] == 25.0


def test_original_csv(tmp_path: Path) -> None:
    """Vérifier test original csv."""
    source = Path(__file__).resolve().parents[1] / "data/sales_data.csv"
    result = run_pipeline(source, tmp_path / "result.csv")
    assert result.product_category.tolist() == [
        "Electronics",
        "Home",
        "Office",
        "Books",
    ]
    assert result.total_revenue.tolist() == pytest.approx([668.5, 189.0, 174.0, 167.0])
    assert result.total_revenue.sum() == pytest.approx(1198.5)


def test_export_failure_is_not_swallowed(
    tmp_path: Path, sales_data: pd.DataFrame
) -> None:
    """Propager l’erreur système quand la cible d’export est un dossier."""
    source = tmp_path / "source.csv"
    sales_data.to_csv(source, index=False)
    target = tmp_path / "is_a_directory"
    target.mkdir()
    expected_error = PermissionError if os.name == "nt" else IsADirectoryError
    with pytest.raises(expected_error):
        run_pipeline(source, target)
    assert target.is_dir()


def test_only_invalid_rows_produces_empty_summary(
    tmp_path: Path, sales_data: pd.DataFrame
) -> None:
    """Vérifier test only invalid rows produces empty summary."""
    sales_data["quantity"] = -1
    source = tmp_path / "source.csv"
    sales_data.to_csv(source, index=False)
    result = run_pipeline(source, tmp_path / "summary.csv")
    assert result.empty
    assert list(pd.read_csv(tmp_path / "summary.csv")) == list(result)


def test_exchange_http_error() -> None:
    """Vérifier test exchange http error."""
    with patch("src.sales_processing.requests.get") as get:
        get.return_value.raise_for_status.side_effect = requests.HTTPError("503")
        with pytest.raises(requests.HTTPError):
            load_exchange_rate("EUR", "USD")
