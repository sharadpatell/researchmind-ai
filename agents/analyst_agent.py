from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from config.settings import settings
from config.logger import get_logger
import time

logger = get_logger("analyst")

llm = ChatOllama(
    model=settings.OLLAMA_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0.2,
    num_predict=512,
    num_ctx=settings.OLLAMA_NUM_CTX
)

analyst_prompt = ChatPromptTemplate.from_template("""
You are a senior research analyst. You have been given web search results
and internal document results for a research query.

Your job is to:
1. Cross-reference both sources
2. Identify key insights
3. Remove duplicate or irrelevant information
4. Summarize findings in clear bullet points

Original Query: {query}

Web Search Results:
{web_results}

Internal Document Results:
{rag_results}

Provide a structured analysis with key findings only.
""")

def run_analyst(query, web_results, rag_results) -> str:
    logger.debug(
        f"Analyst received {len(web_results)} web + "
        f"{len(rag_results)} RAG results"
    )
    start = time.time()

    web_text = "\n\n".join([
        f"Source: {r['source']}\n{r['content'][:300]}"
        for r in web_results[:4]
    ])

    rag_text = "\n\n".join([
        f"Source: {r['source']}\n{r['content'][:300]}"
        for r in rag_results[:3]
    ])

    logger.debug(
        f"Context prepared — web: {len(web_text)} chars | "
        f"rag: {len(rag_text)} chars"
    )

    try:
        chain = analyst_prompt | llm
        logger.debug("Invoking LLM for analysis...")
        response = chain.invoke({
            "query": query,
            "web_results": web_text,
            "rag_results": rag_text
        })

        elapsed = time.time() - start
        logger.info(f"Analyst LLM call took {elapsed:.2f}s")
        logger.debug(f"Analysis output: {len(response.content)} chars")
        return response.content

    except Exception as e:
        elapsed = time.time() - start
        logger.error(
            f"Analyst failed after {elapsed:.2f}s: {str(e)}",
            exc_info=True
        )
        raise