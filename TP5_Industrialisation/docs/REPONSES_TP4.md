# TP4 — réponses complètes et correspondance aux consignes

| Étape | Réponse concrète |
|---|---|
| 0 : reprise TP3 | src/, données et anciens tests identiques au dossier TP3 ; comparaison SHA-256 livrée |
| 1 : outils | requirements.txt complété ; rôle de FastAPI/Uvicorn/Pydantic/joblib/httpx expliqué dans README |
| 2 : architecture | app/main.py, schemas.py, services.py, dependencies.py ; scripts/train_model.py ; tests/api |
| 3 : cible | 1500 commandes synthétiques, seed=42, y=(quantity*unit_price*(1-discount)>=100), deux classes |
| 4 : apprentissage | split stratifié 75/25, StandardScaler → LogisticRegression, métriques et joblib entier |
| 5 : Pydantic | quantité entière stricte >0, prix fini >0, remise [0,1[, extra forbid ; réponse label/probability/version |
| 6 : lifespan | chargement unique, modèle en app.state, chemin basé sur __file__, libération à l'arrêt |
| 7 : dépendance/service | get_model ou 503 ; predict_sale construit les colonnes dans l'ordre et utilise classes_ |
| 8 : santé | GET /health : ready et version en 200 ; modèle absent en 503 |
| 9 : prédiction | POST /predict délègue au service et utilise response_model ; aucune valeur prédite codée en dur |
| 10 : Swagger | /docs, /redoc, /openapi.json ; summary/description/tags ; requests.http et exemples HTTP réels |
| 11 : erreurs/logs | 200, 422, 503, 500 ; erreur interne neutre, logs sans corps de requête ; aucun 400 inventé |
| 12 : tests HTTP | vingt scénarios ; TestClient en contexte, overrides nettoyés et modèles factices selon le scénario |
| 13 : qualité | suite TP2–TP4, couverture historique, Ruff strict, pre-commit ; rapports output/ |
| 14 : doc/Git | README complet, limites ci-dessous, commit Expose sales classifier with FastAPI et historique |

## Résultats du modèle
La métrique est calculée sur 375 exemples hors entraînement, après apprentissage
sur 1125 exemples. Les effectifs sont 651 classe 0 et 849 classe 1 avant split.
Le rapport réel, la matrice de confusion et l'accuracy se trouvent dans
output/training.txt et models/metrics.json. Aucune métrique n'est imposée ou inventée.
Le revenu et high_value ne sont jamais utilisés comme caractéristiques.
Le scaler n'est jamais appris sur le jeu de test.
La séparation train/test évite la fuite de prétraitement ; elle ne rend pas ce
problème synthétique réaliste. La règle est déterministe, donc calculable exactement.
La régression logistique est un exercice d'exposition d'un modèle, pas une prévision
commerciale. Une erreur près du seuil 100 est possible et n'est pas cachée.

## Contrat HTTP
200 : requête valide avec modèle disponible.
422 : schéma invalide (quantité nulle/négative/flottante/booléenne, prix nul/négatif,
remise hors bornes, champ obligatoire absent ou champ supplémentaire).
503 : modèle non chargé, y compris fichier absent au démarrage.
500 : exception imprévue du classifieur ; aucun message interne sensible exposé.
400 n'est pas utilisé : aucune règle métier supplémentaire n'a été demandée.
GET /health teste la readiness, et non uniquement la présence du processus.

## Probabilité et séparation des responsabilités
predict_sale crée une DataFrame avec quantity, unit_price, discount dans cet ordre.
Après predict(), classes_.index(label) sélectionne la bonne colonne de predict_proba().
Le test du service inverse volontairement l'ordre [1,0] pour détecter une sélection
incorrecte de la deuxième colonne par convention.
Le service s'utilise sans serveur ; FastAPI gère seulement contrat, dépendances et HTTP.

## Documentation REST (support Bloc4)
Path : identifie une ressource, par exemple /models/{model_name}.
Query : option, par exemple ?verbose=true. Body : données structurées de POST /predict.
Les routes PUT et DELETE sont des exemples conceptuels du cours, non demandées dans
le TP : elles ne sont pas ajoutées à l'API. /docs utilise le schéma OpenAPI réel.
Les pages et le schéma sont testés ; leur affichage interactif dans votre navigateur
s'obtient en démarrant Uvicorn puis en ouvrant les URL du README.
