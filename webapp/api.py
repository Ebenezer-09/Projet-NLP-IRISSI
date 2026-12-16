"""Local API and static entry point for the React application."""

import json
import time
from functools import lru_cache
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from webapp.analytics import EventStore, database_path, seed_demo
from webapp.services import MODEL, ROOT, make_tools, run_agent


Emotion = Literal["colere", "degout", "joie", "neutre", "peur", "surprise", "tristesse"]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]
RESULTS = ROOT / "resultats"
FRONTEND = ROOT / "frontend/dist"
app = FastAPI(title="Smart Document Explorer")


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Search(Input):
    session: UUID
    query: Annotated[str, StringConstraints(strip_whitespace=True, max_length=240)] = ""
    emotion: Emotion | None = None
    limit: int = Field(default=5, ge=1, le=20)


class AgentRequest(Input):
    session: UUID
    request: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=700)]


class Classification(Input):
    text: Text


class Click(Input):
    session: UUID
    operation: UUID
    rank: int = Field(ge=1, le=20)


class Feedback(Input):
    session: UUID
    operation: UUID
    useful: bool


@lru_cache(maxsize=1)
def tools():
    return make_tools()


@lru_cache(maxsize=1)
def store():
    events = EventStore(database_path())
    events.initialize()
    return events


def record_linked(payload, linked_event, event, **fields):
    events = store()
    if not events.operation_exists(payload.session, payload.operation, linked_event):
        raise HTTPException(404, "Cette action est associée à une opération inconnue.")
    events.record(event, payload.session, payload.operation, **fields)
    return {"ok": True}


@app.get("/api/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.get("/api/example")
def example():
    return {"operation": None, "query": "bruit la nuit", "emotion": "peur",
            "hits": tools().search_documents("bruit la nuit", "peur", 3)}


@app.post("/api/search")
def search(payload: Search):
    if not (payload.query or payload.emotion):
        raise HTTPException(422, "Saisissez un thème ou choisissez une émotion.")
    engine, events = tools(), store()
    started = time.perf_counter()
    hits = engine.search_documents(payload.query, payload.emotion, payload.limit)
    operation = uuid4()
    events.record("search_submitted", payload.session, operation, duration_ms=round(1000 * (time.perf_counter() - started)))
    if payload.emotion:
        events.record("emotion_filter_used", payload.session, operation, emotion=payload.emotion)
    if not hits:
        events.record("no_results", payload.session, operation)
    return {"operation": operation, "query": payload.query, "emotion": payload.emotion, "hits": hits}


@app.post("/api/search/click")
def click(payload: Click):
    return record_linked(payload, "search_submitted", "result_clicked", rank=payload.rank)


@app.post("/api/classify")
def classify(payload: Classification):
    return tools().predict_emotion(payload.text)


@app.post("/api/agent")
def agent(payload: AgentRequest):
    result = run_agent(tools(), payload.request)
    operation, events = uuid4(), store()
    events.record("agent_run", payload.session, operation, status=result["status"],
                  duration_ms=round(1000 * result["wall_seconds"]))
    for index, step in enumerate(result["steps"]):
        events.record("tool_called", payload.session, operation, tool=step["tool"], status=step["status"], step=index)
    return {"operation": operation, **result}


@app.post("/api/agent/feedback")
def feedback(payload: Feedback):
    return record_linked(payload, "agent_run", "feedback_submitted", rating=int(payload.useful))


@app.get("/api/analytics/{origin}")
def analytics(origin: Literal["local", "demo"]):
    events = store()
    if origin == "demo" and not events.overview(origin)["searches"]:
        seed_demo(events)
    return events.overview(origin)


def read_report(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


@app.get("/api/experiments")
def experiments():
    baseline = read_report("baselines_validation.json")
    knn = read_report("similarite_knn_validation.json")
    clustering = read_report("clustering_train.json")
    agent_report = read_report("agent_evaluation_v2.json")
    variants = {
        "Classe majoritaire": baseline["results"]["majority"],
        "BoW + Naïve Bayes": baseline["results"]["bow_nb"],
        "TF-IDF + Naïve Bayes": baseline["results"]["tfidf_nb"],
        "TF-IDF + KNN · 15 voisins": knn["representations"]["tfidf"]["knn"]["15"],
    }
    return {
        "validation_rows": baseline["evaluation_rows"],
        "classification": [{"name": name, "f1": m["macro_f1"], "accuracy": m["accuracy"]} for name, m in variants.items()],
        "clustering": {"sample_rows": clustering["configuration"]["cluster_sample_rows"],
                       "best_silhouette": max(m["silhouette"] for group in clustering["comparisons"].values() for m in group.values())},
        "agent": agent_report["comparison_without_simulated_failure"],
    }


@app.get("/api/clustering-figure")
def clustering_figure():
    return FileResponse(RESULTS / "clustering_k7.png", media_type="image/png")


if FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="react")
