from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    TAVILY_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:latest"
    OLLAMA_NUM_CTX: int = 2048
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    OLLAMA_EMBED_MODEL: str = "mxbai-embed-large:latest"
    APP_ENV: str = "development"

    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()