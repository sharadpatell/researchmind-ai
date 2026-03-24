from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from config.settings import settings
from config.logger import get_logger
import time

logger = get_logger("writer")

llm = ChatOllama(
    model=settings.OLLAMA_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0.4,
    num_predict=512,
    num_ctx=settings.OLLAMA_NUM_CTX
)

writer_prompt = ChatPromptTemplate.from_template("""
You are a professional research report writer.
Write a concise research report in Markdown format.

Include:
- Executive Summary (2-3 sentences)
- Key Findings (bullet points)
- Conclusion

Keep it under 400 words.

Query: {query}
Analysis: {analysis}
""")

def run_writer(query: str, analysis: str) -> str:
    logger.debug(f"Writer received analysis of {len(analysis)} chars")
    start = time.time()

    try:
        chain = writer_prompt | llm
        logger.debug("Invoking LLM for report writing...")
        response = chain.invoke({
            "query": query,
            "analysis": analysis
        })

        elapsed = time.time() - start
        logger.info(f"Writer LLM call took {elapsed:.2f}s")
        logger.debug(f"Report output: {len(response.content)} chars")
        return response.content

    except Exception as e:
        elapsed = time.time() - start
        logger.error(
            f"Writer failed after {elapsed:.2f}s: {str(e)}",
            exc_info=True
        )
        raise