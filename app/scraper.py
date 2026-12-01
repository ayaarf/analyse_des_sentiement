import os
import re
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("TWITTERAPI_IO_KEY")
if not API_KEY:
    raise RuntimeError("Clé API introuvable : vérifie le nom de la variable dans .env")

URL = "https://api.twitterapi.io/twitter/tweet/advanced_search"

# Le script est dans app/, la sortie va dans app/data/tweets.json
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(BASE_DIR, "data", "tweets.json")

QUERY = '(#Depression OR "I feel depressed" OR "I am depressed") lang:en -is:retweet -filter:links'


def get_page(params, headers, retries=3):
    for attempt in range(retries):
        response = requests.get(URL, headers=headers, params=params, timeout=30)
        if response.status_code == 429:
            wait = 6 * (attempt + 1)
            print(f"429 reçu, nouvelle tentative dans {wait}s...")
            time.sleep(wait)
            continue
        response.raise_for_status()
        return response.json()
    raise RuntimeError("Trop de 429 consécutifs, réessaie plus tard.")


def is_useful(text):
    if len(re.findall(r"#\w+", text)) > 3:   # trop de hashtags = promo
        return False
    if "http" in text:                        # lien = souvent promo
        return False
    if len(text.split()) < 8:                 # trop court
        return False
    return True


def anonymize(text):
    return re.sub(r"@\w+", "@user", text)     # retire les pseudos mentionnés


def to_record(tweet):
    return {
        "id": tweet.get("id"),
        "text": anonymize(tweet.get("text", "")),
        "created_at": tweet.get("createdAt"),
        "lang": tweet.get("lang"),
        "like_count": tweet.get("likeCount", 0),
        "retweet_count": tweet.get("retweetCount", 0),
        "reply_count": tweet.get("replyCount", 0),
    }


def collect_posts(query=QUERY, max_pages=3, delay=6):
    headers = {"X-API-Key": API_KEY}
    records, seen_ids = [], set()
    cursor = ""

    for page in range(max_pages):
        params = {"query": query, "queryType": "Latest", "cursor": cursor}
        data = get_page(params, headers)

        for tweet in data.get("tweets", []):
            tid = tweet.get("id")
            if tid in seen_ids or not is_useful(tweet.get("text", "")):
                continue
            seen_ids.add(tid)
            records.append(to_record(tweet))

        print(f"Page {page + 1} : {len(records)} tweets retenus")

        if not data.get("has_next_page"):
            break
        cursor = data.get("next_cursor", "")
        time.sleep(delay)

    return records


def save_json(records, path=OUTPUT_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print(f"{len(records)} tweets sauvegardés dans {os.path.normpath(path)}")


if __name__ == "__main__":
    save_json(collect_posts())