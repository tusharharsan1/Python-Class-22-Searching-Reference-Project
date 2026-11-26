from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import AppError
from app.core.handlers import handle_app_error
from app.db.database import engine, get_db
from app.routers import products, search
from app.services.ai_service import AiService
from app.services.embedding_client import EmbeddingClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    # one client for Groq, made once, closed once. It has its own time limits.
    groq_http = httpx.AsyncClient(timeout=httpx.Timeout(4.0, connect=1.0))
    app.state.ai = AiService(groq_http, settings.groq_api_key, settings.groq_url)
    app.state.embedder = EmbeddingClient(settings.gemini_api_key)
    yield
    await groq_http.aclose()
    await app.state.embedder.close()
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(search.router, prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.add_exception_handler(AppError, handle_app_error)


@app.get("/health")
async def health(request: Request, db: AsyncSession = Depends(get_db)):
    await db.execute(text("SELECT 1"))
    friends = {"groq": request.app.state.ai.breaker.state}
    return {"status": "ok", "supplier": settings.supplier_base_url, "database": "up", "breakers": friends}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", reload=True)
