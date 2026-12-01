# IT Support Lab — diagnostic d'un parc Windows / Linux

Projet personnel de démonstration pour une candidature en alternance au support informatique de proximité. **Aucune mission effectuée pour l'EFS et aucun environnement EFS utilisé.**

## Objectifs
- Inventaire de postes et contrôle de conformité de données
- Diagnostic DNS et connectivité TCP, sans balayage réseau
- Collecte système Windows via PowerShell
- Incidents simulés et documentation FR/EN
- Rappels d'Active Directory, Microsoft 365, Apple/macOS, VLAN, Aruba, RADIUS et 802.1Q **documentés uniquement** : pas d'affirmation d'administration réelle

## Utilisation
Python 3.10+ sans dépendance :
```bash
python src/it_support_lab.py inventory --file data/hosts.csv
python src/it_support_lab.py diagnose --host example.com --port 443
python -m unittest discover -s tests -v
```
Sur Windows PowerShell 5.1+ :
```powershell
powershell -NoProfile -File scripts/windows-diagnostic.ps1
```
La commande PowerShell collecte des informations locales, sans les transmettre à un serveur. Elle n'exécute pas de modification.

## Sécurité / limites
- L'inventaire fourni est **fictif**.
- Le diagnostic TCP ne teste qu'un hôte et un port indiqués explicitement par l'utilisateur.
- Aucun mot de passe, compte réel, donnée personnelle ou scan de réseau.
- Active Directory / Microsoft 365 / Apple / Aruba / RADIUS ne sont pas déployés ou prétendus maîtrisés via ce laboratoire.
- Les commandes de documentation pour systèmes d'entreprise sont informatives et doivent être validées par un administrateur autorisé.
