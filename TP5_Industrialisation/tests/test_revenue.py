import pandas as pd
import pytest

from src.sales_processing import calculate_order_revenue


@pytest.mark.parametrize(
    "quantity,unit_price,discount,expected",
    [
        (2, 50.0, 0.1, 90.0),
        (1, 20.0, 0.0, 20.0),
        (3, 10.0, 0.2, 24.0),
        (0, 20.0, 0.2, 0.0),
    ],
)
def test_revenue(
    quantity: int, unit_price: float, discount: float, expected: float
) -> None:
    """Vérifier test revenue."""
    data = pd.DataFrame(
        {"quantity": [quantity], "unit_price": [unit_price], "discount": [discount]}
    )
    assert calculate_order_revenue(data).loc[0, "revenue"] == pytest.approx(expected)
    assert "revenue" not in data.columns
