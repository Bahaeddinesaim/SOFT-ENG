import pandas as pd

from src.sales_processing import calculate_order_revenue, summarize_revenue_by_category


def test_columns(sales_data: pd.DataFrame) -> None:
    """Vérifier test columns."""
    result = summarize_revenue_by_category(calculate_order_revenue(sales_data))
    assert list(result) == [
        "product_category",
        "total_revenue",
        "order_count",
        "total_quantity",
    ]


def test_values(sales_data: pd.DataFrame) -> None:
    """Vérifier test values."""
    result = summarize_revenue_by_category(calculate_order_revenue(sales_data))
    assert result.to_dict("records") == [
        {
            "product_category": "Books",
            "total_revenue": 25.0,
            "order_count": 2,
            "total_quantity": 3,
        }
    ]
