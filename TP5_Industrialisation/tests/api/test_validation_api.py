import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    "payload",
    [
        {"quantity": 0, "unit_price": 50.0, "discount": 0.1},
        {"quantity": -2, "unit_price": 50.0, "discount": 0.1},
        {"quantity": 1.5, "unit_price": 50.0, "discount": 0.1},
        {"quantity": True, "unit_price": 50.0, "discount": 0.1},
        {"quantity": 3, "unit_price": -1.0, "discount": 0.1},
        {"quantity": 3, "unit_price": 0.0, "discount": 0.1},
        {"quantity": 3, "unit_price": 50.0, "discount": 1.0},
        {"quantity": 3, "unit_price": 50.0, "discount": -0.1},
        {"unit_price": 50.0, "discount": 0.1},
        {"quantity": 3, "unit_price": 50.0, "discount": 0.1, "unknown": 1},
    ],
)
def test_invalid_input(
    client: TestClient, payload: dict[str, object], valid_headers: dict[str, str]
) -> None:
    """Vérifier test invalid input."""
    response = client.post("/predict", json=payload, headers=valid_headers)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
