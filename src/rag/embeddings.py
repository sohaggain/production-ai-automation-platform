"""
Embedding provider abstraction. Swappable between OpenAI, Anthropic-compatible,
or local embedding models without touching retrieval/ingestion code.
"""
from src.core.config import get_settings


class EmbeddingProvider:
    def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class OpenAIEmbeddingProvider(EmbeddingProvider):
    def __init__(self, model: str = "text-embedding-3-small"):
        self.model = model
        self.settings = get_settings()

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not self.settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured — set it in .env to enable embeddings.")
        from openai import OpenAI

        client = OpenAI(api_key=self.settings.openai_api_key)
        response = client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in response.data]
