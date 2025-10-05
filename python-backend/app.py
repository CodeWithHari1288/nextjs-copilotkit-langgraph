from __future__ import annotations
from typing import List, Dict, Any, Optional, Literal, TypedDict
import os
import requests
from fastapi import FastAPI, Body
from fastapi.middleware.cors import CORSMiddleware

# ---------- LLM (Ollama) ----------
OLLAMA_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL = "llama3.2"

def call_ollama(prompt: str) -> str:
    try:
        r = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=60,
        )
        r.raise_for_status()
        data = r.json()
        return (data.get("response") or "").strip() or "(empty response)"
    except Exception:
        return f"(Ollama not reachable) Echo: {prompt}"

# ---------- LangGraph ----------
from langgraph.graph import StateGraph, END
from typing_extensions import Annotated
import operator

class ChatState(TypedDict, total=False):
    # Annotated with operator.add so multiple nodes can append messages safely
    messages: Annotated[List[Dict[str, Any]], operator.add]

def node_reply(state: ChatState) -> ChatState:
    # state is an AddableValuesDict (dict-like)
    msgs = state.get("messages", [])
    user_text = ""
    for m in reversed(msgs):
        if m.get("role") == "user":
            user_text = str(m.get("content") or "")
            break

    reply = call_ollama(user_text if user_text else "Say hello briefly.")
    # Return a dict updating the additive field
    return {"messages": msgs + [{"role": "assistant", "content": reply}]}

graph = StateGraph(ChatState)
graph.add_node("reply", node_reply)
graph.set_entry_point("reply")
graph.add_edge("reply", END)
app_graph = graph.compile()

# ---------- CopilotKit helpers ----------
def normalize_messages(raw: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for m in raw:
        role = m.get("role", "user")
        content = m.get("content", "")
        if isinstance(content, list):
            parts = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    parts.append(str(part.get("text", "")))
                else:
                    parts.append(str(part))
            content = "\n".join([p for p in parts if p])
        elif not isinstance(content, str):
            content = str(content)
        out.append({"role": role, "content": content})
    return out

def copilot_response(message_text: str, suggestions: Optional[List[str]] = None) -> Dict[str, Any]:
    resp = {
        "message": {
            "role": "assistant",
            "content": [{"type": "text", "text": message_text}],
        }
    }
    if suggestions:
        resp["suggestions"] = suggestions
        resp["message"]["metadata"] = {"suggestions": suggestions}
    return resp

# ---------- FastAPI ----------
app = FastAPI(title="CopilotKit x LangGraph Bridge", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

@app.get("/copilot/info")
def copilot_info():
    return {
        "name": "LangGraph Chat Runtime",
        "version": "1.1.0",
        "description": "Minimal bridge that runs a LangGraph to answer chat messages via Ollama.",
        "vendor": "yours",
        "capabilities": {"chat": True, "actions": []},
    }

@app.post("/copilot")
def copilot_chat(payload: Dict[str, Any] = Body(...)):
    raw_messages = payload.get("messages") or payload.get("chat") or []
    messages = normalize_messages(raw_messages)

    # invoke expects a dict matching ChatState
    final_state: ChatState = app_graph.invoke({"messages": messages})

    # find last assistant
    last_assistant = ""
    for m in reversed(final_state.get("messages", [])):
        if m.get("role") == "assistant":
            last_assistant = m.get("content", "")
            break

    suggestions = ["Summarize our chat", "List action items", "Explain step-by-step"]
    print("Returning back resposnse")
    return copilot_response(last_assistant, suggestions=suggestions)
