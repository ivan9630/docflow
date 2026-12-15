# Facility AI Lab

Démonstrateur personnel et local de facility management, sur données fictives. Il réunit deux parcours indépendants : **triage agentique par règles** et **gouvernance d’une plateforme IA**. Pas de LLM, de cloud, de données internes ni de connexion à un outil de tickets. L’objectif est de rendre les décisions et les garde-fous faciles à vérifier avant toute intégration.

## Démarrage

Python 3.10+ ; aucune dépendance externe. Dans ce répertoire :

```bash
python demo.py triage
python demo.py triage --simulate-approval
python demo.py governance
python -m unittest -v
```

| Parcours | Résultat observable |
| --- | --- |
| Triage | 3 propositions explicables : une fuite vers la plomberie, un luminaire vers l’électricité, un cas inconnu vers le triage manuel. Aucune affectation sans validation. |
| Triage avec validation | Le superviseur fictif valide la fuite ; une seule affectation apparaît dans une boîte d’envoi **simulée en mémoire**. Une nouvelle validation ne crée pas de doublon. |
| Gouvernance | Un appel utilise le quota de la session ; un deuxième est refusé. Un demandeur ne peut ni approuver ni consulter l’audit ; l’auditeur consulte le rapport. |

## Décisions de conception

- **Triage** : règles déterministes et motifs explicites ; aucun texte de ticket ne devient une commande. Les règles ne prétendent pas évaluer une urgence réelle.
- **Rôles** : demandeur (proposer), superviseur (approuver et consulter), auditeur (consulter). L’application utilise des acteurs de démonstration ; ce n’est pas une authentification.
- **Audit** : le rapport de démonstration conserve l’acteur fictif, le type d’événement et la référence du ticket, pas la description. Le rapport expose les usages et les affectations simulés.
- **Limites** : les identités, files, quotas et rapports sont en mémoire ; un lancement constitue une nouvelle session. Ni licence réelle, ni Azure, ni API d’entreprise, ni exécution non supervisée. Une version déployée demanderait notamment authentification, stockage transactionnel, politique de conservation et tests d’intégration.

`facility.py` contient le domaine et les contrôles ; `demo.py` exécute les parcours ; `test_facility.py` couvre les règles, les quotas, les refus et l’idempotence.
