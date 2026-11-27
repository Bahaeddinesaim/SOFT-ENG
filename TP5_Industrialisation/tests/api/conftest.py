from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app, limiter


@pytest.fixture(autouse=True)
def isolated_api(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Isoler la configuration et le quota de chaque scénario."""
    monkeypatch.setenv("SOENFO_API_KEY", "test-key")
    monkeypatch.setenv("SOENFO_MODEL_PATH", "models/classifier.joblib")
    monkeypatch.setenv("SOENFO_RATE_LIMIT", "5")
    monkeypatch.setenv("SOENFO_WINDOW_SECONDS", "60")
    get_settings.cache_clear()
    limiter.calls.clear()
    yield
    limiter.calls.clear()
    get_settings.cache_clear()


@pytest.fixture
def valid_headers() -> dict[str, str]:
    """Fournir la clé fictive du test."""
    return {"X-API-Key": "test-key"}


@pytest.fixture
def valid_payload() -> dict[str, float]:
    """Fournir une commande conforme."""
    return {"quantity": 3, "unit_price": 50.0, "discount": 0.1}


@pytest.fixture
def anyio_backend() -> str:
    """Sélectionner le backend asyncio pour les tests asynchrones."""
    return "asyncio"


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Fixture client."""
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
