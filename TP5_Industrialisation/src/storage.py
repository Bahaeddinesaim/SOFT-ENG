"""Frontières de persistance supplémentaires : SQLite et S3."""

import sqlite3
from io import StringIO

import pandas as pd
from botocore.client import BaseClient


def export_to_sqlite(summary: pd.DataFrame, connection: sqlite3.Connection) -> None:
    """Enregistrer le résumé en remplaçant la table précédente."""
    summary.to_sql("summary", connection, if_exists="replace", index=False)


def export_to_s3(
    summary: pd.DataFrame, client: BaseClient, bucket: str, key: str
) -> None:
    """Exporter un CSV UTF-8 avec un client injecté, sans secret en dur."""
    content = summary.to_csv(index=False).encode("utf-8")
    client.put_object(Bucket=bucket, Key=key, Body=content, ContentType="text/csv")


def read_from_s3(client: BaseClient, bucket: str, key: str) -> pd.DataFrame:
    """Relire le CSV pour contrôler la frontière objet et son contenu."""
    content = client.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8")
    return pd.read_csv(StringIO(content))
