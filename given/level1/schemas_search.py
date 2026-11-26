from decimal import Decimal

from pydantic import BaseModel

from app.schemas.product import ProductOut


class SearchRequest(BaseModel):
    query: str | None = None
    max_price: Decimal | None = None


class SearchPage(BaseModel):
    items: list[ProductOut]
    page: int
    size: int
    total: int
    total_pages: int
