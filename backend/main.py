import os
from contextlib import asynccontextmanager
from pathlib import Path

import asyncpg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse

from api.routes.pets import router as pets_router
from api.routes.users import router as users_router

load_dotenv(Path(__file__).resolve().parents[1] / ".env.development.local")


@asynccontextmanager
async def lifespan(app: FastAPI):
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is required")

    app.state.pool = await asyncpg.create_pool(dsn=database_url)
    try:
        yield
    finally:
        await app.state.pool.close()


app = FastAPI(
    title="Pet Registry API",
    description="API регистрации пользователей и управления записями о домашних животных.",
    version="2.0.0",
    lifespan=lifespan,
)

# Разрешаем обращаться к API из dashboard.html, открытого напрямую как file://.
# В таком случае браузер передаёт Origin: null. Для dashboard используется
# только локальный API; production-доступ следует ограничить конкретными origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["null"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(users_router)
app.include_router(pets_router)


@app.get("/dashboard", include_in_schema=False)
async def dashboard() -> FileResponse:
    """Standalone HTML dashboard, served by the same origin as the API."""
    return FileResponse(
        Path(__file__).resolve().parent / "static" / "dashboard.html",
        media_type="text/html",
    )


@app.get("/health", include_in_schema=False)
async def health_check(request: Request) -> dict[str, str]:
    """Return success only when the API can query PostgreSQL."""
    try:
        await request.app.state.pool.fetchval("SELECT 1")
    except Exception as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error
    return {"status": "ok", "database": "connected"}


@app.get("/", include_in_schema=False)
async def api_home() -> RedirectResponse:
    return RedirectResponse(url="/docs")
