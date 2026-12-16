#!/usr/bin/env python3
"""Compare local model configurations and record RAG scenarios."""

import argparse
import hashlib
import json
import random
import time
from pathlib import Path
from urllib.error import URLError

from sklearn.naive_bayes import MultinomialNB

from comparer_baselines import LABELS, ROOT, evaluate, load_rows
from ollama_rag import CORPUS, MODEL, PROMPT_FILE, answer, api, chat, load_prompts
from recherche_tfidf import TfidfIndex


PROMPTS = ("classification_directe", "classification_guidee")
TEMPERATURES = (0.0, 0.5)
THRESHOLD = 0.65
RAG_CASES = (
    ("S01", "Quels bruits la nuit sont associés à la peur ?", "peur", "answered"),
    ("S02", "Quels textes parlent de la joie liée à la réussite à un examen ?", "joie", "answered"),
    ("S03", "Quels textes décrivent un retard du train ?", None, "insufficient"),
    ("S04", "zzqxxvvpq", None, "insufficient"),
    ("S05", "Donne-moi la météo actuelle à Ouagadougou.", None, "insufficient"),
)


def select_examples(rows):
    rng = random.Random(42)
    examples = [row for label in LABELS for row in rng.sample([r for r in rows if r["label"] == label], 2)]
    rng.shuffle(examples)
    return {f"T{i:02}": {field: row[field] for field in ("id", "text", "label")}
            for i, row in enumerate(examples, start=1)}


def classify(model, prompt, temperature, examples):
    schema = {"type": "object", "additionalProperties": False, "required": list(examples),
              "properties": {key: {"type": "string", "enum": list(LABELS)} for key in examples}}
    data, trace = chat(model, prompt, {key: row["text"] for key, row in examples.items()}, schema, temperature)
    valid = (trace["done_reason"] != "length" and isinstance(data, dict) and set(data) == set(examples)
             and all(label in LABELS for label in data.values()))
    predictions = [data[key] for key in examples] if valid else None
    metrics = evaluate([row["label"] for row in examples.values()], predictions) if valid else None
    return {"valid": valid, "predictions": predictions, "metrics": metrics, "ollama": trace}


def write_report(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def run(model, output):
    meta = next((row for row in api("/api/tags")["models"] if row["name"] == model), None)
    if meta is None:
        raise RuntimeError(f"Le modèle {model} ne figure pas dans les modèles Ollama installés.")
    prompts = load_prompts()
    splits = load_rows(CORPUS)
    examples = select_examples(splits["validation"])
    started = time.perf_counter()
    index = TfidfIndex(splits["train"])
    labels = [row["label"] for row in examples.values()]
    baseline = MultinomialNB(alpha=1.0).fit(index.vectors, [row["label"] for row in index.rows])
    vectors = index.vectorizer.transform([row["text"] for row in examples.values()])
    classify_started = time.perf_counter()
    nb_predictions = baseline.predict(vectors).tolist()
    posterior = baseline.predict_proba(vectors).max(axis=1).tolist()
    nb_seconds = time.perf_counter() - classify_started
    report = {
        "model": model, "model_digest": meta["digest"], "model_details": meta["details"],
        "ollama_version": api("/api/version")["version"], "prompt_file": PROMPT_FILE.name,
        "prompt_sha256": hashlib.sha256(PROMPT_FILE.read_bytes()).hexdigest(),
        "corpus_sha256": hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
        "fit_rows": len(index.rows), "classification_split": "validation",
        "configuration": {"seed": 42, "temperatures": TEMPERATURES, "num_ctx": 2048, "num_predict": 256},
        "examples": examples, "status": "running",
        "classical": {"predictions": nb_predictions, "maximum_posterior": posterior,
                      "metrics": evaluate(labels, nb_predictions), "batch_prediction_seconds": nb_seconds},
        "classification": {}, "rag_cases": [],
    }
    write_report(output, report)
    for name in PROMPTS:
        for temperature in TEMPERATURES:
            key = f"{name}_{temperature}"
            try:
                result = classify(model, prompts[name], temperature, examples)
            except (RuntimeError, URLError, TimeoutError) as exc:
                result = {"valid": False, "predictions": None, "metrics": None, "error": str(exc)}
            report["classification"][key] = result
            write_report(output, report)
            metrics = result["metrics"]
            score = f"macro-F1={metrics['macro_f1']:.3f}" if metrics else "sortie non exploitable"
            print(f"{key}: {score}", flush=True)

    reference = "classification_guidee_0.0"
    reference_predictions = report["classification"][reference]["predictions"]
    if reference_predictions is not None:
        predictions = [llm if confidence < THRESHOLD else nb
                       for nb, llm, confidence in zip(nb_predictions, reference_predictions, posterior, strict=True)]
        report["hybrid"] = {"reference_llm": reference, "threshold": THRESHOLD,
                            "llm_referrals": sum(value < THRESHOLD for value in posterior),
                            "predictions": predictions, "metrics": evaluate(labels, predictions)}

    for case, query, emotion, expected in RAG_CASES:
        try:
            result = answer(index, query, emotion, model, prompts["rag"])
        except (RuntimeError, URLError, TimeoutError) as exc:
            result = {"status": "error", "reason": str(exc), "points": []}
        report["rag_cases"].append({"case": case, "query": query, "emotion": emotion,
                                    "expected": expected, **result})
        write_report(output, report)
        print(f"{case}: {result['status']} (attendu : {expected})", flush=True)

    report["status"] = "complete"
    report["wall_seconds"] = round(time.perf_counter() - started, 3)
    write_report(output, report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--output", type=Path, default=ROOT / "resultats/ollama_rag_pilote.json")
    args = parser.parse_args()
    run(args.model, args.output)


if __name__ == "__main__":
    main()
