#!/usr/bin/env python3
"""Evaluate the configurations fixed on validation against the held-out test split."""

import csv
import hashlib
import io
import json
import platform
from collections import Counter

import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from threadpoolctl import threadpool_limits

from comparer_baselines import LABELS, ROOT, TOKEN_PATTERN, evaluate, prepare_text
from preparer_corpus import normalized


CORPUS = ROOT / "donnees/french_emotion/corpus.csv"
EXPECTED_DIGEST = "4369385a89705b0abc1ab0443c852322e8215fdeadc4c32c197a18dac69f95b1"
EXPECTED_COUNTS = {"train": 9798, "validation": 2098, "test": 2099}
RESULTS = ROOT / "resultats"
TFIDF = dict(token_pattern=TOKEN_PATTERN, ngram_range=(1, 1), min_df=1,
             norm="l2", smooth_idf=True, sublinear_tf=False)
NB = dict(alpha=1.0)
KNN = dict(n_neighbors=15, metric="cosine", algorithm="brute", weights="uniform")


def read_corpus():
    data = CORPUS.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_DIGEST:
        raise ValueError("L’empreinte du corpus a changé. Réviser le protocole avant le test.")
    reader = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
    splits = {name: [] for name in EXPECTED_COUNTS}
    fingerprints = {}
    for row in reader:
        split = row["split"]
        key = normalized(row["text"])
        if not key or row["label"] not in LABELS or split not in splits:
            raise ValueError(f"Ligne invalide : {row['id']}")
        if key in fingerprints and fingerprints[key] != split:
            raise ValueError(f"Doublon normalisé entre partitions : {row['id']}")
        fingerprints[key] = split
        splits[split].append(row)
    for split, expected in EXPECTED_COUNTS.items():
        if len(splits[split]) != expected:
            raise ValueError(f"Effectif inattendu pour {split} : {len(splits[split])}")
    return splits["train"], splits["test"], digest


def main():
    train, test, digest = read_corpus()
    train_labels = [row["label"] for row in train]
    test_labels = [row["label"] for row in test]
    models = {"tfidf_nb": MultinomialNB(**NB), "tfidf_knn": KNeighborsClassifier(**KNN)}
    vectorizer = TfidfVectorizer(preprocessor=prepare_text, **TFIDF)
    with threadpool_limits(limits=1):
        train_vectors = vectorizer.fit_transform([row["text"] for row in train])
        for model in models.values():
            model.fit(train_vectors, train_labels)
        test_vectors = vectorizer.transform([row["text"] for row in test])
        predictions = {key: model.predict(test_vectors).tolist() for key, model in models.items()}

    metrics = {key: evaluate(test_labels, labels) for key, labels in predictions.items()}
    report = {"corpus_sha256": digest, "fit_split": "train", "evaluation_split": "test",
              "fit_rows": len(train), "evaluation_rows": len(test), "selection_split": "validation",
              "class_order": LABELS, "test_label_counts": dict(Counter(test_labels)),
              "versions": {"python": platform.python_version(), "scikit_learn": sklearn.__version__},
              "configuration": {"tfidf": TFIDF, "tfidf_nb": NB, "tfidf_knn": KNN},
              "empty_test_vectors": int((test_vectors.getnnz(axis=1) == 0).sum()), "results": metrics}
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "predictions_test.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "label_attendu", *models])
        writer.writerows((row["id"], row["label"], *(labels[i] for labels in predictions.values()))
                         for i, row in enumerate(test))
    (RESULTS / "classification_test.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                                      encoding="utf-8")
    for key, score in metrics.items():
        print(f"{key:<12} exactitude={score['accuracy']:.4%}  F1 macro={score['macro_f1']:.4%}")


if __name__ == "__main__":
    main()
