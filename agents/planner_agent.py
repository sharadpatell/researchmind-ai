# from langchain_ollama import ChatOllama
# from langchain_core.prompts import ChatPromptTemplate
# from config.settings import settings
# from config.logger import get_logger
# import time

# logger = get_logger("planner")

# llm = ChatOllama(
#     model=settings.OLLAMA_MODEL,
#     base_url=settings.OLLAMA_BASE_URL,
#     temperature=0.3,
#     num_predict=512,
#     num_ctx=settings.OLLAMA_NUM_CTX
# )

# planner_prompt = ChatPromptTemplate.from_template("""
# You are a research planner. Given a research query, break it into
# 3 focused sub-questions that when answered together will
# fully address the main query.

# STRICT RULES:
# - Return ONLY English language
# - Return ONLY a numbered list
# - No explanations, no translations, no other languages
# - Maximum 3 sub-questions

# Research Query: {query}
# """)

# def run_planner(query: str) -> list[str]:
#     logger.debug(f"Planner received query: {query}")
#     start = time.time()

#     try:
#         chain = planner_prompt | llm
#         logger.debug("Invoking LLM for planning...")
#         response = chain.invoke({"query": query})

#         lines = response.content.strip().split("\n")
#         sub_questions = [
#             line.strip() for line in lines
#             if line.strip() and line[0].isdigit()
#         ]

#         elapsed = time.time() - start
#         logger.info(f"Planner LLM call took {elapsed:.2f}s")
#         logger.info(f"Generated {len(sub_questions)} sub-questions")
#         for i, q in enumerate(sub_questions, 1):
#             logger.debug(f"  Sub-question {i}: {q}")

#         return sub_questions

#     except Exception as e:
#         elapsed = time.time() - start
#         logger.error(f"Planner failed after {elapsed:.2f}s: {str(e)}", exc_info=True)
#         raise



from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from config.settings import settings
from config.logger import get_logger
import time

logger = get_logger("planner")

llm = ChatOllama(
    model=settings.OLLAMA_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0.3,
    num_predict=512,
    num_ctx=settings.OLLAMA_NUM_CTX
)

planner_prompt = ChatPromptTemplate.from_template("""
You are a research planner. Given a research query, break it into
3 focused sub-questions that when answered together will
fully address the main query.

STRICT RULES:
- Return ONLY English language
- Return ONLY a numbered list
- No explanations, no translations, no other languages
- Maximum 3 sub-questions

{chat_history}

Research Query: {query}
""")

def run_planner(query: str, chat_history: str = "") -> list[str]:
    logger.debug(f"Planner received query: {query}")
    start = time.time()

    try:
        chain = planner_prompt | llm
        logger.debug("Invoking LLM for planning...")
        response = chain.invoke({
            "query": query,
            "chat_history": f"Previous context:\n{chat_history}" if chat_history else ""
        })

        lines = response.content.strip().split("\n")
        sub_questions = [
            line.strip() for line in lines
            if line.strip() and line[0].isdigit()
        ]

        elapsed = time.time() - start
        logger.info(f"Planner LLM call took {elapsed:.2f}s")
        logger.info(f"Generated {len(sub_questions)} sub-questions")
        for i, q in enumerate(sub_questions, 1):
            logger.debug(f"  Sub-question {i}: {q}")

        return sub_questions

    except Exception as e:
        elapsed = time.time() - start
        logger.error(
            f"Planner failed after {elapsed:.2f}s: {str(e)}",
            exc_info=True
        )
        raise