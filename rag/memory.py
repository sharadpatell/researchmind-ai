from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from config.logger import get_logger

logger = get_logger("memory")

_memory_store: dict[str, InMemoryChatMessageHistory] = {}


def get_memory(session_id: str = "default") -> InMemoryChatMessageHistory:
    if session_id not in _memory_store:
        logger.info(f"Creating new memory for session: {session_id}")
        _memory_store[session_id] = InMemoryChatMessageHistory()
    else:
        logger.debug(f"Using existing memory for session: {session_id}")
    return _memory_store[session_id]


def save_to_memory(
    session_id: str,
    query: str,
    report: str
) -> None:
    memory = get_memory(session_id)
    condensed = report[:500] if len(report) > 500 else report

    memory.add_message(HumanMessage(content=query))
    memory.add_message(AIMessage(content=condensed))

    # Keep only last 3 exchanges (6 messages)
    if len(memory.messages) > 6:
        memory.messages = memory.messages[-6:]

    logger.info(
        f"Saved to memory — session: {session_id} | "
        f"messages: {len(memory.messages)}"
    )


def get_history_as_text(session_id: str = "default") -> str:
    memory = get_memory(session_id)
    messages = memory.messages

    if not messages:
        return ""

    parts = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            parts.append(f"User: {msg.content}")
        elif isinstance(msg, AIMessage):
            parts.append(f"Assistant: {msg.content}")

    history_text = "\n".join(parts)
    logger.debug(f"Retrieved history — {len(messages)} messages")
    return history_text


def clear_memory(session_id: str = "default") -> None:
    if session_id in _memory_store:
        _memory_store[session_id].clear()
        logger.info(f"Memory cleared for session: {session_id}")


def list_sessions() -> list[str]:
    return list(_memory_store.keys())