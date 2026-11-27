"""API REST de classification pédagogique des commandes."""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from secrets import compare_digest
from time import perf_counter
from typing import Annotated
from uuid import uuid4

import joblib
import structlog
from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.responses import JSONResponse, Response
from fastapi.security import APIKeyHeader
from sklearn.pipeline import Pipeline

from app.config import get_settings
from app.dependencies import get_model
from app.schemas import PredictionRequest, PredictionResponse
from app.security import RateLimiter
from app.services import MODEL_VERSION, predict_sale

structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()
ROOT = Path(__file__).resolve().parents[1]
API_VERSION = "2.0.0"
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
limiter = RateLimiter()


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Charger le modèle au démarrage et libérer sa référence à l'arrêt."""
    model_path = ROOT / get_settings().model_path
    limiter.calls.clear()
    application.state.model = None
    try:
        application.state.model = joblib.load(model_path)
        logger.info("model_loaded", model_version=MODEL_VERSION)
    except Exception as exc:
        logger.warning("model_unavailable", error_type=type(exc).__name__)
    try:
        yield
    finally:
        application.state.model = None


app = FastAPI(title="Sales Classification API", version=API_VERSION, lifespan=lifespan)


@app.middleware("http")
async def guard_and_trace(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Contrôler l'accès à la prédiction et journaliser chaque réponse."""
    request_id = str(uuid4())
    start = perf_counter()
    path = request.scope["path"]
    root_path = request.scope.get("root_path", "").rstrip("/")
    if root_path and path.startswith(f"{root_path}/"):
        path = path.removeprefix(root_path)
    try:
        if path == "/predict":
            settings = get_settings()
            key = request.headers.get("X-API-Key", "")
            expected = settings.api_key.get_secret_value()
            if not compare_digest(key.encode(), expected.encode()):
                response = JSONResponse({"detail": "Invalid API key"}, status_code=401)
            elif not limiter.allow(settings.rate_limit, settings.window_seconds):
                response = JSONResponse(
                    {"detail": "Too many requests"}, status_code=429
                )
            else:
                response = await call_next(request)
        else:
            response = await call_next(request)
    except Exception as exc:
        logger.error(
            "request_failed", request_id=request_id, error_type=type(exc).__name__
        )
        response = JSONResponse({"detail": "Internal server error"}, status_code=500)

    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_completed",
        request_id=request_id,
        method=request.method,
        status=response.status_code,
        duration_ms=round((perf_counter() - start) * 1000, 2),
    )
    return response


@app.get(
    "/health",
    tags=["monitoring"],
    summary="Vérifier la disponibilité du modèle",
    description="Retourne 503 si le modèle n'est pas chargé.",
)
def health(model: Annotated[Pipeline, Depends(get_model)]) -> dict[str, str]:
    """Renvoyer l'état prêt après vérification de la dépendance."""
    return {"status": "ready", "model_version": MODEL_VERSION}


@app.post(
    "/predict",
    response_model=PredictionResponse,
    dependencies=[Security(api_key_header)],
    responses={
        401: {"description": "Clé invalide"},
        429: {"description": "Quota dépassé"},
    },
    tags=["prediction"],
    summary="Classer une commande",
    description=(
        "Probabilité de la classe prédite ; démonstration pédagogique uniquement."
    ),
)
def predict(
    payload: PredictionRequest, model: Annotated[Pipeline, Depends(get_model)]
) -> PredictionResponse:
    """Déléguer au service ML sans exposer les erreurs internes."""
    try:
        return predict_sale(model, payload)
    except Exception as exc:
        logger.error("prediction_failed", error_type=type(exc).__name__)
        raise HTTPException(
            status_code=500, detail="Erreur interne de prédiction"
        ) from exc
