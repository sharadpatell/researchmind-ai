from langchain_huggingface import HuggingFaceEmbeddings
from config.logger import get_logger
import os
from langchain_ollama import OllamaEmbeddings


logger = get_logger("embedder")

# Tell HuggingFace to work fully offline after first download
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"

_embedder = None

# def get_embedder():
#     global _embedder
#     if _embedder is None:
#         logger.info("Loading embedder for first time...")
#         _embedder = HuggingFaceEmbeddings(
#             model_name="BAAI/bge-base-en-v1.5",
#             model_kwargs={"device": "cpu"},
#             encode_kwargs={"normalize_embeddings": True},
#             cache_folder="./models"  # cache locally in project
#         )
#         logger.info("Embedder loaded and cached")
#     else:
#         logger.debug("Using cached embedder")
#     return _embedder


def get_embedder():
    global _embedder
    if _embedder is None:
        logger.info("Loading Ollama embedder — mxbai-embed-large...")
        _embedder = OllamaEmbeddings(
            model="mxbai-embed-large:latest",
            base_url="http://127.0.0.1:11434"
        )
        logger.info("Ollama embedder loaded successfully")
    else:
        logger.debug("Using cached embedder instance")
    return _embedder