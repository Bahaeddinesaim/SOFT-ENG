from unittest.mock import Mock, patch

import numpy as np
import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.dependencies import get_model
from app.main import app


@pytest.mark.anyio
async def test_predict_async(
    valid_headers: dict[str, str], valid_payload: dict[str, float]
) -> None:
    """Tester la prédiction asynchrone avec le vrai cycle de vie."""
    async with (
        LifespanManager(app) as manager,
        AsyncClient(
            transport=ASGITransport(app=manager.app), base_url="http://test"
        ) as client,
    ):
        response = await client.post(
            "/predict", json=valid_payload, headers=valid_headers
        )
    assert response.status_code == 200
    data = response.json()
    assert data["label"] in (0, 1)
    assert 0 <= data["probability"] <= 1
    assert data["model_version"] == "1.0.0"
    assert response.headers["X-Request-ID"]


@pytest.mark.anyio
async def test_predict_with_model_override(
    valid_headers: dict[str, str], valid_payload: dict[str, float]
) -> None:
    """Vérifier le contrat avec un modèle factice sans charger l'artefact."""
    model = Mock()
    model.classes_ = np.array([0, 1])
    model.predict.return_value = np.array([1])
    model.predict_proba.return_value = np.array([[0.2, 0.8]])
    with patch.dict(app.dependency_overrides, {get_model: lambda: model}):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.post(
                "/predict", json=valid_payload, headers=valid_headers
            )
    assert response.status_code == 200
    assert response.json() == {"label": 1, "probability": 0.8, "model_version": "1.0.0"}
