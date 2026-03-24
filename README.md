# ResearchMind AI

> Production-grade multi-agent research platform powered by LangGraph, LangChain, and local LLM.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-1.1.3-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-red)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)

## What it does

ResearchMind AI acts like a junior research analyst. Give it a topic and it:

1. **Plans** — breaks your query into focused sub-questions
2. **Searches** — web (Tavily) + internal documents (ChromaDB) simultaneously
3. **Analyses** — cross-references both sources, removes noise
4. **Writes** — structured Markdown report with sources

## Architecture
```
User Query
    ↓
Planner Agent (LangGraph)
    ↓
┌─────────────────┐
│  Web Search     │  ← Tavily API (parallel)
│  RAG Retrieval  │  ← ChromaDB + mxbai embeddings
└─────────────────┘
    ↓
Analyst Agent → Writer Agent
    ↓
Structured Report
```

## Key Features

- **5 specialized agents** orchestrated via LangGraph state machine
- **Parallel execution** — web search and RAG run simultaneously
- **3 search modes** — Web Only / Internal Docs Only / Both
- **Smart PDF extraction** — statistical noise detection, works on any document
- **Session memory** — follow-up questions retain context
- **Local LLM** — runs fully offline, no API cost
- **Intel Arc GPU** acceleration via ipex-llm

## Tech Stack

| Component | Technology |
|---|---|
| Agent orchestration | LangGraph |
| LLM framework | LangChain |
| LLM inference | Ollama (qwen2.5) |
| Embeddings | mxbai-embed-large via Ollama |
| Vector store | ChromaDB |
| Web search | Tavily API |
| Memory | LangChain InMemoryChatMessageHistory |
| API | FastAPI |
| UI | Streamlit |
| Deployment | Docker Compose |

## Quick Start

### Prerequisites
- Python 3.11+
- Ollama installed with `qwen2.5:latest` and `mxbai-embed-large:latest`
- Tavily API key (free at tavily.com)

### Setup
```bash
git clone https://github.com/yourusername/researchmind-ai
cd researchmind-ai

python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

cp .env.example .env
# Add your TAVILY_API_KEY to .env
```

### Run

Terminal 1 — Start Ollama:
```bash
ollama serve
```

Terminal 2 — Start API:
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 3 — Start UI:
```bash
streamlit run ui/streamlit_app.py
```

Open http://localhost:8501

### Docker (optional)
```bash
docker-compose up --build
```

## Project Structure
```
researchmind-ai/
├── agents/          # 5 agent files (planner, websearch, rag, analyst, writer)
├── graph/           # LangGraph state machine
├── rag/             # Ingestor, retriever, embedder, memory
├── api/             # FastAPI backend
├── ui/              # Streamlit frontend
├── config/          # Settings and logger
└── data/            # Sample documents
```

## Usage

1. Upload PDF/TXT documents via sidebar
2. Click "Ingest to ChromaDB"
3. Select search mode (Web / Docs / Both)
4. Enter your research query
5. Download the generated report

## Demo

(https://www.linkedin.com/posts/sharad-patel-_generativeai-langchain-langgraph-ugcPost-7442091824321773569-Fyft?utm_source=share&utm_medium=member_desktop&rcm=ACoAACvA-AABVpO5kwCnDY9uhR6ryBsJfKofxKY)

## Author

**Sharad Patel** — Senior AI/GenAI Engineer
[LinkedIn](https://www.linkedin.com/in/sharad-patel-/) | [GitHub](https://github.com/sharadpatell)
