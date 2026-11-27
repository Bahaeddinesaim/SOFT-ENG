import pandas as pd
import pytest

from src.sales_processing import clean_sales_data


def test_duplicates(dirty_sales_data: pd.DataFrame) -> None:
    """Vérifier test duplicates."""
    assert len(clean_sales_data(dirty_sales_data)) == 2


@pytest.mark.parametrize(
    "column,value",
    [
        ("quantity", -1),
        ("quantity", "invalid"),
        ("unit_price", -2),
        ("discount", 1.2),
        ("unit_price", float("inf")),
    ],
)
def test_invalid(sales_data: pd.DataFrame, column: str, value: object) -> None:
    """Vérifier test invalid."""
    dirty = sales_data.astype({column: "object"})
    dirty.loc[0, column] = value
    assert clean_sales_data(dirty).order_id.tolist() == [2]


def test_country(dirty_sales_data: pd.DataFrame) -> None:
    """Vérifier test country."""
    assert clean_sales_data(dirty_sales_data).loc[1, "customer_country"] == "Unknown"


def test_no_mutation(dirty_sales_data: pd.DataFrame) -> None:
    """Vérifier test no mutation."""
    before = dirty_sales_data.copy(deep=True)
    clean_sales_data(dirty_sales_data)
    pd.testing.assert_frame_equal(before, dirty_sales_data)
