import pandas as pd
import pytest


@pytest.fixture
def sales_data() -> pd.DataFrame:
    """Fixture sales data."""
    return pd.DataFrame(
        {
            "order_date": ["2026-01-01", "2026-01-02"],
            "is_priority": [False, False],
            "order_id": [1, 2],
            "product_category": ["Books", "Books"],
            "quantity": [2, 1],
            "unit_price": [10.0, 5.0],
            "discount": [0.0, 0.0],
            "customer_country": ["France", "France"],
        }
    )


@pytest.fixture
def dirty_sales_data(sales_data: pd.DataFrame) -> pd.DataFrame:
    """Fixture dirty sales data."""
    dirty = pd.concat([sales_data, sales_data.iloc[[0]]], ignore_index=True)
    dirty.loc[1, "customer_country"] = None
    return dirty
