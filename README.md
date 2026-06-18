# Multi‑Agent Research & Decision Assistant

This repository implements a **local** multi‑agent workflow for enterprise decision‑making. The system orchestrates specialised agents (Research, Audience, Analysis, Recommendation) via a Supervisor that dynamically routes tasks. All LLM calls are performed through **OpenRouter**.

## Quick‑Start Guide

1. **Clone the repository**
   ```bash
   git clone <repo‑url>
   cd project-3
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your OpenRouter API key**
   ```bash
   setx OPENROUTER_API_KEY <your‑key>   # Windows
   export OPENROUTER_API_KEY=<your‑key> # macOS / Linux
   ```

5. **Run the FastAPI server**
   ```bash
   uvicorn api.main:app --host 0.0.0.0 --port 8000
   ```
   The API exposes a single endpoint `POST /run` that accepts a JSON payload:
   ```json
   { "prompt": "Your business question" }
   ```

6. **Run the workflow locally (CLI)**
   ```bash
   python run_workflow.py "Assess market for a new smartwatch"
   ```
   The script prints the final state dictionary, including the `recommendation_output`.

7. **Run the Streamlit profiler UI** (optional, for debugging)
   ```bash
   streamlit run profiler/app.py
   ```

## Development

* **Run the test suite**
  ```bash
  pytest -q
  ```
* **Continuous Integration** – GitHub Actions automatically run the tests on each push (see `.github/workflows/ci.yml`).

## Project Structure

```
project-3/
├─ agents/                 # Agent implementations (research, audience, …)
├─ supervisor/             # Planning and routing logic
├─ state/                  # SQLite persistence utilities
├─ workflow.py             # Orchestrates the full graph
├─ api/                    # FastAPI entry point
├─ tests/                  # Pytest suite
├─ evaluation/             # Deterministic test cases & validator
├─ profiler/               # Streamlet UI for telemetry
├─ openrouter_client.py    # Thin wrapper around OpenRouter API
├─ requirements.txt        # Runtime dependencies
└─ README.md               # This file
```

## Evaluation Suite

The `evaluation/` directory contains a set of deterministic YAML test cases (`test_cases.yaml`) and a validator script (`validator.py`). These can be used to verify that the workflow produces the expected output keys for a given prompt.

## Release

To create a new release tag, run the helper script:
```bash
./release.sh v1.0.0
```

## Demo

A short demonstration video (`demo.mp4`) is included in the repository to showcase the end‑to‑end flow.

---

*Prepared by Cline – Software Engineer – 2026‑06‑17*
