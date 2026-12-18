# Project Performance Lab

Portfolio sur données fictives : 12 projets, trois secteurs, six mois, 77 lignes entrantes. Aucun lien avec un SI industriel réel.

## Deux livrables

1. **Pipeline qualité Python / SQL** : Bronze (données brutes numérotées), Silver (validation et dédoublonnage), Gold (modèle en étoile). Quarantaine des dates, coûts ou secteurs incohérents, avec numéro de ligne. Les clés étrangères et l'unicité projet × mois sont imposées en SQLite.
2. **Pilotage BI** : exports CSV, classeur Excel (tableaux structurés, SUMIF, mise en forme conditionnelle et graphique budget/réel), et [guide Power BI avec Power Query et mesures DAX](BI.md).

```bash
python -m pip install -r requirements.txt
python pipeline.py --out output
python -m unittest -v
```

Résultat attendu : **77 entrées, 72 snapshots valides et 5 rejets**. Écart cumulé **+32 400 €** au-dessus du budget fictif. Les snapshots sont des valeurs mensuelles (pas des cumuls à date). Pour charger un autre fichier : `python pipeline.py --input donnees.csv --out output`. Seuls six champs sont admis, dans cet ordre : project,sector,month,plan,actual,days_late. Le mois est au format YYYY-MM, les coûts en euros entiers non négatifs et le retard en jours non négatifs. En cas de doublon, conserver la première ligne valide ; un secteur divergent est rejeté.

Limites : SQLite local et données simulées, pas de déploiement Fabric/Databricks, pas de moteur PySpark, pas de fichier natif Power BI. Les étapes Power Query/DAX sont une recette documentée, non exécutée dans Power BI Desktop.
