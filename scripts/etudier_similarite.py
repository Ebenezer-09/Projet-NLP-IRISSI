#!/usr/bin/env python3
"""Run the similarity search and KNN experiments on the cleaned corpus."""

import argparse
import hashlib
import json
import os
import platform
import re
from pathlib import Path

import gensim
import numpy as np
import sklearn
from gensim.models import Word2Vec
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import KNeighborsClassifier
from threadpoolctl import threadpool_limits

from comparer_baselines import LABELS, ROOT, TOKEN_PATTERN, evaluate, load_rows, prepare_text
from recherche_tfidf import rank_documents


WORD2VEC = dict(vector_size=100, window=5, min_count=2, workers=1, sg=1, epochs=25, seed=42)
K_VALUES = (3, 7, 15)
TOP_K = 5
QUERIES = (
    ("R01", "retard du train", None),
    ("R02", "réussite à un examen", "joie"),
    ("R03", "bruit la nuit", "peur"),
    ("R04", "réunion avec les collègues", None),
    ("R05", "attendre des résultats médicaux", None),
    ("R06", "zzqxxvvpq", None),
)


def tokenize(text):
    return re.findall(TOKEN_PATTERN, prepare_text(text))


def mean_word_vectors(model, documents):
    vectors = np.zeros((len(documents), model.vector_size), dtype=np.float32)
    for index, tokens in enumerate(documents):
        known = [model.wv[token] for token in tokens if token in model.wv]
        if known:
            vectors[index] = np.mean(known, axis=0)
    return vectors


def search(index_rows, index_vectors, transform, queries):
    query_vectors = transform([query for _, query, _ in queries])
    scores = cosine_similarity(query_vectors, index_vectors)
    return [dict(id=query_id, query=query, emotion=emotion,
                 hits=rank_documents(index_rows, row_scores, emotion, TOP_K))
            for (query_id, query, emotion), row_scores in zip(queries, scores, strict=True)]


def evaluate_knn(train_vectors, train_labels, validation_vectors, validation_labels):
    metrics = {}
    for k in K_VALUES:
        model = KNeighborsClassifier(n_neighbors=k, metric="cosine", algorithm="brute", weights="uniform")
        model.fit(train_vectors, train_labels)
        metrics[str(k)] = evaluate(validation_labels, model.predict(validation_vectors))
    return metrics


def fit_representations(train_texts):
    tfidf = TfidfVectorizer(preprocessor=prepare_text, token_pattern=TOKEN_PATTERN)
    tfidf.fit(train_texts)
    tokenized = [tokenize(text) for text in train_texts]
    word2vec = Word2Vec(sentences=tokenized, **WORD2VEC)

    def transform_word2vec(texts):
        return mean_word_vectors(word2vec, [tokenize(text) for text in texts])

    return {
        "tfidf": (tfidf.transform, len(tfidf.vocabulary_)),
        "word2vec": (transform_word2vec, len(word2vec.wv)),
    }


def compare(corpus, queries):
    splits = load_rows(corpus)
    train, validation = splits["train"], splits["validation"]
    train_texts, train_labels = [row["text"] for row in train], [row["label"] for row in train]
    validation_texts = [row["text"] for row in validation]
    validation_labels = [row["label"] for row in validation]

    representations = {}
    fitted = fit_representations(train_texts)
    bow = CountVectorizer(preprocessor=prepare_text, token_pattern=TOKEN_PATTERN).fit(train_texts)
    fitted["bow"] = (bow.transform, len(bow.vocabulary_))
    for name, (transform, size) in fitted.items():
        train_vectors = transform(train_texts)
        validation_vectors = transform(validation_texts)
        empty = (validation_vectors != 0).sum(axis=1) == 0
        representations[name] = {
            "dimensions": train_vectors.shape[1], "vocabulary_size": size,
            "empty_validation_vectors": int(np.sum(np.asarray(empty))),
            "knn": evaluate_knn(train_vectors, train_labels, validation_vectors, validation_labels),
        }
        if name != "bow":
            representations[name]["search"] = search(train, train_vectors, transform, queries)

    return {
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "versions": {"python": platform.python_version(), "scikit_learn": sklearn.__version__,
                     "gensim": gensim.__version__, "numpy": np.__version__},
        "fit_split": "train", "fit_rows": len(train), "search_index_split": "train",
        "evaluation_split": "validation", "evaluation_rows": len(validation), "class_order": LABELS,
        "configuration": {"token_pattern": TOKEN_PATTERN, "word2vec": WORD2VEC,
                          "python_hash_seed": os.environ.get("PYTHONHASHSEED"),
                          "knn_k": K_VALUES, "knn_weights": "uniform", "metric": "cosine", "top_k": TOP_K},
        "representations": representations,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "donnees/french_emotion/corpus.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "resultats/similarite_knn_validation.json")
    parser.add_argument("--query", help="Exécuter une recherche libre avec les deux représentations")
    parser.add_argument("--emotion", choices=LABELS, help="Filtrer les résultats d’une recherche libre")
    args = parser.parse_args()
    if args.emotion and args.query is None:
        parser.error("--emotion requiert --query")
    with threadpool_limits(limits=1):
        if args.query is not None:
            train = load_rows(args.corpus)["train"]
            texts = [row["text"] for row in train]
            results = {name: search(train, transform(texts), transform, [("libre", args.query, args.emotion)])[0]
                       for name, (transform, _) in fit_representations(texts).items()}
            print(json.dumps(results, ensure_ascii=False, indent=2))
            return
        report = compare(args.corpus, QUERIES)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, result in report["representations"].items():
        for k, scores in result["knn"].items():
            print(f"{name:<9} k={k:>2}  accuracy={scores['accuracy']:.4f}  macro-F1={scores['macro_f1']:.4f}")


if __name__ == "__main__":
    main()
