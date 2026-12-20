#!/usr/bin/env python3
"""Measure the effect of French lemmatization on the validation set."""

import argparse
import hashlib
import json
import platform
import unicodedata
from pathlib import Path

import sklearn
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

from comparer_baselines import LABELS, ROOT, TOKEN_PATTERN, evaluate, load_data, prepare_text


MODEL = "fr_core_news_sm"
CONFIGURATION = {
    "token_pattern": TOKEN_PATTERN,
    "ngram_range": (1, 1),
    "min_df": 1,
    "norm": "l2",
    "smooth_idf": True,
    "sublinear_tf": False,
}


def spacy_representations(nlp, texts):
    """Keep the same spaCy token boundaries for the surface and lemma controls."""
    normalized = (unicodedata.normalize("NFC", text).replace("’", "'") for text in texts)
    surface_texts, lemma_texts = [], []
    for doc in nlp.pipe(normalized, batch_size=128):
        tokens = [token for token in doc if not token.is_space]
        surface_texts.append(" ".join(token.text for token in tokens))
        lemma_texts.append(" ".join(
            token.text if token.is_punct else (token.lemma_ or token.text)
            for token in tokens
        ))
    return {"spacy_surface": surface_texts, "spacy_lemmas": lemma_texts}


def compare(corpus):
    splits = load_data(corpus)
    train_texts, train_labels = splits["train"]
    validation_texts, validation_labels = splits["validation"]
    nlp = spacy.load(MODEL, exclude=["parser", "senter", "ner"])
    train_variants = {"baseline": train_texts, **spacy_representations(nlp, train_texts)}
    validation_variants = {"baseline": validation_texts, **spacy_representations(nlp, validation_texts)}

    results = {}
    for name, texts in train_variants.items():
        vectorizer = TfidfVectorizer(preprocessor=prepare_text, **CONFIGURATION)
        train_vectors = vectorizer.fit_transform(texts)
        model = MultinomialNB(alpha=1.0).fit(train_vectors, train_labels)
        validation_vectors = vectorizer.transform(validation_variants[name])
        results[name] = evaluate(validation_labels, model.predict(validation_vectors))
        results[name]["vocabulary_size"] = len(vectorizer.vocabulary_)
        results[name]["empty_validation_vectors"] = int((validation_vectors.getnnz(axis=1) == 0).sum())

    return {
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "fit_split": "train",
        "fit_rows": len(train_labels),
        "evaluation_split": "validation",
        "evaluation_rows": len(validation_labels),
        "class_order": LABELS,
        "configuration": {"tfidf": CONFIGURATION, "alpha": 1.0, "spacy_model": MODEL,
                          "spacy_components": nlp.pipe_names},
        "versions": {"python": platform.python_version(), "scikit_learn": sklearn.__version__,
                     "spacy": spacy.__version__, "spacy_model": nlp.meta["version"]},
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "donnees/french_emotion/corpus.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "resultats/lemmatisation_validation.json")
    args = parser.parse_args()
    report = compare(args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, metrics in report["results"].items():
        print(f"{name:<14} F1 macro={metrics['macro_f1']:.4%} "
              f"exactitude={metrics['accuracy']:.4%} vocabulaire={metrics['vocabulary_size']}")


if __name__ == "__main__":
    main()
