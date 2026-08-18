"""
Central configuration for the ML Research Critic backend.

All values are read from environment variables so nothing sensitive
(like the Gemini API key) is ever hard-coded. Copy `.env.example` to
`.env` and fill in real values before running the server.
"""

import os
from functools import lru_cache

from dotenv import load_dotenv

# Load variables from a local .env file if one exists. In production
# (e.g. a hosting platform) the real environment variables take over
# and this call is a harmless no-op.
load_dotenv()


class Settings:
    """Application settings, populated once from the environment."""

    def __init__(self) -> None:
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        self.knowledge_dir: str = os.getenv("KNOWLEDGE_DIR", "../knowledge")

        # Comma-separated list of allowed CORS origins, e.g.
        # "http://localhost:5173,https://my-frontend.vercel.app"
        raw_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173")
        self.cors_origins: list[str] = [
            origin.strip() for origin in raw_origins.split(",") if origin.strip()
        ]

        # How many knowledge chunks to retrieve per request.
        self.retrieval_top_k: int = int(os.getenv("RETRIEVAL_TOP_K", "4"))

        # Max characters per knowledge chunk before splitting.
        self.chunk_size: int = int(os.getenv("CHUNK_SIZE", "1200"))
        self.chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "150"))

    @property
    def gemini_configured(self) -> bool:
        return bool(self.gemini_api_key)


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (loaded once per process)."""
    return Settings()
