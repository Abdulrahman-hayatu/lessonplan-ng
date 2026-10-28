import json
from types import SimpleNamespace

import pytest

from lessonplan.config import ModelConfig
from lessonplan.schemas import LessonRequest

VALID_PLAN = {
    "title": "Living and Non-living Things",
    "objectives": [
        "Pupils will be able to list five characteristics of living things.",
        "Pupils will be able to sort objects into living and non-living.",
    ],
    "prior_knowledge": ["Pupils have seen plants and animals around the school."],
    "materials": ["A potted plant", "A stone", "Pictures of a goat and a car"],
    "activities": [
        {"stage": "Introduction", "minutes": 5, "description": "Ask pupils what a goat can do that a stone cannot."},
        {"stage": "Development", "minutes": 25, "description": "Teach the characteristics of living things with local examples."},
        {"stage": "Conclusion", "minutes": 10, "description": "Pupils sort picture cards in groups and explain their choices."},
    ],
    "assessment_questions": [
        "Name three characteristics of living things.",
        "Is a moving car living? Explain.",
        "Give two examples of non-living things in your classroom.",
    ],
    "homework": "List five living and five non-living things in your compound.",
}


@pytest.fixture
def req() -> LessonRequest:
    return LessonRequest(
        id="bsc-jss1-001",
        subject="Basic Science",
        grade="JSS1",
        topic="Living and non-living things",
        duration_minutes=40,
    )


@pytest.fixture
def cfg() -> ModelConfig:
    return ModelConfig(
        name="fake",
        base_url="http://unused",
        model="fake-model",
        api_key_env="UNUSED",
        input_cost_per_mtok=1.0,
        output_cost_per_mtok=2.0,
    )


class FakeClient:
    """Stands in for openai.OpenAI: returns canned content, records calls."""

    def __init__(self, content: str, prompt_tokens: int = 1000, completion_tokens: int = 500):
        self.calls = []
        response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
            usage=SimpleNamespace(prompt_tokens=prompt_tokens, completion_tokens=completion_tokens),
        )

        def create(**kwargs):
            self.calls.append(kwargs)
            return response

        self.chat = SimpleNamespace(completions=SimpleNamespace(create=create))


@pytest.fixture
def fake_client_factory():
    return FakeClient


@pytest.fixture
def valid_plan_json() -> str:
    return json.dumps(VALID_PLAN)
