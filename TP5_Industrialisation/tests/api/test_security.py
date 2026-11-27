import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wrong-key"}])
def test_invalid_key(
    client: TestClient, headers: dict[str, str], valid_payload: dict[str, float]
) -> None:
    """Refuser les clés absentes ou incorrectes avant de consommer le quota."""
    response = client.post("/predict", json=valid_payload, headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid API key"}
    assert response.headers["X-Request-ID"]
