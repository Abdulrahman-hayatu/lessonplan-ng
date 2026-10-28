import json

import pytest

from lessonplan.compare_judge import compare
from lessonplan.judge import judge, load_rubric, parse_judgement
from lessonplan.schemas import LessonPlan
from lessonplan.summary import summarize
from tests.conftest import VALID_PLAN

RUBRIC = load_rubric("eval/rubric.yaml")
CRITERIA = list(RUBRIC["criteria"])


def test_rubric_has_anchors_for_every_criterion():
    for key, c in RUBRIC["criteria"].items():
        assert c["question"], key
        assert {1, 3, 5} <= set(c["anchors"]), key


def test_judge_round_trip(req, cfg, fake_client_factory):
    raw = json.dumps({"scores": {c: 4 for c in CRITERIA}, "rationale": {}})
    out = judge(LessonPlan.model_validate(VALID_PLAN), req, RUBRIC, cfg, fake_client_factory(raw))
    assert out["scores"] == {c: 4 for c in CRITERIA}


def test_judge_rejects_missing_criterion():
    raw = json.dumps({"scores": {CRITERIA[0]: 3}})
    with pytest.raises(ValueError, match="expected"):
        parse_judgement(raw, RUBRIC)


def test_judge_rejects_out_of_range_score():
    raw = json.dumps({"scores": {c: 6 for c in CRITERIA}})
    with pytest.raises(ValueError, match="out of range"):
        parse_judgement(raw, RUBRIC)


def test_summary_counts_invalid_plans_and_keeps_unknown_cost_null():
    rows = [
        {"plan": VALID_PLAN, "latency_s": 1.0, "cost_usd": 0.001,
         "checks": {"a": True}, "judge": {"scores": {"usability": 4}}},
        {"plan": None, "latency_s": 3.0, "cost_usd": None},
    ]
    s = summarize(rows)
    assert s["valid_plan_rate"] == 0.5
    assert s["total_cost_usd"] is None
    assert s["judge_mean"] == {"usability": 4}
    assert s["checks_pass_rate"] == {"a": 1.0}


def test_compare_reports_agreement_per_criterion():
    human = {("r1", "m"): {"usability": 4}, ("r2", "m"): {"usability": 2}, ("r3", "m"): {"usability": 5}}
    judged = {("r1", "m"): {"usability": 4}, ("r2", "m"): {"usability": 3}, ("r3", "m"): {"usability": 5}}
    report = compare(human, judged, ["usability"])["usability"]
    assert report["n"] == 3
    assert report["exact"] == pytest.approx(0.667, abs=1e-3)
    assert report["judge_minus_human_mean"] == pytest.approx(0.33, abs=1e-2)
