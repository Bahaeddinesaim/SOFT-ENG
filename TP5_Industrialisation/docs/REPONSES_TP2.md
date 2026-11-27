# TP2 — réponses aux étapes 0 à 18
Les tests fournis ici sont implémentés à partir du PDF TP2 : aucune suite TP2
préalablement codée n'était jointe. Ils sont ensuite conservés dans le TP4.

| Étapes du TP2 | Réponse / fichier |
|---|---|
| 0–1 : reprise et installation | src/sales_processing.py complété ; README et requirements.txt |
| 2 : arborescence | tests/conftest.py et les cinq fichiers test_* demandés |
| 3–4 : validation | test_valid, test_missing, test_message : schéma accepté, ValueError et message quantity |
| 5 : fixtures | sales_data et dirty_sales_data, scope function par défaut |
| 6 : nettoyage | doublons, quantité, prix, pays ; en plus non-mutation et nombres non finis |
| 7–8 : revenu | quatre scénarios exacts du PDF via parametrize : 90, 20, 24 et 0 ; pytest.approx |
| 9 : agrégation | colonnes exactes et Books = 25, order_count=2, total_quantity=3 |
| 10 : premier bilan | python -m pytest tests/test_*.py -v (utiliser tests/ en PowerShell si glob non développé) |
| 11–13 : externe et mock | load_exchange_rate réellement appelée ; requests.get mocké ; succès 1.08, timeout et HTTPError |
| 14 : suite entière | python -m pytest -v ; rapport livré dans output/tests.txt |
| 15–16 : couverture | output/coverage.txt et coverage.json ; seuil historique ≥80 % |
| 17 : Ruff | profil strict conservé ; output/ruff.txt et format.txt |
| 18 : Git | commits locaux et tags inclus, hooks réinstallables |

## Arrange – Act – Assert
La fixture ou la construction d'une DataFrame constitue Arrange ; l'appel à la
fonction constitue Act ; comparaison précise, approx ou raises constitue Assert.
Un mock remplace la frontière réseau ; la logique de load_exchange_rate reste réelle.

## Lecture de la couverture
Stmts : instructions exécutables ; Miss : instructions non exécutées ; Cover :
part exécutée ; Missing : numéros des lignes non couvertes. Le fichier initial.py
est exclu parce qu'il est un contre-exemple non utilisé par l'application.
100 % ne démontre ni l'absence de bug ni la pertinence de toutes les assertions.
Le rapport du module sales_processing est celui attendu par les TP3 et TP4.
