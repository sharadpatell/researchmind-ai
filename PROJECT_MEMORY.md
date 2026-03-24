# ResearchMind AI — Project Memory

## Project
Agentic Research Intelligence Platform — multi-agent system that 
autonomously plans, retrieves from hybrid sources, cross-references 
and generates structured analytical reports.

## Stack
- LangGraph: agent orchestration (state machine, parallel execution)
- LangChain: tools, chains, memory (InMemoryChatMessageHistory)
- Ollama + qwen2.5:latest: local LLM via ipex-llm (Intel Arc GPU)
- mxbai-embed-large: local Ollama embeddings (no HuggingFace)
- ChromaDB: vector store (local, persisted)
- Tavily API: web search (free tier, 1000/month)
- FastAPI: REST API backend
- Streamlit: frontend UI
- Docker Compose: deployment

## Key Architecture Decisions
- OLLAMA_BASE_URL = http://127.0.0.1:11434 (not localhost — Windows DNS)
- Intel Arc GPU via ipex-llm ollama build (not standard ollama)
- Embedder: Ollama mxbai-embed-large (no HuggingFace downloads)
- Memory: LangChain InMemoryChatMessageHistory (session-based, window=3)
- Internal Docs Only mode skips planner (direct query to RAG)
- Parallel execution: websearch + RAG run simultaneously via LangGraph

## Search Modes
- Both: planner → parallel(websearch + RAG) → analyst → writer
- Web Only: planner → websearch → analyst → writer
- Internal Docs Only: direct query → RAG only → analyst → writer

## Endpoints
- GET  /api/v1/health
- POST /api/v1/research  {query, session_id, search_mode}
- POST /api/v1/ingest
- DELETE /api/v1/memory/{session_id}
- GET  /api/v1/sessions

## Startup (Local)
1. Run start-local.bat OR
2. Start ollama-serve.bat from ipex-llm folder
3. uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
4. streamlit run ui/streamlit_app.py

## Progress
- [x] Phase 1: Folder structure, config, requirements
- [x] Phase 2: All 5 agents + RAG pipeline
- [x] Phase 3: LangGraph orchestration — parallel + error handling
- [x] Phase 4: FastAPI — 5 endpoints
- [x] Phase 5: Streamlit UI — modes, upload, ingest, memory, history
- [x] Phase 6: Conversation memory — LangChain session-based
- [x] Phase 7: Docker + startup scripts

## Resume Line
"Built ResearchMind AI — a production-grade agentic research platform 
using LangGraph multi-agent orchestration, hybrid RAG (ChromaDB + 
Tavily), LangChain session memory, and Intel Arc GPU-accelerated local 
LLM inference — deployed via Docker Compose."