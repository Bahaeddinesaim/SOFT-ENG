from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


def test_health_ready(client: TestClient) -> None:
    """Vérifier test health ready."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "model_version": "1.0.0"}


def test_health_unavailable(client: TestClient) -> None:
    """Vérifier test health unavailable."""
    app.state.model = None
    assert client.get("/health").status_code == 503


def test_missing_artifact() -> None:
    """Vérifier test missing artifact."""
    with (
        patch("app.main.joblib.load", side_effect=FileNotFoundError),
        TestClient(app) as client,
    ):
        assert client.get("/health").status_code == 503
    assert app.state.model is None


def test_docs(client: TestClient) -> None:
    """Vérifier test docs."""
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
    schema = client.get("/openapi.json").json()
    assert "/predict" in schema["paths"]
    assert schema["paths"]["/predict"]["post"]["security"] == [{"APIKeyHeader": []}]
    assert "security" not in schema["paths"]["/health"]["get"]
    assert schema["info"]["version"] == "2.0.0"


def test_model_loaded_once_and_released() -> None:
    """Vérifier test model loaded once and released."""
    from unittest.mock import Mock

    from app.main import ROOT

    fake = Mock()
    with patch("app.main.joblib.load", return_value=fake) as load:
        with TestClient(app) as client:
            assert client.get("/health").status_code == 200
            assert client.get("/health").status_code == 200
            load.assert_called_once_with(ROOT / "models" / "classifier.joblib")
        assert app.state.model is None
