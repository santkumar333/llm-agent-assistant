# 🤖 LLM Agent Assistant

A tool-calling AI agent built on the **Claude API**. Ask it a question and it decides — on its own — when to reach for a **calculator**, the **current time**, or **Wikipedia**, runs those tools, and folds the results into a final answer. Exposed as both a **CLI** and a **FastAPI** service.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Anthropic](https://img.shields.io/badge/Claude_API-D97757?logo=anthropic&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Why this project

It demonstrates the core pattern behind modern AI agents — the **tool-use loop**:

```
user question
      │
      ▼
┌──────────────┐   wants a tool?   ┌───────────────┐
│  Claude call │ ───────yes──────▶ │  run the tool │
└──────┬───────┘                   └───────┬───────┘
       │ no (final answer)                 │ feed result back
       ▼                                   ▼
   answer to user  ◀───────────────  loop (max N steps)
```

The model isn't just generating text — it's **reasoning about which tool to call**, calling it, reading the result, and deciding what to do next. That loop (in `agent/core.py`) is the heart of every agent framework.

## 🧰 Built-in tools

| Tool | What it does | Why it matters |
|---|---|---|
| `calculator` | Safe arithmetic via an AST evaluator (no `eval`) | Stops the LLM from guessing math |
| `current_datetime` | UTC now, ISO format | Grounds time-sensitive answers |
| `wikipedia_search` | Public Wikipedia summary API (no key) | Grounds facts, reduces hallucination |

Adding a tool = one schema + one function in `agent/tools.py`.

## 🚀 Quickstart

```bash
git clone https://github.com/santkumar333/llm-agent-assistant.git
cd llm-agent-assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # paste your ANTHROPIC_API_KEY

# CLI
python cli.py "What is 23 * 19, and in one line, who created Python?"

# HTTP API
uvicorn app:app --reload
# POST http://127.0.0.1:8000/ask  {"message": "..."}   (docs at /docs)
```

## ✅ Tests

```bash
pytest
```

Covers the calculator (including that it **refuses to execute arbitrary code**), the datetime format, and unknown-tool handling.

## 🐳 Docker

```bash
docker build -t llm-agent-assistant .
docker run -p 8000:8000 --env-file .env llm-agent-assistant
```

## 🗺️ Roadmap

- [ ] Add a `web_search` tool (DuckDuckGo / Tavily)
- [ ] Stream tokens over the API (SSE)
- [ ] Conversation memory across turns
- [ ] Structured tracing / observability

## 📄 License

MIT — see [LICENSE](LICENSE).

---

> Built by [Sant Kumar](https://github.com/santkumar333). Issues and PRs welcome.
