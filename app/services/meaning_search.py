import json
import logging
import math

import httpx
from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import Product, State
from app.repositories.product_repository import ProductRepository
from app.schemas.search import SearchRequest
from app.services.embedding_client import EmbeddingClient
from app.services.search_service import SearchService

log = logging.getLogger("uvicorn.error")  # so the warning shows in the window of the catalog


class MeaningSearchService:
    def __init__(self, session: AsyncSession, embedder: EmbeddingClient, plain: SearchService):
        self.session = session
        self.embedder = embedder
        self.plain = plain

    async def search(self, text: str, k: int) -> list[dict]:
        """The numbers of the sentence against the saved numbers of every product. The closest k come back."""
        try:
            query = (await self.embedder.embed([text], "RETRIEVAL_QUERY"))[0]
        except httpx.HTTPError as error:
            # The numbers service is down or slow. The customer still gets an answer, from the plain search.
            log.warning("Meaning search failed (%s). Using the plain search.", error)
            page = await self.plain.search(SearchRequest(query=text, size=k))
            return [{"title": item["title"], "score": None} for item in page["items"]]
        stmt = select(Product).where(Product.state == State.ACTIVE, Product.embedding.is_not(None))
        hits = [{"title": product.title, "score": round(cosine(query, json.loads(product.embedding)), 2)}
                for product in await self.session.scalars(stmt)]
        hits.sort(key=lambda hit: hit["score"], reverse=True)
        return hits[:k]


def get_meaning_service(request: Request, db: AsyncSession = Depends(get_db)) -> MeaningSearchService:
    return MeaningSearchService(db, request.app.state.embedder, SearchService(ProductRepository(db)))


# The cosine function is missing on purpose. We type it in class, below this line.


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    length_a = math.sqrt(sum(x * x for x in a))
    length_b = math.sqrt(sum(y * y for y in b))
    return dot / (length_a * length_b)
