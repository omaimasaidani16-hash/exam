# API de projets collaboratifs

FastAPI, Pydantic v2, SQLAlchemy 2, SQLite, JWT et pytest.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Python 3.11 ou plus récent.

## Lancement

```bash
uvicorn app.main:app --reload
```

Documentation interactive : http://127.0.0.1:8000/docs

La base `app.db` est créée au démarrage.

| Variable | Rôle | Défaut |
|---|---|---|
| `SECRET_KEY` | Signature des JWT (32 caractères ou plus) | aléatoire à chaque démarrage |
| `DATABASE_URL` | Base de données | `sqlite:///./app.db` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Durée de vie d'un jeton | `60` |

Définissez `SECRET_KEY` pour que les jetons restent valides après un redémarrage.

## Essai rapide dans /docs

1. `POST /signup` pour créer un compte.
2. `POST /login` avec le corps JSON `{"email": "...", "password": "..."}` pour obtenir un jeton.
3. Bouton **Authorize** : collez le jeton JWT obtenu.
4. `POST /projects`, puis les autres endpoints.

## Pagination, filtres et notifications

| Requête | Effet |
|---|---|
| `GET /projects?limit=10&offset=20` | pagination (aussi sur les tâches et les commentaires), 20 par défaut, 100 au plus |
| `GET /projects/{project_id}/tasks?status=done` | tâches par statut |
| `GET /projects?user_id=2` | mes projets dont l'utilisateur 2 est aussi membre |

L'ajout d'un membre et l'assignation d'une tâche écrivent un e-mail fictif dans les journaux.

## Tests

```bash
pytest
```

Les tests d'intégration utilisent une base SQLite en mémoire et ne touchent pas à `app.db`.
Les tests unitaires (`tests/unit`) n'utilisent ni base ni HTTP : `pytest tests/unit`.

## Architecture

`routes -> controllers -> services -> repositories -> models`

| Dossier | Contenu |
|---|---|
| `app/core` | configuration, base de données, sécurité, exceptions |
| `app/models` | modèles SQLAlchemy |
| `app/schemas` | entrées et sorties Pydantic |
| `app/interfaces` | contrats (`Protocol`) des services et repositories |
| `app/repositories` | accès aux données |
| `app/services` | logique métier, sans dépendance à FastAPI |
| `app/controllers` | lien entre les routes et les services |
| `app/routes` | endpoints |
| `app/dependencies` | utilisateur courant, permissions, injection |

Documents : [MCD (PDF)](docs/MCD.pdf), [MCD (image)](docs/MCD.png), [rapport d'architecture](docs/Rapport_architecture.pdf).

## Droits d'accès

| Action | Propriétaire | Contributeur | Visiteur | Non membre |
|---|---|---|---|---|
| Consulter projet, tâches, commentaires | oui | oui | oui | 404 |
| Modifier le projet, gérer les tâches, commenter | oui | oui | 403 | 404 |
| Supprimer le projet, gérer les membres | oui | 403 | 403 | 404 |

## Choix d'implémentation

L'énoncé ne précise pas ces points :

- Un non-membre reçoit 404 pour ne pas révéler l'existence du projet.
- Le créateur devient propriétaire. Il est unique et ne peut pas être retiré.
- Statuts d'une tâche : `todo`, `in_progress`, `done`.
- `PUT` ne modifie que les champs envoyés ; `"assignee_id": null` désassigne.
- Retirer un membre désassigne ses tâches. Ses commentaires sont conservés.
- Supprimer un projet ou une tâche supprime les données liées.
- `GET /users/{id}` est ouvert à tout utilisateur connecté.
- Les champs inconnus (par exemple `author_id`) sont refusés avec 422.
- Pour changer le rôle d'un membre : le retirer puis l'ajouter à nouveau (ses tâches sont alors désassignées).

## Utilisation d'un assistant IA

J'ai utilisé Claude (Anthropic) à partir de l'énoncé du test :

- rédaction d'un prompt décrivant l'architecture et les règles ;
- génération par Claude du code, des tests, du MCD, du rapport d'architecture et de ce README ;
- exécution des tests et vérification du démarrage du serveur par Claude.

Mes propres relectures et modifications : **à compléter avant le rendu**.
