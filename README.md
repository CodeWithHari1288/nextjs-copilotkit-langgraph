# Next.js + CopilotKit (frontend) × FastAPI + LangGraph (backend)

This is a minimal, working template where **Next.js** (App Router) uses **CopilotKit** to talk to a **Python FastAPI** service that runs a tiny **LangGraph**.

## Folders
- `nextjs-app/` — Next.js 14 app with CopilotKit UI and API routes that proxy to the Python backend.
- `python-backend/` — FastAPI server exposing `/copilot/info` and `/copilot` and calling Ollama by default.

---

## 1) Backend (Python)
```bash
cd python-backend
python -m venv venv && source venv/bin/activate  # on Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### Optional: Run Ollama locally
Pull a model once:
```bash
ollama run llama3.2
```

---

## 2) Frontend (Next.js)
```bash
cd ../nextjs-app
# optional: echo PY_BACKEND=http://127.0.0.1:8000 > .env.local
npm install
npm run dev
```

Open http://localhost:3000, send a message in the chat — it will go to `/api/copilot`, which proxies to the Python backend.

---

## Notes
- If you don't want to proxy, set `runtimeUrl="http://127.0.0.1:8000"` in `app/layout.tsx` and ensure CORS is allowed (it already is).
- Replace `call_ollama()` with your LLM provider if desired.
- Expand the LangGraph by adding nodes, conditional edges, and checkpointing as needed.
