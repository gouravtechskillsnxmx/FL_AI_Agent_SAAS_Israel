# AI Agent — SaaS App Website & AI-Feature Detector (Python 3.11)

This repo implements a lightweight **AI Agent** that takes the name of a SaaS application and returns:
1) The application's **official website URL**, and  
2) A boolean **uses_ai** indicating whether the app incorporates AI features.

It’s designed to evaluate **one single prompt** under two modes:
- **No-Tool mode**: The model answers with only its prior knowledge.
- **Tool (Search) mode**: The same prompt gets **search context** (top web results) as input.

You can try at least **two prompt versions** (`v1`, `v2`) and compare results on a curated dataset (≥15 apps).

---

## ✨ Highlights
- **Python 3.11**, no LangChain/LangGraph.
- **OpenAI** as default LLM (easily swappable).
- **Tavily** for web search context (optional but recommended).
- **Single prompt** templated with optional `web_context` — same prompt for both modes.
- **Two prompt versions** to compare prompt engineering choices.
- **Reproducible evaluation** across modes & prompts; results saved to CSV.
- **FastAPI** microservice + CLI.
- **Dockerfile** + **Render** deployment steps.

---

## 🧩 Project Layout

```
ai-agent-saas-discovery/
├─ app.py                     # FastAPI service
├─ cli.py                     # Simple CLI for one-off queries
├─ run_eval.py                # Runs evaluation over the dataset (prompts × modes)
├─ requirements.txt
├─ README.md
├─ .env.example
├─ Dockerfile
├─ render.yaml                # (Optional) convenience blueprint for Render
├─ LICENSE
├─ agent/
│  ├─ agent.py                # Core agent wiring (LLM + optional search)
│  ├─ llm.py                  # LLM provider abstraction (OpenAI default)
│  ├─ prompts.py              # Prompt V1 and V2
│  ├─ search.py               # Tavily search (pluggable interface)
│  └─ utils.py                # Helpers (JSON parsing, domain normalization, metrics)
├─ data/
│  ├─ apps_ground_truth.csv   # Evaluation dataset w/ accepted domains + AI labels
│  └─ notes.md                # Methodology notes
├─ results/
│  └─ sample_results.csv      # Empty template (fill by running run_eval.py)
└─ analysis/
   └─ analysis_template.md    # Guide + template to write up your results
```

---

## 🔧 Prerequisites

- Python **3.11**
- An LLM API key (default: **OpenAI**)
- Optional: A search API key (**Tavily**) for Tool mode

Create a `.env` file (see `.env.example`):

```
OPENAI_API_KEY=sk-...
# Optional
TAVILY_API_KEY=tvly-...
```

> You can also set these as environment variables in your shell/hosting provider.

---

## 🚀 Quickstart (Local)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# CLI (no-tool)
python cli.py "Zoom" --mode no_tool --prompt v1

# CLI (with search tool)
python cli.py "Zoom" --mode tool --prompt v1

# FastAPI
uvicorn app:app --host 0.0.0.0 --port 8000
# Then POST to /analyze: {"app_name":"Zoom","mode":"tool","prompt":"v1"}
```

Example `curl`:
```bash
curl -X POST http://localhost:8000/analyze   -H "Content-Type: application/json"   -d '{"app_name":"Zoom","mode":"tool","prompt":"v1"}'
```

---

## 🧪 Evaluation

Run both prompts in both modes on the dataset and save results:

```bash
python run_eval.py --model gpt-4o-mini --prompts v1 v2 --modes no_tool tool   --output results/run_<module 'datetime' from '/usr/local/lib/python3.11/datetime.py'>.csv
```

This will also print aggregated metrics (domain accuracy, AI accuracy, combined success).  
Results are appended to your `--output` CSV; you can run multiple times.

---

## 📊 Metrics

- **Domain accuracy**: whether the predicted domain’s **registered domain** matches any in the accepted list for that app.
- **AI accuracy**: correct boolean vs ground truth.
- **Combined success**: both correct.

Implementation detail: we use **tldextract** to canonicalize domains.

---

## 🧠 Prompt Versions

- **V1 — Precise JSON, no chain-of-thought**
- **V2 — Evidence-first, constrained JSON**

Both versions enforce a strict JSON schema from the model:
```json
{
  "official_website": "https://example.com",
  "uses_ai": true,
  "evidence": "Short justification (1–2 sentences)",
  "confidence": 0.0
}
```

> The agent never asks the model to reveal chain-of-thought. It only returns the final JSON.

---

## 🔌 Search Tool

Tool mode injects a compact **web context** (URL, title, snippet) from **Tavily**.  
The prompt is **identical** across modes; `web_context` is just empty in no-tool mode.

You can switch providers by modifying `agent/search.py` (interface is a small function).

---

## ☁️ Deploy

### Render (recommended quick hosting)
1. Push this repo to GitHub.
2. Create a **Web Service** on Render and connect the repo.
3. Environment:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - Add env vars: `OPENAI_API_KEY`, optionally `TAVILY_API_KEY`.
4. Hit the `/health` endpoint to verify.

### Docker
```bash
docker build -t ai-agent-saas .
docker run -e OPENAI_API_KEY=$OPENAI_API_KEY -e TAVILY_API_KEY=$TAVILY_API_KEY -p 8000:8000 ai-agent-saas
```

---

## 📁 Deliverables

- **Python code**: see `/agent`, `app.py`, `cli.py`, `run_eval.py`
- **CSV comparison**: generate with `run_eval.py`; see `/results/sample_results.csv` template
- **Evaluation dataset**: `/data/apps_ground_truth.csv`
- **Results & analysis**: fill in `/results/*.csv` and `/analysis/analysis_template.md` after running
- **Key takeaways**: document in analysis template

---

## 📜 License
MIT — see `LICENSE`.

---

## 🙋 FAQ

**Q: Does it work without a search key?**  
A: Yes. Use `--mode no_tool` to compare how the model does on prior knowledge alone.

**Q: Can I use another LLM (Anthropic, Gemini)?**  
A: Yes. Edit `agent/llm.py` to plug in a different client. The agent is provider-agnostic.
