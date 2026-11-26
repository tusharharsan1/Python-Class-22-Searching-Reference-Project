from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.repositories.product_repository import ProductRepository
from app.schemas.search import SearchPage, SearchRequest
from app.services.search_service import SearchService

router = APIRouter(prefix="/products/search", tags=["search"])


def get_search_service(db: AsyncSession = Depends(get_db)) -> SearchService:
    return SearchService(ProductRepository(db))


@router.post("", response_model=SearchPage)
async def search(request: SearchRequest, service: SearchService = Depends(get_search_service)):
    return await service.search(request)
