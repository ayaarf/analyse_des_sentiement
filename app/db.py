import json
import os

from dotenv import load_dotenv
from pymongo import MongoClient, ReplaceOne

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "depression_tweets")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ANALYZED_FILE = os.path.join(BASE_DIR, "data", "tweets_analyzed.json")

_client = None


def get_collection():
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    return _client[MONGO_DB]["tweets"]
#Collection


def save_tweets(tweets: list) -> dict:
    """Insère ou met à jour les tweets (l'id du tweet sert de clé : pas de doublons)."""
    ops = [ReplaceOne({"_id": t["id"]}, {**t, "_id": t["id"]}, upsert=True) for t in tweets]
    if not ops:
        return {"upserted": 0, "modified": 0, "total": get_collection().count_documents({})}
    res = get_collection().bulk_write(ops)
    return {
        "upserted": res.upserted_count,
        "modified": res.modified_count,
        "total": get_collection().count_documents({}),
    }


if __name__ == "__main__":
    with open(ANALYZED_FILE, encoding="utf-8") as f:
        tweets = json.load(f)

    print("Résultat :", save_tweets(tweets))

    exemple = get_collection().find_one()
    print("Exemple :", exemple["text_clean"], "|", exemple["sentiment"]["label"], "|", exemple["theme"]["theme"])