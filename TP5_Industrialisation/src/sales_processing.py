"""Traitement des ventes : solution du squelette TP1, étendue aux TP2 et TP3."""

from pathlib import Path

import numpy as np
import pandas as pd
import requests

DEFAULT_COUNTRY = "Unknown"
REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "is_priority",
    "product_category",
    "quantity",
    "unit_price",
    "discount",
    "customer_country",
}


def validate_required_columns(data: pd.DataFrame) -> None:
    """Valider la présence des huit colonnes du TP1.

    Args:
        data: Données brutes à contrôler.

    Raises:
        ValueError: Si une colonne obligatoire manque.
    """
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes : {sorted(missing)}")


def clean_sales_data(data: pd.DataFrame) -> pd.DataFrame:
    """Nettoyer une copie des ventes selon le contrat du TP1.

    Args:
        data: Données brutes avec le schéma TP1.

    Returns:
        Table nettoyée, sans modification de la table reçue.
    """
    validate_required_columns(data)
    result = data.drop_duplicates().copy()
    for col in ["quantity", "unit_price", "discount"]:
        result[col] = pd.to_numeric(result[col], errors="coerce")
    result["discount"] = result["discount"].fillna(0)
    result["order_date"] = pd.to_datetime(
        result["order_date"], errors="coerce", format="mixed"
    )
    valid = np.isfinite(result[["quantity", "unit_price", "discount"]]).all(axis=1)
    valid &= result.quantity > 0
    valid &= (result.unit_price >= 0) & result.discount.between(0, 1, inclusive="both")
    valid &= (
        result.order_date.notna()
        & result.order_id.notna()
        & result.product_category.notna()
    )
    result = result.loc[valid].copy()
    result["quantity"] = result["quantity"].astype(int)
    result["customer_country"] = (
        result["customer_country"].fillna(DEFAULT_COUNTRY).replace("", DEFAULT_COUNTRY)
    )
    return result.reset_index(drop=True)


def calculate_order_revenue(data: pd.DataFrame) -> pd.DataFrame:
    """Calculer quantity × unit_price × (1 - discount).

    Args:
        data: Commandes dont les valeurs sont déjà numériques.

    Returns:
        Copie enrichie de la colonne revenue.
    """
    result = data.copy()
    result["revenue"] = result.quantity * result.unit_price * (1 - result.discount)
    return result


def summarize_revenue_by_category(data: pd.DataFrame) -> pd.DataFrame:
    """Agréger et trier les catégories par revenu décroissant.

    Args:
        data: Commandes avec leur revenu calculé.

    Returns:
        Résumé : catégorie, revenu, commandes uniques et quantité.
    """
    return (
        data.groupby("product_category", as_index=False, sort=True)
        .agg(
            total_revenue=("revenue", "sum"),
            order_count=("order_id", "nunique"),
            total_quantity=("quantity", "sum"),
        )
        .sort_values("total_revenue", ascending=False, kind="stable")
        .reset_index(drop=True)
    )


def load_exchange_rate(source: str, target: str) -> float:
    """Lire un taux de change via une dépendance HTTP isolable.

    Args:
        source: Devise de départ, par exemple EUR.
        target: Devise cible, par exemple USD.

    Returns:
        Taux numérique issu de la réponse JSON.

    Raises:
        requests.RequestException: En cas de timeout ou erreur HTTP.
    """
    response = requests.get(
        "https://api.frankfurter.dev/v2/rate/" + source + "/" + target, timeout=5
    )
    response.raise_for_status()
    return float(response.json()["rate"])


def run_pipeline(source_path: str | Path, target_path: str | Path) -> pd.DataFrame:
    """Orchestrer le traitement du CSV source au résumé exporté.

    Args:
        source_path: Chemin du CSV source.
        target_path: Chemin du CSV résumé à créer ou remplacer.

    Returns:
        Résumé identique à celui écrit dans le CSV.

    Raises:
        ValueError: Si le schéma est incomplet.
        pd.errors.EmptyDataError: Si le fichier source est vide.
    """
    sales = load_sales_data(source_path)
    validate_required_columns(sales)
    cleaned = clean_sales_data(sales)
    with_revenue = calculate_order_revenue(cleaned)
    summary = summarize_revenue_by_category(with_revenue)
    export_summary(summary, target_path)
    return summary


def load_sales_data(path: str | Path) -> pd.DataFrame:
    """Lire le fichier CSV de ventes.

    Args:
        path: Chemin du fichier source.

    Returns:
        Données brutes, sans nettoyage.
    """
    return pd.read_csv(path)


def export_summary(summary: pd.DataFrame, path: str | Path) -> None:
    """Créer le dossier cible et exporter le résumé sans index.

    Args:
        summary: Résumé agrégé à exporter.
        path: Chemin du fichier de sortie.
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(path, index=False)
