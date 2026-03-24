# from typing import TypedDict
# from langgraph.graph import StateGraph, END
# from agents.planner_agent import run_planner
# from agents.websearch_agent import run_websearch
# from agents.rag_agent import run_rag
# from agents.analyst_agent import run_analyst
# from agents.writer_agent import run_writer
# from config.logger import get_logger
# import time
# import gc

# logger = get_logger("graph")


# class ResearchState(TypedDict):
#     query: str
#     sub_questions: list[str]
#     web_results: list[dict]
#     rag_results: list[dict]
#     analysis: str
#     report: str
#     error: str


# def log_time(node_name: str, start: float):
#     elapsed = time.time() - start
#     logger.info(f"[{node_name}] completed in {elapsed:.2f}s")
#     return elapsed


# def planner_node(state: ResearchState) -> dict:
#     logger.info("Planner node started")
#     start = time.time()
#     try:
#         sub_questions = run_planner(state["query"])
#         log_time("Planner", start)
#         return {"sub_questions": sub_questions}
#     except Exception as e:
#         log_time("Planner", start)
#         logger.error(f"Planner node error: {e}")
#         return {"error": f"Planner failed: {str(e)}"}


# def websearch_node(state: ResearchState) -> dict:
#     logger.info("Websearch node started")
#     start = time.time()
#     try:
#         results = run_websearch(state["sub_questions"])
#         log_time("Web search", start)
#         return {"web_results": results}
#     except Exception as e:
#         log_time("Web search", start)
#         logger.error(f"Websearch node error: {e}")
#         return {"error": f"Web search failed: {str(e)}"}


# def rag_node(state: ResearchState) -> dict:
#     logger.info("RAG node started")
#     start = time.time()
#     try:
#         results = run_rag(state["sub_questions"])
#         log_time("RAG", start)
#         return {"rag_results": results}
#     except Exception as e:
#         log_time("RAG", start)
#         logger.error(f"RAG node error: {e}")
#         return {"error": f"RAG failed: {str(e)}"}


# def analyst_node(state: ResearchState) -> dict:
#     logger.info("Analyst node started")
#     start = time.time()
#     try:
#         analysis = run_analyst(
#             query=state["query"],
#             web_results=state.get("web_results", []),
#             rag_results=state.get("rag_results", [])
#         )
#         log_time("Analyst", start)
#         return {"analysis": analysis}
#     except Exception as e:
#         log_time("Analyst", start)
#         logger.error(f"Analyst node error: {e}")
#         return {"error": f"Analyst failed: {str(e)}"}


# def writer_node(state: ResearchState) -> dict:
#     logger.info("Writer node started")
#     start = time.time()
#     try:
#         report = run_writer(
#             query=state["query"],
#             analysis=state["analysis"]
#         )
#         log_time("Writer", start)
#         return {"report": report}
#     except Exception as e:
#         log_time("Writer", start)
#         logger.error(f"Writer node error: {e}")
#         return {"error": f"Writer failed: {str(e)}"}


# def should_continue(state: ResearchState) -> str:
#     if state.get("error"):
#         logger.error(f"Pipeline error detected: {state['error']}")
#         return "end"
#     return "continue"


# def build_research_graph():
#     graph = StateGraph(ResearchState)

#     graph.add_node("planner", planner_node)
#     graph.add_node("websearch", websearch_node)
#     graph.add_node("rag", rag_node)
#     graph.add_node("analyst", analyst_node)
#     graph.add_node("writer", writer_node)

#     graph.set_entry_point("planner")

#     graph.add_conditional_edges(
#         "planner",
#         should_continue,
#         {"continue": "websearch", "end": END}
#     )

#     graph.add_edge("planner", "rag")
#     graph.add_edge("websearch", "analyst")
#     graph.add_edge("rag", "analyst")

#     graph.add_conditional_edges(
#         "analyst",
#         should_continue,
#         {"continue": "writer", "end": END}
#     )

#     graph.add_edge("writer", END)

#     return graph.compile()


# def run_research(query: str) -> dict:
#     app = build_research_graph()

#     initial_state: ResearchState = {
#         "query": query,
#         "sub_questions": [],
#         "web_results": [],
#         "rag_results": [],
#         "analysis": "",
#         "report": "",
#         "error": ""
#     }

#     total_start = time.time()
#     logger.info("=" * 50)
#     logger.info(f"New research request: {query}")
#     logger.info("=" * 50)

#     final_state = app.invoke(initial_state)

#     total_elapsed = time.time() - total_start
#     logger.info("=" * 50)
#     logger.info(f"Pipeline complete | Total time: {total_elapsed:.2f}s")
#     logger.info("=" * 50)

#     gc.collect()
#     logger.debug("Memory cleaned up via gc.collect()")

#     return {
#         "query": final_state["query"],
#         "sub_questions": final_state["sub_questions"],
#         "report": final_state["report"],
#         "error": final_state.get("error", "")
#     }




from typing import TypedDict
from langgraph.graph import StateGraph, END
from agents.planner_agent import run_planner
from agents.websearch_agent import run_websearch
from agents.rag_agent import run_rag
from agents.analyst_agent import run_analyst
from agents.writer_agent import run_writer
from rag.memory import get_history_as_text, save_to_memory
from config.logger import get_logger
import time
import gc

logger = get_logger("graph")


class ResearchState(TypedDict):
    query: str
    session_id: str
    chat_history: str
    search_mode: str
    sub_questions: list[str]
    web_results: list[dict]
    rag_results: list[dict]
    analysis: str
    report: str
    error: str


