#!/usr/bin/env python3
"""Plan and execute local document tasks with three project tools."""

import argparse
import json
import re
import time
from urllib.error import URLError

from sklearn.naive_bayes import MultinomialNB

from comparer_baselines import LABELS, ROOT, load_rows
from ollama_rag import CORPUS, MODEL, chat
from recherche_tfidf import TfidfIndex


PROMPTS = ROOT / "prompts/agent_v2.json"
ROUTES = ("search", "summary", "classify", "both", "clarify", "out")
PLAN_SCHEMA = {"type": "object", "additionalProperties": False,
               "required": ["route", "query", "emotion", "text"], "properties": {
                   "route": {"type": "string", "enum": list(ROUTES)},
                   "query": {"type": "string"}, "emotion": {"type": "string", "enum": ["", *LABELS]},
                   "text": {"type": "string"},
               }}
FAILURES = (RuntimeError, ValueError, URLError, TimeoutError)


def validate_plan(plan, request):
    if not isinstance(plan, dict) or set(plan) != set(PLAN_SCHEMA["required"]):
        raise ValueError("Plan incomplet.")
    if not all(isinstance(value, str) for value in plan.values()):
        raise ValueError("Le plan doit contenir des champs textuels.")
    clean = {k: v.strip() for k, v in plan.items()}
    route, query, emotion, quote = (clean[field] for field in ("route", "query", "emotion", "text"))
    if route not in ROUTES or emotion not in ("", *LABELS):
        raise ValueError("Route ou filtre inconnu.")
    if route in ("classify", "both") and (not quote or quote.replace("’", "'") not in request.replace("’", "'")):
        raise ValueError("Le texte à classer ne correspond pas à un passage de la demande.")
    if route in ("search", "summary", "both") and not (query or emotion):
        clean["route"] = "clarify"
    return clean


class DocumentTools:
    def __init__(self, rows, model=MODEL, prompts=PROMPTS):
        self.index = TfidfIndex(rows)
        self.classifier = MultinomialNB(alpha=1.0).fit(self.index.vectors, [row["label"] for row in rows])
        self.model = model
        self.prompts = json.loads(prompts.read_text(encoding="utf-8"))

    def plan(self, request):
        planner_request, quote = request, None
        if self.prompts.get("mask_classification_quote"):
            match = re.search(r"«\s*([^»]+?)\s*»", request)
            if match and re.search(r"\b(?:classe|classifie|pr[ée]dis)\b|[ée]motion.{0,32}texte", request[:match.start()], re.I):
                quote = match[1]
                planner_request = request[:match.start()] + "[PASSAGE]" + request[match.end():]
        data, trace = chat(self.model, self.prompts["planner"], {"demande": planner_request}, PLAN_SCHEMA, 0)
        if trace["done_reason"] == "length":
            raise ValueError("Plan interrompu à la limite de génération.")
        if quote and isinstance(data, dict) and data.get("route") in ("classify", "both"):
            data["text"] = quote
        return validate_plan(data, request), trace

    def expand_query(self, query):
        if not self.prompts.get("expand_queries"):
            return query
        tokens = re.findall(r"\w+", query.lower())
        variants = [word[:-1] for word in tokens if len(word) >= 5 and word.endswith("s")
                    and word[:-1] in self.index.vectorizer.vocabulary_ and word[:-1] not in tokens]
        return " ".join((query, *dict.fromkeys(variants)))

    def search_documents(self, query, emotion=None, top_k=5):
        if not query and emotion in LABELS:
            # In filter-only mode the source order is explicit, with no similarity score.
            return [dict(id=row["id"], text=row["text"], label=row["label"], cosine=None)
                    for row in self.index.rows if row["label"] == emotion][:top_k]
        return self.index.search(query, emotion, limit=top_k)

    def predict_emotion(self, text):
        vector = self.index.vectorizer.transform([text])
        if vector.nnz == 0:
            return {"status": "insufficient", "label_predite": None}
        label = self.classifier.predict(vector)[0]
        return {"status": "classified", "label_predite": str(label)}

    @staticmethod
    def source_points(hits):
        return [{"id": hit["id"], "label_corpus": hit["label"], "excerpt": hit["text"]} for hit in hits]

    def summarize_documents(self, query, emotion, hits):
        refs = {f"D{i}": hit for i, hit in enumerate(hits, 1)}
        schema = {"type": "object", "additionalProperties": False, "required": ["refs"], "properties": {
            "refs": {"type": "array", "maxItems": 2, "items": {"type": "string", "enum": list(refs)}}}}
        documents = [{"ref": key, "text": hit["text"], "label_corpus": hit["label"]} for key, hit in refs.items()]
        data, trace = chat(self.model, self.prompts["selector"],
                           {"query": query, "emotion": emotion, "documents": documents}, schema, 0)
        refs_returned = data.get("refs") if isinstance(data, dict) and set(data) == {"refs"} else None
        if (trace["done_reason"] == "length" or not isinstance(refs_returned, list) or len(refs_returned) > 2
                or any(not isinstance(ref, str) or ref not in refs for ref in refs_returned)
                or len(refs_returned) != len(set(refs_returned))):
            raise ValueError("La sélection Ollama contient des références invalides.")
        return self.source_points([refs[ref] for ref in refs_returned]), trace


