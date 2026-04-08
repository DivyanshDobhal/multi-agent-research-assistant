# Multi-Agent Research Assistant

A production-style starter for a multi-agent AI research system with a browser frontend, FastAPI backend, LangGraph orchestration, and a retrieval layer prepared for FAISS-based RAG.

## Architecture

```text
Frontend
   |
   v
FastAPI API
   |
   v
LangGraph Orchestrator
   |
   +--> Research Agent
   +--> Analyst Agent
   +--> Writer Agent
   +--> Reviewer Agent
   +--> Fact-Check Agent
   |
   +--> Memory Layer
         |
         +--> Document Store
         +--> Vector Store
```

## Project structure

```text
multi-agent-research-assistant/
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── prompts.py
│   ├── schemas.py
│   ├── state.py
│   ├── routes/
│   ├── agents/
│   ├── orchestrator/
│   ├── memory/
│   ├── llm/
│   └── utils/
├── frontend/
│   ├── index.html
│   └── app.js
├── data/
├── requirements.txt
├── .env.example
└── README.md
```

## Features

- FastAPI endpoint for query execution
- LangGraph workflow with shared state
- Five specialized agents
- Retrieval-ready memory layer with document and vector store abstractions
- Browser frontend served by FastAPI with query input and report rendering
- Deterministic mock fallback when no OpenAI key is configured

## Setup

```bash
cd multi-agent-research-assistant
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run backend

```bash
uvicorn backend.main:app --reload
```

## Open the app

After starting the backend, open `http://127.0.0.1:8000` in your browser.

## API example

`POST /query`

```json
{
  "query": "Impact of AI on jobs in India",
  "mode": "detailed"
}
```

## Notes

- The current retrieval implementation is a lightweight local scaffold so the project is easy to demo and extend.
- The `data/research_papers/` folder now includes a richer local research-style dataset for more detailed retrieval and report generation.
- Replace the simple vector scoring with FAISS embeddings for production retrieval.
- Add SerpAPI, Tavily, news APIs, or PDF loaders to the research agent for live evidence gathering.
- Add persistent logs or a database layer when you are ready to track usage and outputs.
