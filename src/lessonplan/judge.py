"""LLM-as-judge: score a lesson plan against eval/rubric.yaml.

The judge is only trusted after stage 2 shows it agrees with teachers
(see lessonplan.compare_judge).
"""

import json
from pathlib import Path

import yaml
from openai import OpenAI

from lessonplan.config import ModelConfig
from lessonplan.generate import make_client
from lessonplan.schemas import LessonPlan, LessonRequest


def load_rubric(path: str | Path = "eval/rubric.yaml") -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def build_judge_prompt(plan: LessonPlan, req: LessonRequest, rubric: dict) -> str:
    parts = [
        "Score this lesson plan against each criterion on a 1-5 scale, using the anchors.",
        f"Request: {req.model_dump_json(exclude={'id'})}",
        f"Plan: {plan.model_dump_json()}",
        "",
        "Criteria:",
    ]
    for key, c in rubric["criteria"].items():
        anchors = "; ".join(f"{score}: {text}" for score, text in sorted(c["anchors"].items()))
        parts.append(f"- {key}: {c['question']} Anchors: {anchors}")
    keys = ", ".join(rubric["criteria"])
    parts += [
        "",
        f'Return JSON: {{"scores": {{<criterion>: <int 1-5>}}, "rationale": {{<criterion>: <one sentence>}}}} '
        f"with exactly these criteria: {keys}.",
    ]
    return "\n".join(parts)


def parse_judgement(raw: str, rubric: dict) -> dict[str, int]:
    data = json.loads(raw)
    scores = data["scores"]
    expected = set(rubric["criteria"])
    if set(scores) != expected:
        raise ValueError(f"judge returned criteria {sorted(scores)}, expected {sorted(expected)}")
    for key, value in scores.items():
        if not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError(f"score for {key} out of range: {value!r}")
    return scores


def judge(
    plan: LessonPlan,
    req: LessonRequest,
    rubric: dict,
    cfg: ModelConfig,
    client: OpenAI | None = None,
) -> dict:
    client = client or make_client(cfg)
    resp = client.chat.completions.create(
        model=cfg.model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "You are a strict, fair reviewer of Nigerian lesson plans."},
            {"role": "user", "content": build_judge_prompt(plan, req, rubric)},
        ],
    )
    raw = resp.choices[0].message.content or ""
    return {"judge_model": cfg.name, "scores": parse_judgement(raw, rubric), "raw": raw}
