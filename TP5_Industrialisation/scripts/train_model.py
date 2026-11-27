"""Entraîner un modèle pédagogique reproductible sans fuite de cible."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["quantity", "unit_price", "discount"]
ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Générer 1500 commandes, évaluer puis sauvegarder le pipeline entier."""
    rng = np.random.default_rng(42)
    features = pd.DataFrame(
        {
            "quantity": rng.integers(1, 11, 1500),
            "unit_price": rng.uniform(2, 80, 1500),
            "discount": rng.uniform(0, 0.6, 1500),
        }
    )[FEATURES]
    y = (
        features.quantity * features.unit_price * (1 - features.discount) >= 100
    ).astype(int)
    assert set(y) == {0, 1}
    train_features, test_features, y_train, y_test = train_test_split(
        features, y, test_size=0.25, random_state=42, stratify=y
    )
    model = Pipeline(
        [
            ("scale", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    model.fit(train_features, y_train)
    predictions = model.predict(test_features)
    print("Classes :", y.value_counts().sort_index().to_dict())
    print(classification_report(y_test, predictions, zero_division=0))
    print("Matrice de confusion :", confusion_matrix(y_test, predictions))
    folder = ROOT / "models"
    folder.mkdir(exist_ok=True)
    joblib.dump(model, folder / "classifier.joblib")
    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "train_size": len(train_features),
        "test_size": len(test_features),
        "seed": 42,
    }
    (folder / "metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
