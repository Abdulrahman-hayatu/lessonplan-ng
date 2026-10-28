"""Prompts for the generator. Version them: a prompt change is a model change."""

import json

from lessonplan.schemas import LessonPlan, LessonRequest

PROMPT_VERSION = "v1"

SYSTEM_PROMPT = (
    "You are an experienced Nigerian classroom teacher who writes lesson plans "
    "that follow the NERDC curriculum. Plans must be accurate, suitable for the "
    "stated class, use examples familiar to Nigerian pupils, and be usable by a "
    "teacher with little or no editing. Reply with JSON only."
)


def build_user_prompt(req: LessonRequest) -> str:
    schema = json.dumps(LessonPlan.model_json_schema(), indent=None)
    lines = [
        f"Subject: {req.subject}",
        f"Class: {req.grade}",
        f"Topic: {req.topic}",
        f"Lesson length: {req.duration_minutes} minutes",
    ]
    if req.curriculum_ref:
        lines.append(f"Curriculum reference: {req.curriculum_ref}")
    if req.notes:
        lines.append(f"Teacher notes: {req.notes}")
    lines += [
        "",
        f"The activity minutes must add up to {req.duration_minutes}.",
        "Write 2 to 5 measurable objectives and at least 3 assessment questions.",
        f"Return a JSON object matching this schema: {schema}",
    ]
    return "\n".join(lines)
