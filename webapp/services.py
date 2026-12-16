"""Bridge the web interface to the existing document tools."""

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from agent_documents import DocumentAgent, DocumentTools, PROMPTS
from comparer_baselines import load_rows
from ollama_rag import CORPUS, MODEL


def make_tools():
    return DocumentTools(load_rows(CORPUS)["train"], MODEL)


def run_agent(tools, request):
    result = DocumentAgent(tools).run(request)
    steps = [{"tool": event["tool"], "status": "error" if event["event"] == "tool_error" else "ok"}
             for event in result["events"] if event["event"] in ("tool_called", "tool_error")]
    return {key: result[key] for key in ("status", "prediction", "sources", "retrieved", "wall_seconds")} | {"steps": steps}
