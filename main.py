import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import users, contests, predictor, stats
from services.cache import redis_client
from models.database import engine, Base

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — gracefully handle missing DB
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✅ Database connected")
    except Exception as e:
        print(f"⚠️  Database unavailable (running without DB): {e}")
    yield
    # Shutdown
    try:
        await engine.dispose()
    except Exception:
        pass
    try:
        if redis_client.client:
            await redis_client.client.close()
    except Exception:
        pass


app = FastAPI(
    title="KontestHub API",
    description="Competitive Programming Rating Predictor",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api")
app.include_router(contests.router, prefix="/api")
app.include_router(predictor.router, prefix="/api")
app.include_router(stats.router, prefix="/api")


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "kontesthub-api"}
