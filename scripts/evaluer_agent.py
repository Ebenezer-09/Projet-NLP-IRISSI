#!/usr/bin/env python3
"""Benchmark the local agent against direct retrieval and a fixed classifier."""

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path
from urllib.error import URLError

from agent_documents import DocumentAgent, DocumentTools, PROMPTS
from comparer_baselines import ROOT, load_rows
from evaluer_ollama_rag import write_report
from ollama_rag import CORPUS, MODEL, api


SCENARIOS = ROOT / "donnees/scenarios_agent.json"


class UnavailableSummary:
    """Fail only at the selector call, preserving the real planner and retrieval."""

    def __init__(self, tools):
        self.tools = tools

    def __getattr__(self, name):
        return getattr(self.tools, name)

    def summarize_documents(self, query, emotion, hits):
        raise URLError("Panne simulée du service de synthèse")


def baseline(tools, case):
    """Use the whole request as query and cite the first two hits for summaries."""
    start = time.perf_counter()
    route = case["operation"]
    result = {"status": "insufficient", "prediction": None, "sources": [], "retrieved": []}
    if route in ("classify", "both"):
        result["prediction"] = tools.predict_emotion(case["texte"])
        result["status"] = result["prediction"]["status"]
    if route != "classify":
        hits = tools.search_documents(case["demande"], case.get("emotion"))
        result["retrieved"] = hits
        if hits:
            status = {"search": "searched", "summary": "answered", "both": "combined"}[route]
            if route == "both" and result["prediction"]["status"] != "classified":
                status = "partial"
            result.update(status=status, sources=tools.source_points(hits if route == "search" else hits[:2]))
        elif route == "both":
            result["status"] = "partial"
    result["wall_seconds"] = round(time.perf_counter() - start, 3)
    return result


def assess(result, case, index):
    sources = result["sources"]
    returned = {row["id"] for row in result["retrieved"]}
    verified = [source["id"] in returned and source["id"] in index
                and source["excerpt"] == index[source["id"]]["text"]
                and source["label_corpus"] == index[source["id"]]["label"] for source in sources]
    status_ok = result["status"] == case["statut"]
    labels_ok = not case.get("emotion") or all(row["label_corpus"] == case["emotion"] for row in sources)
    prediction_ok = not case.get("prediction") or (result["prediction"] or {}).get("label_predite") == case["prediction"]
    approved = set(case.get("pertinents", []))
    ids = [row["id"] for row in sources]
    topical = (not approved or (bool(approved.intersection(ids[:3])) if case["operation"] == "search"
                               else bool(ids) and set(ids) <= approved))
    fallback_ok = not case.get("panne") or (bool(returned) and result.get("failed_tool") == "summarize_documents")
    success = status_ok and labels_ok and prediction_ok and topical and all(verified) and fallback_ok
    attempted = [event["tool"] for event in result.get("events", [])
                 if event["event"] == "tool_called" or (event["event"] == "tool_error" and event["tool"] != "plan")]
    return {"success": success, "status_ok": status_ok, "filter_ok": labels_ok, "prediction_ok": prediction_ok,
            "topic_ok": topical, "fallback_ok": fallback_ok, "citations": len(sources),
            "verified_citations": sum(verified), "attempted_tools": attempted,
            "tools_ok": attempted == case["outils"] if "events" in result else None}


def aggregate(rows, *, include_panne):
    comparable = [row for row in rows if include_panne or not row["scenario"].get("panne")]
    return {key: {
        "scenarios": len(comparable), "successes": sum(row[f"{key}_score"]["success"] for row in comparable),
        "median_seconds": statistics.median(row[key]["wall_seconds"] for row in comparable),
        "citations": sum(row[f"{key}_score"]["citations"] for row in comparable),
        "verified_citations": sum(row[f"{key}_score"]["verified_citations"] for row in comparable),
    } for key in ("agent", "baseline")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--prompts", type=Path, default=PROMPTS)
    parser.add_argument("--output", type=Path, default=ROOT / "resultats/agent_evaluation_v2.json")
    args = parser.parse_args()
    cases = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    info = next(row for row in api("/api/tags")["models"] if row["name"] == args.model)
    rows = load_rows(CORPUS)["train"]
    index = {row["id"]: row for row in rows}
    tools = DocumentTools(rows, args.model, args.prompts)
    normal, faulty = DocumentAgent(tools), DocumentAgent(UnavailableSummary(tools))
    report = {"model": args.model, "model_digest": info["digest"], "ollama_version": api("/api/version")["version"],
              "prompt_file": args.prompts.name, "prompt_sha256": hashlib.sha256(args.prompts.read_bytes()).hexdigest(),
              "scenarios_sha256": hashlib.sha256(SCENARIOS.read_bytes()).hexdigest(),
              "corpus_sha256": hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
              "status": "running", "scenarios": []}
    write_report(args.output, report)
    for case in cases:
        raw = baseline(tools, case)
        agent = (faulty if case.get("panne") else normal).run(case["demande"])
        agent_score, baseline_score = assess(agent, case, index), assess(raw, case, index)
        report["scenarios"].append({"scenario": case, "agent": agent, "baseline": raw,
                                    "agent_score": agent_score, "baseline_score": baseline_score})
        write_report(args.output, report)
        print(f"{case['id']}: agent={agent['status']} ({agent_score['success']}) "
              f"référence={raw['status']} ({baseline_score['success']})", flush=True)
    report["status"] = "complete"
    report["comparison_without_simulated_failure"] = aggregate(report["scenarios"], include_panne=False)
    report["agent_tool_choice_matches"] = sum(row["agent_score"]["tools_ok"] for row in report["scenarios"])
    write_report(args.output, report)


if __name__ == "__main__":
    main()
