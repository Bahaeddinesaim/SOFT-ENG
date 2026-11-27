"""Prédiction indépendante du transport HTTP."""

import pandas as pd
from sklearn.pipeline import Pipeline

from app.schemas import PredictionRequest, PredictionResponse

FEATURES = ["quantity", "unit_price", "discount"]
MODEL_VERSION = "1.0.0"


def predict_sale(model: Pipeline, payload: PredictionRequest) -> PredictionResponse:
    """Retourner la probabilité en suivant l'ordre des classes du modèle."""
    features = pd.DataFrame([payload.model_dump()], columns=FEATURES)
    label = int(model.predict(features)[0])
    index = list(model.classes_).index(label)
    probability = float(model.predict_proba(features)[0, index])
    return PredictionResponse(
        label=label, probability=probability, model_version=MODEL_VERSION
    )
