"""Generate one lesson plan and record what it cost."""

import os
import time
from dataclasses import asdict, dataclass

from openai import OpenAI
from pydantic import ValidationError

from lessonplan.config import ModelConfig, cost_usd
from lessonplan.prompts import PROMPT_VERSION, SYSTEM_PROMPT, build_user_prompt
from lessonplan.schemas import LessonPlan, LessonRequest


@dataclass
class Generation:
    request_id: str
    model_name: str
    prompt_version: str
    raw: str
    plan: dict | None
    error: str | None
    latency_s: float
    input_tokens: int | None
    output_tokens: int | None
    cost_usd: float | None

    def to_dict(self) -> dict:
        return asdict(self)


def make_client(cfg: ModelConfig) -> OpenAI:
    key = os.environ.get(cfg.api_key_env)
    if not key:
        raise RuntimeError(f"Set {cfg.api_key_env} to use model '{cfg.name}'")
    return OpenAI(base_url=cfg.base_url, api_key=key)


def generate(req: LessonRequest, cfg: ModelConfig, client: OpenAI | None = None) -> Generation:
    client = client or make_client(cfg)
    kwargs = {}
    if cfg.json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    start = time.perf_counter()
    resp = client.chat.completions.create(
        model=cfg.model,
        temperature=cfg.temperature,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(req)},
        ],
        **kwargs,
    )
    latency = time.perf_counter() - start

    raw = resp.choices[0].message.content or ""
    usage = getattr(resp, "usage", None)
    in_tok = getattr(usage, "prompt_tokens", None)
    out_tok = getattr(usage, "completion_tokens", None)

    # A plan that doesn't parse is a failed generation, not a zero score:
    # it is counted separately in the summary.
    plan, error = None, None
    try:
        plan = LessonPlan.model_validate_json(raw).model_dump()
    except ValidationError as exc:
        error = f"invalid plan: {exc.error_count()} validation error(s)"

    return Generation(
        request_id=req.id,
        model_name=cfg.name,
        prompt_version=PROMPT_VERSION,
        raw=raw,
        plan=plan,
        error=error,
        latency_s=round(latency, 3),
        input_tokens=in_tok,
        output_tokens=out_tok,
        cost_usd=cost_usd(in_tok, out_tok, cfg),
    )
