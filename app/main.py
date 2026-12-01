import json
import os
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.cleaning import clean_text
from app.nlp import analyze_sentiment, detect_theme
from app.db import get_collection, save_tweets

app = FastAPI(title="Depression Tweets API")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_FILE = os.path.join(BASE_DIR, "data", "tweets.json")
CLEAN_FILE = os.path.join(BASE_DIR, "data", "tweets_clean.json")
ANALYZED_FILE = os.path.join(BASE_DIR, "data", "tweets_analyzed.json")


class TextIn(BaseModel):
    text: str
    lowercase: bool = True


class BatchIn(BaseModel):
    texts: List[str]
    lowercase: bool = True


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/clean")
def clean_one(payload: TextIn):
    return {"original": payload.text, "cleaned": clean_text(payload.text, payload.lowercase)}



@app.post("/clean/file")
def clean_file():
    """Lit app/data/tweets.json, nettoie chaque texte, écrit app/data/tweets_clean.json."""
    if not os.path.exists(RAW_FILE):
        raise HTTPException(status_code=404, detail="tweets.json introuvable")

    with open(RAW_FILE, encoding="utf-8") as f:
        tweets = json.load(f)

    cleaned = []
    for t in tweets:
        text_clean = clean_text(t.get("text", ""))
        if len(text_clean.split()) >= 3:
            cleaned.append({**t, "text_clean": text_clean})

    with open(CLEAN_FILE, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, ensure_ascii=False, indent=2)

    return {"input": len(tweets), "kept": len(cleaned), "output": "app/data/tweets_clean.json"}


@app.post("/analyze")
def analyze_one(payload: TextIn):
    """Nettoie puis analyse un texte : sentiment + thème."""
    cleaned = clean_text(payload.text, payload.lowercase)
    return {
        "cleaned": cleaned,
        "sentiment": analyze_sentiment(cleaned),
        "theme": detect_theme(cleaned),
    }


@app.post("/analyze/file")
def analyze_file():
    """Lit tweets_clean.json, ajoute sentiment et thème, écrit tweets_analyzed.json."""
    if not os.path.exists(CLEAN_FILE):
        raise HTTPException(status_code=404, detail="tweets_clean.json introuvable : lance /clean/file d'abord")

    with open(CLEAN_FILE, encoding="utf-8") as f:
        tweets = json.load(f)

    analyzed = []
    for t in tweets:
        text = t["text_clean"]
        analyzed.append({
            **t,
            "sentiment": analyze_sentiment(text),
            "theme": detect_theme(text),
        })

    with open(ANALYZED_FILE, "w", encoding="utf-8") as f:
        json.dump(analyzed, f, ensure_ascii=False, indent=2)

    return {"analyzed": len(analyzed), "output": "app/data/tweets_analyzed.json"}


@app.post("/save")
def save_to_mongo():
    """Enregistre tweets_analyzed.json dans MongoDB (sans doublons)."""
    if not os.path.exists(ANALYZED_FILE):
        raise HTTPException(status_code=404, detail="tweets_analyzed.json introuvable : lance /analyze/file d'abord")

    with open(ANALYZED_FILE, encoding="utf-8") as f:
        tweets = json.load(f)

    return save_tweets(tweets)


@app.get("/tweets")
def list_tweets(sentiment: Optional[str] = None, theme: Optional[str] = None, limit: int = 20):
    """Consulte les tweets stockés. Filtres : sentiment (negative/neutral/positive), theme (texte exact)."""
    query = {}
    if sentiment:
        query["sentiment.label"] = sentiment.lower()
    if theme:
        query["theme.theme"] = theme

    docs = list(get_collection().find(query).limit(min(limit, 100)))
    return {"count": len(docs), "tweets": docs}


@app.get("/stats")
def stats():
    """Répartition des sentiments et des thèmes."""
    col = get_collection()
    by_sentiment = list(col.aggregate([
        {"$group": {"_id": "$sentiment.label", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]))
    by_theme = list(col.aggregate([
        {"$group": {"_id": "$theme.theme", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]))
    return {
        "total": col.count_documents({}),
        "sentiments": {d["_id"]: d["count"] for d in by_sentiment},
        "themes": {d["_id"]: d["count"] for d in by_theme},
    }