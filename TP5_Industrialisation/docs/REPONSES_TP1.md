# TP1 — diagnostic et réponses au notebook étudiant
Le fichier initial.py est un contre-exemple intact. Le travail propre est dans
sales_processing.py ; les fonctions utilitaires non utilisées du contre-exemple
ne sont pas recopiées inutilement. Les six fonctions minimales demandées existent.

| Ligne initial.py | Problème | Impact | Correction proposée |
|---|---|---|---|
| 5 | Imports multiples et inutiles | Lisibilité, maintenance ou testabilité | Séparer les imports et retirer os non utilisé. |
| 8 | Import inutilisé | Lisibilité, maintenance ou testabilité | Supprimer sys dans le module propre. |
| 10 | Dépendance au répertoire courant et nom global | Lisibilité, maintenance ou testabilité | Injecter les chemins ; Path au point d’entrée. |
| 11 | Constante mal nommée | Lisibilité, maintenance ou testabilité | MAX_DISCOUNT si cette règle est extraite. |
| 12 | Nommage de constante | Lisibilité, maintenance ou testabilité | DEFAULT_COUNTRY. |
| 13 | Liste métier globale non explicite | Lisibilité, maintenance ou testabilité | REQUIRED_COLUMNS et message de validation précis. |
| 15 | Classe non CapWords | Lisibilité, maintenance ou testabilité | SalesReport si cette abstraction est retenue. |
| 18 | Méthode non snake_case | Lisibilité, maintenance ou testabilité | get_total et annotation de retour. |
| 21 | Condition verbeuse et une instruction sur une ligne | Lisibilité, maintenance ou testabilité | return not self.data.empty. |
| 32 | Fonction longue à responsabilités multiples | Lisibilité, maintenance ou testabilité | Séparer nettoyage, revenu et présentation. |
| 33 | Nom peu descriptif | Lisibilité, maintenance ou testabilité | cleaned ou result selon le rôle. |
| 38 | Conversions et valeurs de remplacement cachées | Lisibilité, maintenance ou testabilité | Politique explicite, testée avec remise manquante. |
| 45 | Comparaison booléenne et affichage dans la logique | Lisibilité, maintenance ou testabilité | Ne pas afficher dans le nettoyage ; CLI séparée. |
| 54 | Comparaison à None et paramètre ambigu | Lisibilité, maintenance ou testabilité | if path is not None, ou chemin obligatoire typé. |
| 58 | Nommage et booléen inutilement reconstruit | Lisibilité, maintenance ou testabilité | has_priority et any() si utilisé. |
| 65 | Comparaison directe de type | Lisibilité, maintenance ou testabilité | isinstance(value, str). |
| 69 | Lambda affectée à un nom | Lisibilité, maintenance ou testabilité | Fonction nommée double_revenue si nécessaire. |
| 71 | Nom non snake_case et espacement de paramètre | Lisibilité, maintenance ou testabilité | apply_discount(price, discount=0.0). |
| 74 | if/return booléen redondant | Lisibilité, maintenance ou testabilité | return first == second. |
| 80 | Assemblage de texte peu lisible | Lisibilité, maintenance ou testabilité | f"{category} - {country}". |
| 83 | Espaces et indexation ambiguë | Lisibilité, maintenance ou testabilité | Utiliser .iloc[0] avec politique explicite sur table vide. |
| 85 | Nom/espaces/effet de bord | Lisibilité, maintenance ou testabilité | print_summary au point de présentation. |
| 89 | Absence de types et docstrings | Lisibilité, maintenance ou testabilité | Signature typée, docstring, argparse et orchestration explicite. |

## Parties 2 à 6 : correction et conception
Imports organisés ; fonctions snake_case ; constantes UPPER_CASE ; noms précis ;
indentation de quatre espaces ; une responsabilité par fonction ; annotations ;
docstrings Google des fonctions publiques ; DataFrames copiées pour éviter les
effets de bord ; chemins reçus en paramètres ; pas d'exception ignorée.
load_sales_data charge ; validate_required_columns valide ; clean_sales_data nettoie ;
calculate_order_revenue calcule ; summarize_revenue_by_category agrège ; export_summary écrit.
run_pipeline, ajouté au TP3, orchestre ces six responsabilités.

## Parties 7 à 9 : Ruff, hooks et pipeline
Les corrections conceptuelles sont inscrites dans le code, puis Ruff organise les
imports et harmonise le format. Le profil strict original est conservé.
pre-commit déclenche Ruff puis pytest avant le commit. Les rapports sont livrés.
Le CSV original est traité en ligne de commande et son résumé est dans output/.
Le guide PDF TP1 cité par le notebook n'était pas joint : ce diagnostic porte sur
le notebook étudiant et le code réellement reçus.
