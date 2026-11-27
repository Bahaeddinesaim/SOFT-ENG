"""Point d'entrée en ligne de commande du traitement des ventes."""

import argparse
from pathlib import Path

from src.sales_processing import run_pipeline


def main() -> None:
    """Lire les options relatives au projet, lancer puis afficher le résumé."""
    parser = argparse.ArgumentParser(description="Produire le résumé des ventes")
    parser.add_argument("--source", type=Path, default=Path("data/sales_data.csv"))
    parser.add_argument("--target", type=Path, default=Path("output/sales_summary.csv"))
    options = parser.parse_args()
    print(run_pipeline(options.source, options.target).to_string(index=False))


if __name__ == "__main__":
    main()
