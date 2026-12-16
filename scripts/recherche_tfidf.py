"""Fit and query the shared TF-IDF document index."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from comparer_baselines import TOKEN_PATTERN, prepare_text


def rank_documents(index_rows, scores, emotion, limit):
    candidates = [
        (float(score), row) for row, score in zip(index_rows, scores, strict=True)
        if score > 0 and (emotion is None or row["label"] == emotion)
    ]
    candidates.sort(key=lambda hit: (-hit[0], hit[1]["id"]))
    return [dict(id=row["id"], text=row["text"], label=row["label"], cosine=score)
            for score, row in candidates[:limit]]


class TfidfIndex:
    def __init__(self, rows):
        self.rows = rows
        self.vectorizer = TfidfVectorizer(preprocessor=prepare_text, token_pattern=TOKEN_PATTERN)
        self.vectors = self.vectorizer.fit_transform([row["text"] for row in rows])

    def search(self, query, emotion=None, limit=5):
        vector = self.vectorizer.transform([query])
        scores = cosine_similarity(vector, self.vectors)[0]
        return rank_documents(self.rows, scores, emotion, limit)
