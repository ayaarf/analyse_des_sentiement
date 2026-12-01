import html
import re

URL_RE = re.compile(r"https?://\S+|www\.\S+")
MENTION_RE = re.compile(r"@\w+")
HASHTAG_RE = re.compile(r"#(\w+)")
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"   # emojis
    "\U00002600-\U000027BF"   
    "\U0001F000-\U0001F2FF"
    "\U0000FE0F\U0000200D"    
    "]+",
    flags=re.UNICODE,
)
REPEAT_RE = re.compile(r"(.)\1{2,}")   # sooooo -> soo
SPACES_RE = re.compile(r"\s+")


def clean_text(text: str, lowercase: bool = True) -> str:
    text = html.unescape(text or "")          
    text = URL_RE.sub(" ", text)              
    text = MENTION_RE.sub(" ", text)          
    text = HASHTAG_RE.sub(r"\1", text)       
    text = EMOJI_RE.sub(" ", text)            
    text = REPEAT_RE.sub(r"\1\1", text)       # lettres répétées
    text = SPACES_RE.sub(" ", text).strip()   
    return text.lower() if lowercase else text


if __name__ == "__main__":
    exemple = "I feel soooo alone 😢 @friend check https://t.co/abc #Depression &amp; anxiety"
    print("Avant :", exemple)
    print("Après :", clean_text(exemple))