def log_time(node_name: str, start: float):
    elapsed = time.time() - start
    logger.info(f"[{node_name}] completed in {elapsed:.2f}s")
    return elapsed


# def planner_node(state: ResearchState) -> dict:
#     logger.info("Planner node started")
#     start = time.time()
#     try:
#         sub_questions = run_planner(
#             query=state["query"],
#             chat_history=state.get("chat_history", "")
#         )
#         log_time("Planner", start)
#         return {"sub_questions": sub_questions}
#     except Exception as e:
#         log_time("Planner", start)
#         logger.error(f"Planner node error: {e}")
#         return {"error": f"Planner failed: {str(e)}"}


def planner_node(state: ResearchState) -> dict:
    logger.info("Planner node started")
    start = time.time()

    # Internal Docs Only — no need for sub-questions
    # Just use the original query directly
    if state.get("search_mode") == "Internal Docs Only":
        logger.info("Internal Docs mode — skipping sub-question generation")
        log_time("Planner", start)
        return {"sub_questions": [state["query"]]}

    try:
        sub_questions = run_planner(
            query=state["query"],
            chat_history=state.get("chat_history", "")
        )
        log_time("Planner", start)
        return {"sub_questions": sub_questions}
    except Exception as e:
        log_time("Planner", start)
        logger.error(f"Planner node error: {e}")
        return {"error": f"Planner failed: {str(e)}"}


def websearch_node(state: ResearchState) -> dict:
    if state.get("search_mode") == "Internal Docs Only":
        logger.info("Websearch skipped — Internal Docs Only mode")
        return {"web_results": []}

    logger.info("Websearch node started")
    start = time.time()
    try:
        results = run_websearch(state["sub_questions"])
        log_time("Web search", start)
        return {"web_results": results}
    except Exception as e:
        log_time("Web search", start)
        logger.error(f"Websearch node error: {e}")
        return {"error": f"Web search failed: {str(e)}"}


def rag_node(state: ResearchState) -> dict:
    if state.get("search_mode") == "Web Only":
        logger.info("RAG skipped — Web Only mode")
        return {"rag_results": []}

    logger.info("RAG node started")
    start = time.time()
    try:
        results = run_rag(state["sub_questions"])
        log_time("RAG", start)
        return {"rag_results": results}
    except Exception as e:
        log_time("RAG", start)
        logger.error(f"RAG node error: {e}")
        return {"error": f"RAG failed: {str(e)}"}


def analyst_node(state: ResearchState) -> dict:
    logger.info("Analyst node started")
    start = time.time()
    try:
        analysis = run_analyst(
            query=state["query"],
            web_results=state.get("web_results", []),
            rag_results=state.get("rag_results", [])
        )
        log_time("Analyst", start)
        return {"analysis": analysis}
    except Exception as e:
        log_time("Analyst", start)
        logger.error(f"Analyst node error: {e}")
        return {"error": f"Analyst failed: {str(e)}"}


def writer_node(state: ResearchState) -> dict:
    logger.info("Writer node started")
    start = time.time()
    try:
        report = run_writer(
            query=state["query"],
            analysis=state["analysis"]
        )
        log_time("Writer", start)
        return {"report": report}
    except Exception as e:
        log_time("Writer", start)
        logger.error(f"Writer node error: {e}")
        return {"error": f"Writer failed: {str(e)}"}


def should_continue(state: ResearchState) -> str:
    if state.get("error"):
        logger.error(f"Pipeline error: {state['error']}")
        return "end"
    return "continue"


def build_research_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_node)
    graph.add_node("websearch", websearch_node)
    graph.add_node("rag", rag_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("writer", writer_node)

    graph.set_entry_point("planner")

    graph.add_conditional_edges(
        "planner",
        should_continue,
        {"continue": "websearch", "end": END}
    )

    graph.add_edge("planner", "rag")
    graph.add_edge("websearch", "analyst")
    graph.add_edge("rag", "analyst")

    graph.add_conditional_edges(
        "analyst",
        should_continue,
        {"continue": "writer", "end": END}
    )

    graph.add_edge("writer", END)

    return graph.compile()


def run_research(
    query: str,
    session_id: str = "default",
    search_mode: str = "Both"
) -> dict:
    app = build_research_graph()

    # Load memory for this session
    chat_history = get_history_as_text(session_id)
    if chat_history:
        logger.info(f"Loaded memory for session: {session_id}")
        logger.debug(f"History preview: {chat_history[:100]}...")

    initial_state: ResearchState = {
        "query": query,
        "session_id": session_id,
        "chat_history": chat_history,
        "search_mode": search_mode,
        "sub_questions": [],
        "web_results": [],
        "rag_results": [],
        "analysis": "",
        "report": "",
        "error": ""
    }

    total_start = time.time()
    logger.info("=" * 50)
    logger.info(f"New research request: {query}")
    logger.info(f"Session: {session_id}")
    logger.info("=" * 50)

    final_state = app.invoke(initial_state)

    total_elapsed = time.time() - total_start
    logger.info("=" * 50)
    logger.info(f"Pipeline complete | Total time: {total_elapsed:.2f}s")
    logger.info("=" * 50)

    # Save to memory only if successful
    if not final_state.get("error") and final_state.get("report"):
        save_to_memory(
            session_id=session_id,
            query=query,
            report=final_state["report"]
        )

    gc.collect()

    return {
        "query": final_state["query"],
        "session_id": session_id,
        "sub_questions": final_state["sub_questions"],
        "report": final_state["report"],
        "error": final_state.get("error", "")
    }