from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from graph.research_graph import run_research
from rag.ingestor import ingest_documents
from rag.memory import clear_memory, list_sessions
import os

router = APIRouter()


class ResearchRequest(BaseModel):
    query: str
    session_id: str = "default"
    search_mode: str = "Both" 


class ResearchResponse(BaseModel):
    query: str
    session_id: str
    sub_questions: list[str]
    report: str
    error: str = ""


class IngestResponse(BaseModel):
    message: str
    status: str


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "ResearchMind AI"}


@router.post("/research", response_model=ResearchResponse)
def run_research_endpoint(request: ResearchRequest):
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    result = run_research(
        query=request.query,
        session_id=request.session_id,
        search_mode=request.search_mode
    )

    if result.get("error"):
        raise HTTPException(
            status_code=500,
            detail=result["error"]
        )

    return ResearchResponse(
        query=result["query"],
        session_id=result["session_id"],
        sub_questions=result["sub_questions"],
        report=result["report"]
    )


@router.post("/ingest", response_model=IngestResponse)
def ingest_endpoint():
    folder = "./data/sample_docs"
    if not os.path.exists(folder):
        raise HTTPException(status_code=404, detail="Folder not found")
    try:
        ingest_documents(folder)
        return IngestResponse(
            message="Documents ingested successfully",
            status="success"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@router.delete("/memory/{session_id}")
def clear_session_memory(session_id: str):
    clear_memory(session_id)
    return {"message": f"Memory cleared for session: {session_id}"}


@router.get("/sessions")
def get_sessions():
    return {"sessions": list_sessions()}