from fastapi import FastAPI
from contextlib import asynccontextmanager
from db.session import create_db_and_tables
from api.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(
    title="AI Tutor + Evaluator",
    description="RAG-powered multi-agent tutoring system with Human-in-the-Loop",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router, prefix="/api/v1")

@app.get("/health")
def health():
    return {"status": "ok"}
