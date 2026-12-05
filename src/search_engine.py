import csv
import json
import math
from collections import Counter, defaultdict

from src.text_processing import Analyzer, load_stopwords

# tf and tfidf rank by cosine similarity; bm25 is Okapi BM25.
RANKINGS = ("tf", "tfidf", "bm25")
BM25_K1 = 1.2
BM25_B = 0.75

# The title usually names the dish, so its words are counted three times.
TITLE_WEIGHT = 3


def load_recipes(path):
    """Read the sample CSV and decode its JSON list columns."""
    with open(path, encoding="utf-8", newline="") as file:
        recipes = list(csv.DictReader(file))

    for recipe in recipes:
        recipe["ingredients"] = json.loads(recipe["ingredients"])
        recipe["directions"] = json.loads(recipe["directions"])

    return recipes


def document_text(recipe, title_weight=TITLE_WEIGHT):
    """The searchable text of a recipe."""
    title = [recipe["title"]] * title_weight
    return "\n".join(title + recipe["ingredients"] + recipe["directions"])


class SearchEngine:

    def __init__(
        self, recipes, analyzer=None, ranking="tfidf", title_weight=TITLE_WEIGHT
    ):
        if ranking not in RANKINGS:
            raise ValueError(f"Unknown ranking method: {ranking}")
        if not recipes:
            raise ValueError("No recipes to index")

        self.recipes = recipes
        self.analyzer = analyzer or Analyzer()
        self.ranking = ranking
        self.title_weight = title_weight
        self._build_index()

    def _build_index(self):
        # postings: term -> list of (document number, term frequency)
        postings = defaultdict(list)
        self.doc_lengths = []
        doc_counts = []

        for doc, recipe in enumerate(self.recipes):
            text = document_text(recipe, self.title_weight)
            counts = Counter(self.analyzer.analyze(text))
            doc_counts.append(counts)
            self.doc_lengths.append(sum(counts.values()))

            for term, tf in counts.items():
                postings[term].append((doc, tf))

        # A plain dict, so that looking up an unknown term cannot add it.
        self.postings = dict(postings)
        self.average_length = sum(self.doc_lengths) / len(self.recipes)

        # Cosine norms need document frequencies, so they come second.
        self.doc_norms = [self._norm(counts) for counts in doc_counts]

    def _idf(self, term):
        total = len(self.recipes)
        df = len(self.postings[term])

        if self.ranking == "bm25":
            return math.log(1 + (total - df + 0.5) / (df + 0.5))
        if self.ranking == "tfidf":
            return math.log(total / df)
        return 1.0

    # tf and tfidf both use log-scaled term frequency, so they differ only in IDF.
    def _weight(self, term, tf):
        return (1 + math.log(tf)) * self._idf(term)

    def _norm(self, counts):
        return math.sqrt(sum(self._weight(t, tf) ** 2 for t, tf in counts.items()))

    def _cosine_scores(self, query_counts):
        scores = defaultdict(float)
        query_norm = self._norm(query_counts)

        for term, query_tf in query_counts.items():
            query_weight = self._weight(term, query_tf)

            for doc, tf in self.postings[term]:
                product = query_weight * self._weight(term, tf)
                # A zero product means the term is in every document (IDF 0).
                if product > 0:
                    scores[doc] += product / (query_norm * self.doc_norms[doc])

        return scores

    def _bm25_scores(self, query_counts):
        scores = defaultdict(float)

        for term, query_tf in query_counts.items():
            idf = self._idf(term)

            for doc, tf in self.postings[term]:
                length_ratio = self.doc_lengths[doc] / self.average_length
                saturation = tf + BM25_K1 * (1 - BM25_B + BM25_B * length_ratio)
                scores[doc] += query_tf * idf * tf * (BM25_K1 + 1) / saturation

        return scores

    def search(self, query, k=10):
        """Return up to k (recipe, score) pairs, best first."""
        if k <= 0:
            raise ValueError("k must be positive")

        # Terms that appear in no recipe cannot affect the ranking.
        query_counts = Counter(
            term for term in self.analyzer.analyze(query) if term in self.postings
        )

        if self.ranking == "bm25":
            scores = self._bm25_scores(query_counts)
        else:
            scores = self._cosine_scores(query_counts)

        # Break ties by document order so that every run gives the same ranking.
        # Rounding stops floating-point noise from deciding a tie.
        ranked = sorted(
            scores.items(), key=lambda item: (-round(item[1], 10), item[0])
        )

        return [(self.recipes[doc], score) for doc, score in ranked[:k]]

    def matched_ingredients(self, query, recipe):
        """Ingredient lines that share a term with the query."""
        # Skip stopwords, or "chicken and rice" would match "salt and pepper".
        stopwords = load_stopwords()
        words = [word for word in query.split() if word.lower() not in stopwords]
        terms = set(self.analyzer.analyze(" ".join(words)))
        return [
            line for line in recipe["ingredients"]
            if terms.intersection(self.analyzer.analyze(line))
        ]
