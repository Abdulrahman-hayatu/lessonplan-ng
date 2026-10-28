import json

import pytest
from pydantic import ValidationError

from lessonplan.checks import run_checks
from lessonplan.config import cost_usd, load_models
from lessonplan.generate import generate
from lessonplan.schemas import LessonPlan, LessonRequest
from tests.conftest import VALID_PLAN


def test_generate_parses_valid_plan_and_costs_it(req, cfg, fake_client_factory, valid_plan_json):
    client = fake_client_factory(valid_plan_json, prompt_tokens=1000, completion_tokens=500)
    g = generate(req, cfg, client)
    assert g.error is None
    assert g.plan["title"] == VALID_PLAN["title"]
    assert g.cost_usd == pytest.approx((1000 * 1.0 + 500 * 2.0) / 1e6)
    assert client.calls[0]["response_format"] == {"type": "json_object"}


def test_generate_records_invalid_plan_as_error(req, cfg, fake_client_factory):
    g = generate(req, cfg, fake_client_factory(json.dumps({"title": "only a title"})))
    assert g.plan is None
    assert g.error.startswith("invalid plan")


def test_unknown_price_gives_null_cost(cfg):
    from dataclasses import replace

    assert cost_usd(10, 10, replace(cfg, input_cost_per_mtok=None)) is None


def test_checks_pass_on_good_plan(req):
    checks = run_checks(LessonPlan.model_validate(VALID_PLAN), req)
    assert all(checks.values()), checks


def test_timing_check_catches_wrong_total(req):
    plan = LessonPlan.model_validate(VALID_PLAN)
    plan.activities[1].minutes = 60
    assert run_checks(plan, req)["timing_matches_duration"] is False


@pytest.mark.parametrize("grade", ["JSS4", "Primary 7", "SS 1", "Grade 5"])
def test_invalid_grades_rejected(grade):
    with pytest.raises(ValidationError):
        LessonRequest(id="x", subject="Maths", grade=grade, topic="Fractions")


def test_seed_requests_and_model_config_load():
    from lessonplan.run_eval import load_requests
    from pathlib import Path

    assert len(load_requests(Path("eval/requests.jsonl"))) >= 6
    assert "groq-llama-70b" in load_models("configs/models.yaml")
