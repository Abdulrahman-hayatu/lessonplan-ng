"""HTTP API around the generator.

    uvicorn api.main:app --reload

Stage 4 adds request logging to Postgres (serve/schema.sql) and the vLLM backend.
"""

import os
import uuid
from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from lessonplan.config import ModelConfig, load_models
from lessonplan.generate import generate
from lessonplan.schemas import GRADE_PATTERN, LessonPlan, LessonRequest

app = FastAPI(title="lessonplan-ng", version="0.1.0")


class GenerateBody(BaseModel):
    subject: str = Field(min_length=2, max_length=80)
    grade: str = Field(pattern=GRADE_PATTERN)
    topic: str = Field(min_length=2, max_length=200)
    duration_minutes: int = Field(default=40, ge=20, le=120)
    notes: str | None = Field(default=None, max_length=500)


class GenerateResponse(BaseModel):
    request_id: str
    model: str
    plan: LessonPlan
    latency_s: float
    cost_usd: float | None


@lru_cache
def get_model() -> ModelConfig:
    name = os.environ.get("SERVE_MODEL", "groq-llama-70b")
    return load_models(os.environ.get("MODELS_CONFIG", "configs/models.yaml"))[name]


def get_client():
    return None  # generate() builds a real client; tests override this


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate_plan(
    body: GenerateBody,
    cfg: ModelConfig = Depends(get_model),
    client=Depends(get_client),
) -> GenerateResponse:
    req = LessonRequest(id=str(uuid.uuid4()), **body.model_dump())
    result = generate(req, cfg, client)
    if result.plan is None:
        raise HTTPException(status_code=502, detail=f"model returned an unusable plan: {result.error}")
    return GenerateResponse(
        request_id=req.id,
        model=cfg.name,
        plan=LessonPlan.model_validate(result.plan),
        latency_s=result.latency_s,
        cost_usd=result.cost_usd,
    )
