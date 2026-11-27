# TP5 · Industrialisation de l’API de classification des ventes

Ce projet reprend le pipeline, le classifieur et les tests des TP précédents.
La version 2.0.0 de l’API exige une clé sur `POST /predict`. Le modèle reste en
version 1.0.0. L’installation de référence utilise Poetry 2 et Python 3.11.
Les fichiers `requirements*.txt` sont les références historiques du TP4.

## Démarrage sous PowerShell

```powershell
poetry install --with dev,docs
Copy-Item .env.example .env
poetry run python -m scripts.train_model
poetry run python -m uvicorn app.main:app
```

Ouvrir Swagger à l’adresse `http://127.0.0.1:8000/docs`. Vérifier `GET /health`,
puis utiliser **Authorize** pour envoyer la clé locale sur `POST /predict`.
Le fichier `requests.http` contient des exemples.

## Contrôles locaux

```powershell
poetry run ruff check src app scripts tests docs/conf.py
poetry run ruff format --check src app scripts tests docs/conf.py
poetry run pytest --cov=src.sales_processing --cov-fail-under=80
poetry run pytest --cov=app --cov-report=term-missing
poetry check --lock
poetry build
poetry run sphinx-build -b html -W docs docs/_build/html
```

Le dépôt parent contient le workflow GitHub Actions. Dans un dépôt autonome
dont la racine est celle de ce TP, préparer le modèle puis lancer
`poetry run pre-commit run --all-files` sur les fichiers suivis par Git.

## Conteneur

Après avoir généré le modèle et créé `.env`, lancer
`docker compose up --build`. Le port 8000 est accessible sur la boucle locale.
L’API lit le modèle monté en lecture seule depuis `models/`. Consulter
`docker compose ps` et `docker compose logs api`, puis arrêter avec
`docker compose down`.

Le guide utilisateur se trouve dans [docs/guide.md](docs/guide.md).
