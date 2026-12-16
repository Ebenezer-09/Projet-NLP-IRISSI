#!/usr/bin/env python3
"""Compare the first emotion classification baselines on validation data."""

import argparse
import csv
import hashlib
import json
import platform
import unicodedata
from pathlib import Path

import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.naive_bayes import MultinomialNB


ROOT = Path(__file__).resolve().parents[1]
LABELS = ("colere", "degout", "joie", "neutre", "peur", "surprise", "tristesse")
TOKEN_PATTERN = r"(?u)\b\w+\b|[!?]+"


def prepare_text(text):
    text = unicodedata.normalize("NFC", text.lower()).replace("’", "'")
    return " ".join(text.split())


def load_rows(path):
    splits = {"train": [], "validation": []}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["split"] == "test":
                continue
            splits[row["split"]].append(row)
    return splits


def load_data(path):
    return {split: ([row["text"] for row in rows], [row["label"] for row in rows])
            for split, rows in load_rows(path).items()}


def evaluate(labels, predictions):
    precision, recall, f1, support = precision_recall_fscore_support(
        labels, predictions, labels=LABELS, average=None, zero_division=0,
    )
    return {
        "accuracy": accuracy_score(labels, predictions),
        "macro_f1": float(f1.mean()),
        "weighted_f1": float((f1 * support).sum() / support.sum()),
        "per_class": {label: {"precision": float(precision[i]), "recall": float(recall[i]),
                              "f1": float(f1[i]), "support": int(support[i])}
                      for i, label in enumerate(LABELS)},
        "confusion_matrix": confusion_matrix(labels, predictions, labels=LABELS).tolist(),
    }


def compare(path):
    splits = load_data(path)
    train_texts, train_labels = splits["train"]
    validation_texts, validation_labels = splits["validation"]
    majority = DummyClassifier(strategy="most_frequent").fit(train_texts, train_labels)
    results = {"majority": evaluate(validation_labels, majority.predict(validation_texts))}
    settings = dict(preprocessor=prepare_text, token_pattern=TOKEN_PATTERN, ngram_range=(1, 1), min_df=1)
    representations = {
        "bow_nb": CountVectorizer(**settings),
        "tfidf_nb": TfidfVectorizer(**settings, norm="l2", smooth_idf=True, sublinear_tf=False),
    }
    for name, vectorizer in representations.items():
        train_vectors = vectorizer.fit_transform(train_texts)
        classifier = MultinomialNB(alpha=1.0).fit(train_vectors, train_labels)
        validation_vectors = vectorizer.transform(validation_texts)
        results[name] = evaluate(validation_labels, classifier.predict(validation_vectors))
        results[name]["vocabulary_size"] = len(vectorizer.vocabulary_)
        results[name]["empty_validation_vectors"] = int((validation_vectors.getnnz(axis=1) == 0).sum())

    return {
        "corpus_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "versions": {"python": platform.python_version(), "scikit_learn": sklearn.__version__},
        "fit_split": "train", "fit_rows": len(train_labels),
        "evaluation_split": "validation", "evaluation_rows": len(validation_labels),
        "class_order": LABELS,
        "configuration": {"token_pattern": TOKEN_PATTERN, "ngram_range": [1, 1], "min_df": 1,
                          "alpha": 1.0, "tfidf_norm": "l2", "tfidf_smooth_idf": True},
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "donnees" / "french_emotion" / "corpus.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "resultats" / "baselines_validation.json")
    args = parser.parse_args()
    report = compare(args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, metrics in report["results"].items():
        print(f"{name:<12} accuracy={metrics['accuracy']:.4f}  macro-F1={metrics['macro_f1']:.4f}")


if __name__ == "__main__":
    main()
