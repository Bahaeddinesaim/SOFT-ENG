from unittest.mock import Mock

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_model
from app.main import app
from app.schemas import PredictionRequest
from app.services import predict_sale

PAYLOAD = {"quantity": 3, "unit_price": 50.0, "discount": 0.1}


def test_valid_prediction(client: TestClient, valid_headers: dict[str, str]) -> None:
    """Vérifier test valid prediction."""
    response = client.post("/predict", json=PAYLOAD, headers=valid_headers)
    assert response.status_code == 200
    data = response.json()
    assert set(data) == {"label", "probability", "model_version"}
    assert data["label"] in [0, 1]
    assert 0 <= data["probability"] <= 1
    assert data["model_version"] == "1.0.0"
    expected = predict_sale(app.state.model, PredictionRequest(**PAYLOAD))
    assert data == expected.model_dump()


def test_predict_unavailable(client: TestClient, valid_headers: dict[str, str]) -> None:
    """Vérifier test predict unavailable."""
    app.state.model = None
    response = client.post("/predict", json=PAYLOAD, headers=valid_headers)
    assert response.status_code == 503


def test_internal_error(client: TestClient, valid_headers: dict[str, str]) -> None:
    """Vérifier test internal error."""
    broken = Mock()
    broken.predict.side_effect = RuntimeError("SECRET")
    app.dependency_overrides[get_model] = lambda: broken
    response = client.post("/predict", json=PAYLOAD, headers=valid_headers)
    assert response.status_code == 500
    assert response.json() == {"detail": "Erreur interne de prédiction"}


def test_service_uses_predicted_class_probability() -> None:
    """Vérifier test service uses predicted class probability."""
    model = Mock()
    model.classes_ = np.array([1, 0])
    model.predict.return_value = np.array([0])
    model.predict_proba.return_value = np.array([[0.2, 0.8]])
    result = predict_sale(model, PredictionRequest(**PAYLOAD))
    assert result.label == 0
    assert result.probability == pytest.approx(0.8)
    assert list(model.predict.call_args.args[0]) == [
        "quantity",
        "unit_price",
        "discount",
    ]


def test_response_structure(client: TestClient, valid_headers: dict[str, str]) -> None:
    """Vérifier test response structure."""
    response = client.post("/predict", json=PAYLOAD, headers=valid_headers)
    data = response.json()
    assert response.status_code == 200
    assert isinstance(data["label"], int)
    assert isinstance(data["probability"], float)
    assert isinstance(data["model_version"], str)
