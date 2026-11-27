# TP3 — réponses complètes et correspondance aux consignes

| Étape | Réponse concrète |
|---|---|
| 0 : reprendre TP2 | même src/initial.py, CSV TP1 et module complété ; unités TP2 conservées |
| 1 : tests/integration | __init__.py, test_pipeline.py et test_sqlite.py présents |
| 2 : vrai CSV | fixture source(tmp_path, sales_data) et test_source_csv_can_be_created |
| 3 : orchestration | run_pipeline : load_sales_data → validate_required_columns → clean_sales_data → calculate_order_revenue → summarize_revenue_by_category → export_summary |
| 4 : CSV → CSV | test_pipeline_exports_expected_summary : contenu exact, Books=25, quatre colonnes |
| 5 : invariants | test_two_categories : revenus ≥0, catégories non nulles, deux catégories, somme 25 |
| 6 : schéma invalide | test_missing_column : ValueError avec quantity, aucune sortie neuve |
| 7 : fichier vide | test_empty_csv : pandas.errors.EmptyDataError et absence de sortie |
| 8 : relançabilité | test_can_run_twice : assert_frame_equal entre les deux CSV relus |
| 9 : SQLite | fixture en mémoire avec yield/close ; deux tests écriture/relecture, multi-catégories et colonnes |
| 10 : bilan | treize intégrations locales incluant fichiers, JSON, SQLite et S3 ; output/integration.txt |
| 11 : couverture historique | seuil ≥80 % appliqué à src.sales_processing, output/coverage.txt |
| 12 : pre-commit | hooks Ruff TP1 conservés, pytest ajouté, output/pre_commit.txt |
| 13 : commit bloqué | faux test temporaire, refus réellement constaté et HEAD inchangé ; output/git_gate.txt |
| 14 : smell | valeur de remplacement Unknown enfouie dans le nettoyage : règle difficile à retrouver |
| 15 : refactoring | extraction de DEFAULT_COUNTRY, tests avant/après, diff et rapports livrés |
| 16 : Git | commit final Add integration tests and quality gate ; git log et tags locaux |

## Règles et résultats
Le résumé de fixture demandé est : Books, total_revenue 25, order_count 2,
total_quantity 3. Le vrai CSV TP1 utilise customer_country et huit colonnes :
les fixtures sont adaptées à ce schéma afin de ne pas casser le contrat TP1.
Voir README pour cette incohérence entre le ZIP TP1 et les extraits du PDF TP3.
Le pipeline ne recopie aucune règle : il orchestre les fonctions existantes.

## Pourquoi ces tests sont des intégrations
On écrit et relit de vrais fichiers ; plusieurs fonctions métier sont enchaînées.
SQLite réalise de vraies requêtes et persistances en mémoire. Moto remplace AWS,
mais l'adaptateur sérialise réellement le CSV puis relit l'objet simulé.
L'export S3 est le bonus avancé du Bloc3 ; aucun secret ni compte AWS requis.

## Refactoring et dette technique
Smell : chaîne métier Unknown enfouie dans clean_sales_data.
Risque : changement de politique peu visible et duplication future.
Amélioration minimale : DEFAULT_COUNTRY = "Unknown", sans changement du résultat.
Les tests sont exécutés avant et après. Le patch livré ne touche pas initial.py.
L'échec volontaire du test de gate n'est pas conservé dans la suite finale.

## Tests fiables et limites
Chaque test dispose de tmp_path, de sa connexion SQLite ou de son contexte Moto.
Pas de dépendance à l'horloge, au réseau réel ni à l'ordre des tests.
Unitaires : une fonction isolée. Intégration : plusieurs composants et leurs frontières.
E2E : parcours complet observé depuis l'entrée utilisateur jusqu'au résultat final.
Les commandes CLI ont été exécutées en plus des tests ; leurs sorties sont livrées.
Le support Bloc3 cite black/isort/flake8 sur une diapositive, mais le TP3 détaillé
exige explicitement de conserver Ruff : ce livrable suit cette consigne précise.
