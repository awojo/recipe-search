import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from nltk.stem import PorterStemmer

STOPWORDS_PATH = Path(__file__).resolve().parent / "stopwords.txt"

# A run of letters, optionally with an inner apostrophe ("don't", "baker's").
WORD_PATTERN = re.compile(r"[a-z]+(?:'[a-z]+)?")


def normalize(text):
    """Lowercase, straighten apostrophes, and strip accents (jalapeño -> jalapeno)."""
    text = text.lower().replace("’", "'")
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def whitespace_tokenize(text):
    """Split on spaces only. Punctuation stays attached: "onion," != "onion"."""
    return text.split()


def regex_tokenize(text):
    """Keep words only: drop punctuation and numbers, split "low-fat"."""
    return WORD_PATTERN.findall(text)


TOKENIZERS = {
    "whitespace": whitespace_tokenize,
    "regex": regex_tokenize,
}


@lru_cache(maxsize=None)
def load_stopwords(path=STOPWORDS_PATH):
    return frozenset(path.read_text(encoding="utf-8").split())


# Recipes repeat the same words constantly, so cache each word's stem.
stem = lru_cache(maxsize=None)(PorterStemmer().stem)


class Analyzer:
    """One fixed combination of tokenizer, stemming, and stopword removal."""

    def __init__(self, tokenizer="regex", stemming=False, remove_stopwords=False):
        if tokenizer not in TOKENIZERS:
            raise ValueError(f"Unknown tokenizer: {tokenizer}")

        self.tokenize = TOKENIZERS[tokenizer]
        self.stemming = stemming
        self.stopwords = load_stopwords() if remove_stopwords else frozenset()

    def analyze(self, text):
        tokens = self.tokenize(normalize(text))
        tokens = [token for token in tokens if token not in self.stopwords]

        if self.stemming:
            tokens = [stem(token) for token in tokens]

        return tokens
