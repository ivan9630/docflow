# Procédures de diagnostic / Troubleshooting

## Français
1. Identifier le poste et recueillir l'autorisation de diagnostic.
2. Documenter le symptôme, l'heure et la portée (un poste ou plusieurs).
3. Relever l'OS, la connectivité et la configuration DNS (lecture seule).
4. Tester ponctuellement le service approuvé : nom DNS et port attendus.
5. Conserver les résultats, évaluer la criticité et escalader si nécessaire.
6. Rédiger un compte rendu sans identifiants, mots de passe ni données sensibles.

### Active Directory / Office 365 / macOS
- Environnement de labo non déployé. Concepts à vérifier : comptes, groupes, politiques d'accès et postes gérés.
- Ne pas attribuer une expertise de production sur ces outils à partir de cette documentation.

### Réseau : VLAN, 802.1Q, RADIUS, Aruba
- VLAN : segmentation logique de niveau 2 ; 802.1Q : étiquetage VLAN sur liens compatibles.
- RADIUS : protocole d'authentification centralisée ; ne pas confondre 802.1Q et 802.1X.
- Commutateurs Aruba : commandes spécifiques au modèle/OS, jamais appliquées dans ce projet.

## English
1. Obtain authorization before diagnosing the workstation.
2. Record the symptom, timestamp and scope.
3. Collect OS, DNS and connectivity information in read-only mode.
4. Test only the explicitly approved endpoint and TCP port.
5. Assess severity and escalate when necessary.
6. Write a technical report without credentials or personal data.

**This project is a learning lab, not a production AD, M365, macOS or Aruba deployment.**
