from tavily import TavilyClient
from config.settings import settings
from config.logger import get_logger
import time

logger = get_logger("websearch")

client = TavilyClient(api_key=settings.TAVILY_API_KEY)

def run_websearch(questions: list[str]) -> list[dict]:
    logger.debug(f"Web search started for {len(questions)} questions")
    total_start = time.time()
    results = []

    for question in questions:
        q_start = time.time()
        logger.debug(f"Searching: {question}")

        for attempt in range(3):
            try:
                response = client.search(
                    query=question,
                    search_depth="basic",
                    max_results=3
                )

                count_before = len(results)
                for item in response.get("results", []):
                    results.append({
                        "question": question,
                        "source": item.get("url", ""),
                        "content": item.get("content", "")
                    })

                added = len(results) - count_before
                q_elapsed = time.time() - q_start
                logger.debug(
                    f"  Got {added} results for '{question}' "
                    f"in {q_elapsed:.2f}s"
                )
                break

            except Exception as e:
                logger.warning(
                    f"Attempt {attempt+1}/3 failed for '{question}': {e}"
                )
                if attempt < 2:
                    logger.debug("Retrying in 2 seconds...")
                    time.sleep(2)
                else:
                    logger.error(
                        f"All 3 attempts failed for: {question}"
                    )

    total_elapsed = time.time() - total_start
    logger.info(
        f"Web search complete — {len(results)} results "
        f"in {total_elapsed:.2f}s"
    )
    return results