from transformers import pipeline

SENTIMENT_MODEL = "cardiffnlp/twitter-roberta-base-sentiment-latest"
#RoBERTa
THEME_MODEL = "facebook/bart-large-mnli"
#Zero-Shot Classification Score de pertinence


THEMES = [
    "loneliness",
    "psychological support and therapy",
    "symptoms such as sadness, fatigue or insomnia",
    "anxiety and stress",
    "family and relationships",
    "work and school pressure",
    "crisis and hopelessness",
    "hope and recovery",
]

_sentiment_pipe = None
_theme_pipe = None


def get_sentiment_pipe():
    """Charge le modèle une seule fois (le premier appel est lent)."""
    global _sentiment_pipe
    if _sentiment_pipe is None:
        _sentiment_pipe = pipeline(
            "sentiment-analysis",
            model=SENTIMENT_MODEL,
            truncation=True,
            max_length=512,
        )
    return _sentiment_pipe


def get_theme_pipe():
    global _theme_pipe
    if _theme_pipe is None:
        _theme_pipe = pipeline("zero-shot-classification", model=THEME_MODEL)
    return _theme_pipe


def analyze_sentiment(text: str) -> dict:
    result = get_sentiment_pipe()(text)[0]
    return {"label": result["label"].lower(), "score": round(result["score"], 4)}


def analyze_sentiments(texts: list) -> list:
    results = get_sentiment_pipe()(texts, batch_size=16)
    return [{"label": r["label"].lower(), "score": round(r["score"], 4)} for r in results]


def detect_theme(text: str, themes: list = THEMES, top_k: int = 2) -> dict:
    """Renvoie le thème dominant et les top_k thèmes avec leur score."""
    res = get_theme_pipe()(text, candidate_labels=themes, multi_label=False)
    ranked = [
        {"theme": label, "score": round(score, 4)}
        for label, score in zip(res["labels"], res["scores"])
    ][:top_k]
    return {"theme": ranked[0]["theme"], "score": ranked[0]["score"], "top": ranked}


def detect_themes(texts: list, themes: list = THEMES, top_k: int = 2) -> list:
    return [detect_theme(t, themes, top_k) for t in texts]


if __name__ == "__main__":
    exemples = [
        "i feel so alone and nobody understands me",
        "today was a good day, therapy is really helping me",
        "i cannot sleep anymore and i am exhausted all the time",
    ]
    for texte, s, th in zip(exemples, analyze_sentiments(exemples), detect_themes(exemples)):
        print(s["label"], "|", th["theme"], f"({th['score']})", "|", texte)