from unittest.mock import patch

import pytest
import requests

from src.sales_processing import load_exchange_rate


def test_exchange_success() -> None:
    """Vérifier test exchange success."""
    with patch("src.sales_processing.requests.get") as get:
        get.return_value.json.return_value = {"rate": 1.08}
        assert load_exchange_rate("EUR", "USD") == 1.08
        get.assert_called_once_with(
            "https://api.frankfurter.dev/v2/rate/EUR/USD", timeout=5
        )
        get.return_value.raise_for_status.assert_called_once()


def test_exchange_timeout() -> None:
    """Vérifier test exchange timeout."""
    with (
        patch("src.sales_processing.requests.get", side_effect=requests.Timeout),
        pytest.raises(requests.Timeout),
    ):
        load_exchange_rate("EUR", "USD")
