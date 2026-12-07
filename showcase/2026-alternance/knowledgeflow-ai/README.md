# KnowledgeFlow AI

Prototype local d’assistant de productivité interne : recherche documentaire, RAG avec citations, synthèse de réunions. Projet de portfolio indépendant, sans affiliation avec SAHAR.

## Architecture
React/TypeScript → FastAPI → SQLite → Ollama (Qwen 2.5 et embeddings Nomic). JWT, mots de passe scrypt, isolation des documents par utilisateur. Recherche lexicale ou sémantique.

## Démarrage WSL Ubuntu
Prérequis : Python 3.10+, Node 22, Ollama. Depuis ce dossier :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt pytest httpx
pytest -q
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
export JWT_SECRET=$(python -c 'import secrets; print(secrets.token_hex(32))')
export RETRIEVAL_MODE=semantic
uvicorn backend.app:app --port 8000
```

Ollama doit écouter sur le port 11434. Dans un deuxième terminal :

```bash
cd frontend
npm install
npm run dev
```

Ouvrir http://localhost:5173. Créer un compte, se connecter, coller `demo/runbook.txt`, indexer puis demander « Quand déclencher le rollback ? ». Utiliser `demo/meeting.txt` pour tester la synthèse. Swagger : http://localhost:8000/docs. Sans Ollama, utiliser `RETRIEVAL_MODE=lexical` et la fonction Recherche seule. Réindexer après changement de mode.

## Docker
Créer `.env` avec JWT_SECRET (secret aléatoire de 32 caractères minimum) et éventuellement RETRIEVAL_MODE=semantic. Ollama doit être accessible via host.docker.internal ; ne pas exposer Ollama sur Internet. Exécuter `docker compose up --build`, puis ouvrir http://localhost:8080.

## Kubernetes
Exemple backend uniquement dans `k8s/app.yaml`. Construire et charger l’image `knowledgeflow-backend:local`, créer le secret `knowledgeflow-secret` avec la clé `jwt`, prévoir un service Ollama `ollama` et un provisionneur de volumes. Exécuter `kubectl apply -f k8s/app.yaml`, puis `kubectl port-forward svc/knowledgeflow 8000:8000`.

## Tests et limites
Cinq tests backend exécutés sur le prototype initial : authentification, isolation et suppression, recherche, orchestration RAG, synthèse et recherche sémantique (LLM et embeddings simulés). Le frontend, Docker, Kubernetes et les appels réels Ollama restent à valider. SQLite, pas PostgreSQL/pgvector ; pas de LangChain, OAuth2 externe, upload PDF ou contrôle automatique de la fidélité des citations. Entrée documentaire en texte. Prototype mono-instance, sans limitation de débit ni protection complète contre les injections de prompt. Ne pas charger de données confidentielles avant audit. Le GPU 8 Go peut nécessiter un contexte réduit ou un modèle plus petit.

## CI
Le workflow à la racine du dépôt exécute les tests backend et la compilation frontend. Le workflow dans le sous-dossier est conservé comme modèle pour une publication autonome.
