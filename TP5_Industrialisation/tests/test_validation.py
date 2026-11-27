import pandas as pd
import pytest

from src.sales_processing import validate_required_columns


def test_valid(sales_data: pd.DataFrame) -> None:
    """Vérifier test valid."""
    assert validate_required_columns(sales_data) is None


def test_missing(sales_data: pd.DataFrame) -> None:
    """Vérifier test missing."""
    with pytest.raises(ValueError):
        validate_required_columns(sales_data.drop(columns="quantity"))


def test_message(sales_data: pd.DataFrame) -> None:
    """Vérifier test message."""
    with pytest.raises(ValueError, match="quantity"):
        validate_required_columns(sales_data.drop(columns="quantity"))
