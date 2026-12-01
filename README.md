# Analyse de posts #Depression

Application Python qui collecte des posts X (Twitter) contenant #Depression, les nettoie, analyse leur sentiment et leurs thèmes avec Hugging Face, puis les stocke dans MongoDB. Le tout tourne dans Docker.

## Fonctionnement

```
scraper → tweets.json → nettoyage → analyse NLP → MongoDB
```

- **scraper.py** : collecte les posts via twitterapi.io
- **cleaning.py** : supprime URL, mentions, emojis, normalise le texte
- **nlp.py** : sentiment (positif / neutre / négatif) et thème (zero-shot)
- **db.py** : stockage dans MongoDB
- **main.py** : API FastAPI qui relie le tout

## Installation

1. Crée un fichier `.env` à la racine :

```
TWITTERAPI_IO_KEY=cle
```

2. Lance le projet (Docker Desktop doit être démarré) :

```
docker compose up --build -d
```

3. Ouvre http://127.0.0.1:8000/docs

## Utilisation

Dans l'interface `/docs`, exécute les routes dans cet ordre :

1. `POST /clean/file` : nettoie les posts collectés
2. `POST /analyze/file` : analyse sentiments et thèmes (le premier appel télécharge environ 2 Go de modèles)
3. `POST /save` : enregistre dans MongoDB
4. `GET /stats` : répartition des sentiments et des thèmes
5. `GET /tweets` : liste les posts (filtres `sentiment`, `theme`)

Pour collecter de nouveaux posts :

```
docker compose run --rm scraper
```

Pour arrêter :

```
docker compose down
```

## Données et éthique

Les posts portent sur la santé mentale : les @mentions sont anonymisées, et les données (`app/data/`) ainsi que le `.env` ne sont pas versionnés.

## Technologies

Python, FastAPI, Hugging Face Transformers, MongoDB, Docker
