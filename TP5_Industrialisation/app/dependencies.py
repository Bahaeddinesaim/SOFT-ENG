"""Accès au modèle chargé une seule fois au démarrage."""

from fastapi import HTTPException, Request
from sklearn.pipeline import Pipeline


def get_model(request: Request) -> Pipeline:
    """Refuser de servir une prédiction sans modèle prêt."""
    model = getattr(request.app.state, "model", None)
    if model is None:
        raise HTTPException(status_code=503, detail="Modèle indisponible")
    return model
