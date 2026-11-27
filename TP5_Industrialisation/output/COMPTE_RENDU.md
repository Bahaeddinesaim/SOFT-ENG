# TP5 · Compte rendu de validation

Le TP5 est livré dans un dossier distinct à partir du TP4. Les comparaisons
octet par octet ont confirmé l’intégrité du pipeline, du CSV et des scripts
d’origine. L’API passe en version 2.0.0 parce que la prédiction exige désormais
une clé. Le modèle garde sa version 1.0.0 et a été régénéré à partir du script
existant. Le projet cible Python 3.11. La validation et l’image Docker
utilisent Poetry 2.1.3.

| Contrôle | Résultat | Preuve |
| --- | --- | --- |
| Tests historiques, intégration et API | 71 tests réussis sous Windows | [Tests et couverture du pipeline](tests-couverture-pipeline.txt), [JUnit](junit.xml) |
| Couverture | 100 % pour `src.sales_processing`, 97 % pour `app` | [Couverture API](tests-couverture-api.txt) |
| Ruff et hooks pre-commit | Lint, formatage et tests réussis sur une copie Git de travail | [Pre-commit](pre-commit.txt) |
| Configuration | Quota de 5 depuis `.env`, surcharge à 3 par l’environnement, fichier ignoré par Git | [Configuration](configuration.txt) |
| HTTP local | Santé, Swagger et OpenAPI accessibles. Clé absente ou incorrecte à 401. Cinq prédictions à 200 puis 429, avec traçabilité JSON. | [Uvicorn](uvicorn-http.txt), [Journaux](uvicorn-json.txt) |
| Docker Compose | Image construite, conteneur joignable sur 127.0.0.1, modèle monté en lecture seule, mêmes résultats HTTP | [Démarrage](docker-demarrage.txt), [État et montage](docker-ps.txt), [Requêtes](docker-http.txt), [Journaux](docker-logs.txt), [Arrêt](docker-arret.txt) |
| Distribution | Wheel et archive source construites. Wheel installée dans un environnement indépendant et imports vérifiés. Publication simulée vers un registre fictif. | [Wheel](wheel.txt) |
| Sphinx | Construction stricte réussie, liens locaux et signatures vérifiés | [Construction](sphinx.txt), [Intégrité](integrite.txt) |
| CI | Commandes du workflow rejouées avec succès dans un conteneur Linux local | [Reproduction Linux](ci-reproduction-linux.txt) |

Le TP4 inchangé comptait 63 tests réussis et un échec lors de la vérification
sous Windows. Le test d’export attendait `IsADirectoryError`, alors que
Windows renvoie `PermissionError` à l’ouverture d’un dossier en écriture.
Le test du TP5 vérifie l’erreur attendue sur chaque système et confirme que
le dossier subsiste. La suite utilise `TestClient` et émet un avertissement
de dépréciation de Starlette au sujet de son adaptateur HTTPX.

Les configurations GitHub Actions et Read the Docs figurent à la racine de
la livraison. La validation a été effectuée localement. Les exécutions
hébergées sur GitHub Actions et Read the Docs restent à effectuer.
