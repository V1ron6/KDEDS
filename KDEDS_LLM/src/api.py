from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.config import settings
from src.llm_engine import DISCLAIMER, KidneyLLMEngine, build_transformers_generator


@asynccontextmanager
async def lifespan(app: FastAPI):
    generator = build_transformers_generator(settings.model_name) if settings.use_generation else None
    app.state.engine = KidneyLLMEngine(generator=generator)
    yield


app = FastAPI(title="KDEDS LLM Service", version="0.2.0", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=4, max_length=600)
    patient_context: dict[str, Any] | None = None


class CitationModel(BaseModel):
    n: int
    entry_id: str
    source_id: str
    title: str
    publisher: str
    url: str
    locator: str
    topic: str
    passage: str
    score: float


class AskResponse(BaseModel):
    answer: str
    mode: str
    sources: list[CitationModel]
    risk_flags: list[str]
    confidence_note: str
    disclaimer: str = DISCLAIMER


def _engine() -> KidneyLLMEngine:
    engine = getattr(app.state, "engine", None)
    if engine is None:
        raise HTTPException(status_code=503, detail="Engine is not ready")
    return engine


@app.get("/health")
def health() -> dict:
    engine = _engine()
    return {
        "status": "ok",
        "kb_entries": len(engine.kb.entries),
        "kb_sources": len(engine.kb.sources),
        "generation": engine.generator is not None,
    }


@app.get("/sources")
def sources() -> list[dict]:
    return [vars(s) for s in _engine().kb.sources.values()]


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    result = _engine().ask(request.question, patient_context=request.patient_context)
    return AskResponse(
        answer=result.answer,
        mode=result.mode,
        sources=[vars(c) for c in result.sources],
        risk_flags=result.risk_flags,
        confidence_note=result.confidence_note,
        disclaimer=result.disclaimer,
    )
