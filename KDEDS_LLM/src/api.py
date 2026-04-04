from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.llm_engine import KidneyLLMEngine


app = FastAPI(title="KDEDS LLM Service", version="0.1.0")
engine: KidneyLLMEngine | None = None


class AskRequest(BaseModel):
    question: str = Field(..., min_length=4)
    patient_context: dict | None = None


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    risk_flags: list[str]
    confidence_note: str
    disclaimer: str


@app.on_event("startup")
def startup_event() -> None:
    global engine
    engine = KidneyLLMEngine()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    if engine is None:
        raise HTTPException(status_code=503, detail="Engine is not ready")

    result = engine.ask(request.question, patient_context=request.patient_context)
    return AskResponse(**result.__dict__)
