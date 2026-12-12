# CRM Quality & BI : qualité des données et suivi des commandes

Démonstrateur de portfolio indépendant, sur des données **entièrement fictives**. Il simule un export CRM de commandes : aucun accès à Salesforce, à Air Liquide ni à des dossiers patients. Le but est de transformer un fichier imparfait en données fiables pour un suivi opérationnel.

## Reproduire les résultats

Python 3.10+ ; aucune dépendance externe. Dans ce dossier :

```sh
python3 crm_quality.py --as-of 2026-12-12 --out output
python3 -m unittest -v
```

Résultat attendu : **10 commandes lues, 7 acceptées, 3 rejetées, 5 anomalies**. En novembre pour le Nord : 2 livraisons, 1 à l’heure, 325,70 € livrés. Pour le Sud : 2 commandes ouvertes, dont 1 en retard au 12 décembre.

- `orders_clean.csv` : table de commandes avec indicateurs binaires de retard.
- `quality_issues.csv` : une ligne par anomalie, traçable jusqu’à la ligne d’entrée. Un rejet ne contribue à aucun KPI.
- `kpis_month_region.csv` : agrégats par mois de commande et région. Le taux de livraison à l’heure ne tient compte que des commandes livrées ; le backlog est daté par `--as-of`.

## Restitution dans Power BI

Importer `orders_clean.csv` sous le nom `orders_clean` et convertir `ordered_on` en date (ISO), `amount_eur` en décimal (séparateur point) et les deux colonnes de retard en nombres entiers. Mettre une carte par KPI, un segment Région, un visuel par mois de commande et un tableau des commandes en retard.

```dax
Livrées = CALCULATE(COUNTROWS(orders_clean), orders_clean[status] = "delivered")
Livrées à temps = [Livrées] - SUM(orders_clean[late_delivery])
Taux à temps = DIVIDE([Livrées à temps], [Livrées])
Commandes ouvertes en retard = SUM(orders_clean[overdue_open])
Montant livré = CALCULATE(SUM(orders_clean[amount_eur]), orders_clean[status] = "delivered")
```

Comparer les résultats au CSV agrégé. Ne pas moyenner les taux par région : recalculer le ratio sur le périmètre filtré. Importer `quality_issues.csv` séparément pour suivre et corriger les rejets. Le traitement conserve le premier enregistrement **valide** d’une commande ; les suivants sont consignés comme doublons. Ce dépôt fournit les CSV reproductibles et les mesures, pas un fichier PBIX ni une connexion CRM réelle.