class DocumentAgent:
    def __init__(self, tools):
        self.tools = tools

    def run(self, request):
        start = time.perf_counter()
        events = [{"event": "agent_run", "request": request}]
        result = {"status": "insufficient", "prediction": None, "sources": [], "retrieved": [], "events": events}
        tool = "plan"
        arguments = {"request": request}
        try:
            plan, trace = self.tools.plan(request)
            route, query, emotion, quote = (plan[key] for key in ("route", "query", "emotion", "text"))
            events.append({"event": "plan", "result": plan, "ollama": trace})
            result["plan"] = plan
            if route in ("clarify", "out"):
                result["status"] = route
                result["message"] = ("Précisez le thème, le filtre émotionnel ou le texte à classer."
                                     if route == "clarify" else "Je peux explorer les textes du corpus et classer leur tonalité.")
            if route in ("classify", "both"):
                tool, arguments = "predict_emotion", {"text": quote}
                result["prediction"] = self.tools.predict_emotion(quote)
                events.append({"event": "tool_called", "tool": tool, "arguments": arguments,
                               "result": result["prediction"]})
                result["status"] = result["prediction"]["status"]
            if route in ("search", "summary", "both"):
                tool, arguments = "search_documents", {"query": self.tools.expand_query(query),
                                                       "emotion": emotion or None, "top_k": 5}
                hits = self.tools.search_documents(**arguments)
                result["retrieved"] = hits
                events.append({"event": "tool_called", "tool": tool, "arguments": arguments, "result": hits})
                result["status"] = "insufficient" if route != "both" else "partial"
                if hits and route == "search":
                    result.update(status="searched", sources=self.tools.source_points(hits))
                if hits and route in ("summary", "both"):
                    tool = "summarize_documents"
                    arguments = {"query": query, "emotion": emotion or None, "document_ids": [hit["id"] for hit in hits]}
                    points, trace = self.tools.summarize_documents(query, emotion or None, hits)
                    events.append({"event": "tool_called", "tool": tool, "arguments": arguments,
                                   "result": points, "ollama": trace})
                    if points:
                        status = "answered"
                        if route == "both":
                            status = "combined" if result["prediction"]["status"] == "classified" else "partial"
                        result.update(status=status, sources=points)
        except FAILURES as exc:
            events.append({"event": "tool_error", "tool": tool, "arguments": arguments, "error": str(exc)})
            result.update(status="tool_error", failed_tool=tool,
                          message="L’opération a échoué. Les documents déjà trouvés restent disponibles.")
        result["wall_seconds"] = round(time.perf_counter() - start, 3)
        events.append({"event": "final_response", "status": result["status"],
                       "source_ids": [point["id"] for point in result["sources"]]})
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="Demande en français")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--prompts", type=Path, default=PROMPTS)
    args = parser.parse_args()
    if not args.request.strip():
        parser.error("La demande est vide.")
    tools = DocumentTools(load_rows(CORPUS)["train"], args.model, args.prompts)
    print(json.dumps(DocumentAgent(tools).run(args.request), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
