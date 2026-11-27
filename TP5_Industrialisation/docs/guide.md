# Guide utilisateur

## Installer et entraîner le modèle

Depuis la racine du TP, avec Python 3.11 et Poetry 2, exécuter
`poetry install --with dev,docs`. Sous PowerShell, copier la configuration avec
`Copy-Item .env.example .env`. Les variables d’environnement `SOENFO_*`
ont priorité sur le fichier. Relancer le service après tout changement.

Le fichier `.env` contient `SOENFO_API_KEY`, le chemin du modèle
`SOENFO_MODEL_PATH`, le quota `SOENFO_RATE_LIMIT` (5) et la durée de la
fenêtre `SOENFO_WINDOW_SECONDS` (60). Le chemin du modèle par défaut est
relatif au projet. Après installation d’une wheel, fournir un chemin absolu
vers l’artefact de confiance en définissant `SOENFO_MODEL_PATH`.

Générer le modèle avec `poetry run python -m scripts.train_model` et démarrer
le service avec `poetry run python -m uvicorn app.main:app`.

## Envoyer une prédiction

Ouvrir Swagger à l’adresse `http://127.0.0.1:8000/docs`. La route publique
`GET /health` indique si le modèle est prêt. Cliquer sur **Authorize**, saisir
la valeur locale de la clé puis utiliser **Try it out** sur `POST /predict`.

```json
{"quantity": 3, "unit_price": 50.0, "discount": 0.1}
```

La réponse fournit `label` (0 ou 1), `probability` (probabilité de la classe
prédite) et `model_version`. L’en-tête `X-Request-ID` permet de retrouver
le statut et la durée de l’appel dans les journaux JSON.

| Code | Signification |
| --- | --- |
| 401 | La clé `X-API-Key` est absente ou incorrecte. |
| 422 | Les données sont absentes ou invalides. La quantité doit être un entier strictement positif, le prix un nombre fini strictement positif et la remise comprise dans [0, 1[. |
| 429 | Le quota d’appels authentifiés dans la fenêtre glissante est atteint. Un appel authentifié qui reçoit 422 compte dans le quota. |
| 503 | Le modèle est indisponible. Vérifier le chemin du modèle et régénérer le fichier au besoin. |

## Limites

Le classifieur est pédagogique et utilise des commandes synthétiques. Il
apprend à approcher une règle sur le revenu net de la vente. Le quota est
conservé en mémoire par processus et se réinitialise au redémarrage. Plusieurs
processus exigeraient un compteur partagé pour appliquer un quota global.

## Distribution et documentation

`poetry build` produit une wheel et une archive source. La wheel contient
les packages `app` et `src`. Conserver le modèle et les données à part.
Pour une installation depuis les sources, construire le guide HTML avec
`poetry run sphinx-build -b html -W docs docs/_build/html`.
