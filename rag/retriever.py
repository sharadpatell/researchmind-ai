from langchain_chroma import Chroma
from rag.embedder import get_embedder

CHROMA_PATH = "./chroma_store"

def get_retriever(k: int = 4):
    embedder = get_embedder()

    vectorstore = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embedder
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )

    return retriever