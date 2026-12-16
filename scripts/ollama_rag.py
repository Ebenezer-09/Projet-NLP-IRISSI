#!/usr/bin/env python3
"""Run the local, source-grounded assistant against Ollama."""

import argparse
import json
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from comparer_baselines import LABELS, ROOT, load_rows
from recherche_tfidf import TfidfIndex


OLLAMA = "http://127.0.0.1:11434"
MODEL = "qwen2.5:7b-instruct-q4_K_M"
PROMPT_FILE = ROOT / "prompts/ollama_rag_v1.json"
CORPUS = ROOT / "donnees/french_emotion/corpus.csv"


def api(path, payload=None):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(OLLAMA + path, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=360) as response:
            return json.load(response)
    except HTTPError as exc:
        message = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama HTTP {exc.code}: {message}") from exc


def load_prompts():
    return json.loads(PROMPT_FILE.read_text(encoding="utf-8"))


def chat(model, system_prompt, input_data, schema, temperature):
    start = time.perf_counter()
    response = api("/api/chat", {
        "model": model, "stream": False, "keep_alive": "15m", "format": schema,
        "messages": [{"role": "system", "content": system_prompt},
                     {"role": "user", "content": json.dumps(input_data, ensure_ascii=False)}],
        "options": {"temperature": temperature, "seed": 42, "num_ctx": 2048, "num_predict": 256},
    })
    raw = response["message"]["content"]
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = None
    return data, {
        "raw": raw, "wall_seconds": round(time.perf_counter() - start, 3),
        "done_reason": response.get("done_reason"),
        "prompt_tokens": response.get("prompt_eval_count"), "generated_tokens": response.get("eval_count"),
        "load_seconds": response.get("load_duration", 0) / 1e9,
    }


def point_schema(references):
    return {
        "type": "object", "additionalProperties": False, "required": ["status", "points"],
        "properties": {
            "status": {"type": "string", "enum": ["answered", "insufficient"]},
            "points": {"type": "array", "maxItems": 2, "items": {
                "type": "object", "additionalProperties": False, "required": ["ref", "excerpt", "observation"],
                "properties": {"ref": {"type": "string", "enum": list(references)},
                               "excerpt": {"type": "string"}, "observation": {"type": "string"}},
            }},
        },
    }


def validate_points(data, references):
    if not isinstance(data, dict) or set(data) != {"status", "points"} or not isinstance(data["points"], list):
        raise ValueError("La réponse ne correspond pas au schéma attendu.")
    if data["status"] == "insufficient" and not data["points"]:
        return []
    if data["status"] != "answered" or not 1 <= len(data["points"]) <= 2:
        raise ValueError("Statut et nombre de points incompatibles.")

    points = []
    for point in data["points"]:
        if not isinstance(point, dict) or set(point) != {"ref", "excerpt", "observation"}:
            raise ValueError("Point mal formé.")
        if not all(isinstance(value, str) and value.strip() for value in point.values()):
            raise ValueError("Point vide ou de type inattendu.")
        source = references.get(point["ref"])
        excerpt = point["excerpt"].strip()
        if source is None or len(excerpt) < 12 or excerpt not in source["text"]:
            raise ValueError("Référence absente ou extrait non reproduit à l’identique.")
        points.append({"id": source["id"], "label_corpus": source["label"], "excerpt": excerpt,
                       "observation": point["observation"].strip()})
    return points


def answer(index, query, emotion, model, prompt, temperature=0, search_query=None):
    start = time.perf_counter()
    retrieval_query = search_query or query
    hits = index.search(retrieval_query, emotion)
    if not hits:
        return {"status": "insufficient", "reason": "no_retrieved_documents", "points": [],
                "search_query": retrieval_query, "retrieved": [], "wall_seconds": round(time.perf_counter() - start, 3)}
    references = {f"D{i}": hit for i, hit in enumerate(hits, start=1)}
    documents = [{"ref": ref, "text": hit["text"], "label_corpus": hit["label"]}
                 for ref, hit in references.items()]
    data, trace = chat(model, prompt, {"query": query, "emotion_filter": emotion, "documents": documents},
                       point_schema(references), temperature)
    try:
        points = validate_points(data, references)
        if trace["done_reason"] == "length":
            raise ValueError("Réponse interrompue à la limite de génération.")
        status = "answered" if points else "insufficient"
        reason = "verified_reference_and_excerpt" if points else "model_abstained"
    except ValueError as exc:
        points, status, reason = [], "invalid_output", str(exc)
    return {"status": status, "reason": reason, "points": points, "search_query": retrieval_query,
            "retrieved": hits, "ollama": trace,
            "wall_seconds": round(time.perf_counter() - start, 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="Sujet à explorer")
    parser.add_argument("--mots-cles", help="Formulation alternative pour la recherche TF-IDF")
    parser.add_argument("--emotion", choices=LABELS)
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()
    if not args.query.strip():
        parser.error("Le sujet est vide.")
    index = TfidfIndex(load_rows(CORPUS)["train"])
    result = answer(index, args.query, args.emotion, args.model, load_prompts()["rag"],
                    search_query=args.mots_cles)
    result.pop("ollama", None)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
