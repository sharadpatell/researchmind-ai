from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router

# ─────────────────────────────────────────
# APP INITIALIZATION
# ─────────────────────────────────────────

app = FastAPI(
    title="ResearchMind AI",
    description="Multi-agent research assistant powered by LangGraph and LangChain",
    version="1.0.0"
)

# ─────────────────────────────────────────
# CORS — allows Streamlit UI to talk to API
# ─────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# REGISTER ROUTES
# ─────────────────────────────────────────

app.include_router(router, prefix="/api/v1")


# ─────────────────────────────────────────
# ROOT
# ─────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "ResearchMind AI",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }




# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from api.routes import router
# import httpx
# import asyncio
# from config.settings import settings
# from config.logger import get_logger

# logger = get_logger("main")

# app = FastAPI(
#     title="ResearchMind AI",
#     description="Multi-agent research assistant",
#     version="1.0.0"
# )

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(router, prefix="/api/v1")

# @app.on_event("startup")
# async def warmup_llm():
#     logger.info("Warming up LLM on startup...")
#     await asyncio.sleep(2)
#     try:
#         async with httpx.AsyncClient(timeout=60) as client:
#             response = await client.post(
#                 f"{settings.OLLAMA_BASE_URL}/api/generate",
#                 json={
#                     "model": settings.OLLAMA_MODEL,
#                     "prompt": "hi",
#                     "stream": False
#                 }
#             )
#             if response.status_code == 200:
#                 logger.info("LLM warmup complete — model loaded in GPU")
#             else:
#                 logger.warning(f"LLM warmup returned: {response.status_code}")
#     except Exception as e:
#         logger.warning(f"LLM warmup failed: {e} — will load on first request")

# @app.get("/")
# def root():
#     return {
#         "service": "ResearchMind AI",
#         "version": "1.0.0",
#         "docs": "/docs",
#         "health": "/api/v1/health"
#     }