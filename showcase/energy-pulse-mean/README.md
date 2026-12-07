# EnergyPulse — supervision énergétique MEAN
Projet personnel sur données synthétiques, indépendant d'EDF. Tableau de bord des sites énergétiques, alertes filtrables, acquittement et historique. Angular/TypeScript/RxJS, Node.js/Express, MongoDB/Mongoose, API REST et Git.
## Démarrage
Node 20+, Docker. Dans ce dossier : docker compose up -d mongo ; npm install ; npm run seed ; npm run api. Dans un autre terminal : npm start. Ouvrir http://localhost:4200. API sur 127.0.0.1:3000. npm test puis npm run build.
Les alertes sont fictives. Le service est destiné au développement local, sans authentification : ne pas exposer sur Internet. Le code est fourni pour validation locale ; aucun résultat de build ou de test n'est revendiqué avant exécution.
## Architecture
Angular utilise HttpClient et RxJS (timer, switchMap, catchError) pour actualiser les alertes. Express valide les filtres et les transitions ; Mongoose persiste les mesures et les alertes. Le tableau affiche des KPI calculés sur la liste filtrée. Le seed est idempotent.
