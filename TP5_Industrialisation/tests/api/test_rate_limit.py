import pytest
from fastapi.testclient import TestClient


def test_quota_and_expiry(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    valid_headers: dict[str, str],
    valid_payload: dict[str, float],
) -> None:
    """Vérifier la fenêtre glissante avec une horloge contrôlée."""
    clock = [100.0]
    monkeypatch.setattr("app.security.monotonic", lambda: clock[0])
    for _ in range(5):
        assert client.post("/predict", json=valid_payload).status_code == 401
    for _ in range(5):
        response = client.post("/predict", json=valid_payload, headers=valid_headers)
        assert response.status_code == 200

    response = client.post("/predict", json=valid_payload, headers=valid_headers)
    assert response.status_code == 429
    assert response.json() == {"detail": "Too many requests"}
    assert response.headers["X-Request-ID"]

    clock[0] += 61
    response = client.post("/predict", json=valid_payload, headers=valid_headers)
    assert response.status_code == 200


def test_invalid_payload_consumes_quota(
    client: TestClient, valid_headers: dict[str, str]
) -> None:
    """Décompter les appels authentifiés avant la validation métier."""
    for _ in range(5):
        assert (
            client.post("/predict", json={}, headers=valid_headers).status_code == 422
        )
    assert client.post("/predict", json={}, headers=valid_headers).status_code == 429
    assert client.get("/health").status_code == 200
