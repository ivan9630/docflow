# Tableau de bord de performance projet

## Vue Excel

Le pipeline génère `output/pilotage.xlsx`. Onglets **Portfolio** (secteurs, budget, dépenses, taux d'écart et taux de retard), **KPI** (détail), **Facts** (faits acceptés) et **Rejects** (anomalies). Ouvrir dans Excel pour recalculer les formules.

## Reproduire dans Power BI Desktop

Importer `fact.csv`, `dim_project.csv` et `dim_month.csv` en UTF-8. Dans Power Query, typer project et sector comme texte et plan, actual, days_late comme entiers. Créer une date mensuelle dans fact et dim_month : `Date.FromText([month] & "-01", [Format="yyyy-MM-dd", Culture="en-US"])`. Relier dim_project[project] à fact[project] et les deux colonnes de date mensuelle : relations 1:n, filtre de la dimension vers le fait. Laisser `kpi.csv` à part comme contrôle SQL, pas comme deuxième table de faits.

```dax
Budget = SUM(fact[plan])
Dépenses = SUM(fact[actual])
Écart € = [Dépenses] - [Budget]
Écart % = DIVIDE([Écart €], [Budget])
Snapshots = COUNTROWS(fact)
Snapshots en retard = CALCULATE([Snapshots], fact[days_late] > 0)
Taux de retard = DIVIDE(COALESCE([Snapshots en retard],0), [Snapshots])
```

Le taux de retard porte sur les snapshots projet × mois, pas le nombre de projets distincts. Un écart positif correspond à un dépassement. Préparer quatre cartes (budget, dépenses, écart, taux de retard), un histogramme mensuel budget/réel et une matrice projet × mois filtrable par secteur. En recette, vérifier les 72 snapshots, l'écart de +32 400 € et la réconciliation par mois et secteur avec `kpi.csv`.

### Extension proposée, non implémentée

Porter le modèle vers trois tables Delta Bronze/Silver/Gold dans Fabric ou Databricks ; traiter les arrivées tardives par réconciliation des clés projet × mois et préserver la trace du brut. Valider séparément l'exécution PySpark, la configuration des droits et les rafraîchissements.
