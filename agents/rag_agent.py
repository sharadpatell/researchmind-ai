from rag.retriever import get_retriever
from config.logger import get_logger
import time

logger = get_logger("rag")

def run_rag(questions: list[str]) -> list[dict]:
    logger.debug(f"RAG retrieval started for {len(questions)} questions")
    total_start = time.time()
    results = []

    try:
        retriever_start = time.time()
        retriever = get_retriever(k=4)
        logger.debug(
            f"Retriever loaded in {time.time() - retriever_start:.2f}s"
        )

        for question in questions:
            q_start = time.time()
            logger.debug(f"Retrieving for: {question}")
            docs = retriever.invoke(question)

            for i, doc in enumerate(docs):
                source = doc.metadata.get("source", "internal document")
                preview = doc.page_content[:150].replace("\n", " ")
                logger.info(
                    f"  Chunk {i+1} | source: {source} | "
                    f"preview: {preview}..."
                )
                results.append({
                    "question": question,
                    "source": source,
                    "content": doc.page_content
                })

            q_elapsed = time.time() - q_start
            logger.debug(
                f"  Got {len(docs)} docs for '{question}' "
                f"in {q_elapsed:.2f}s"
            )

        total_elapsed = time.time() - total_start
        logger.info(
            f"RAG complete — {len(results)} chunks "
            f"in {total_elapsed:.2f}s"
        )
        return results

    except Exception as e:
        elapsed = time.time() - total_start
        logger.error(
            f"RAG failed after {elapsed:.2f}s: {str(e)}",
            exc_info=True
        )
        raise