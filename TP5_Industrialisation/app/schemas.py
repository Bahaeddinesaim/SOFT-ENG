"""Contrats d'entrée et de sortie de l'API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PredictionRequest(BaseModel):
    """Vérifier PredictionRequest."""

    model_config = ConfigDict(extra="forbid")
    quantity: int = Field(strict=True, gt=0)
    unit_price: float = Field(strict=True, gt=0, allow_inf_nan=False)
    discount: float = Field(strict=True, ge=0, lt=1, allow_inf_nan=False)


class PredictionResponse(BaseModel):
    """Vérifier PredictionResponse."""

    model_config = ConfigDict(extra="forbid")
    label: Literal[0, 1]
    probability: float = Field(ge=0, le=1, allow_inf_nan=False)
    model_version: str
