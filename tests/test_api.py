import json

from fastapi.testclient import TestClient

from api.main import app, get_client, get_model
from tests.conftest import VALID_PLAN, FakeClient


def _client(cfg, content):
    app.dependency_overrides[get_model] = lambda: cfg
    app.dependency_overrides[get_client] = lambda: FakeClient(content)
    return TestClient(app)


def teardown_function():
    app.dependency_overrides.clear()


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_generate_returns_plan(cfg):
    resp = _client(cfg, json.dumps(VALID_PLAN)).post(
        "/generate", json={"subject": "Basic Science", "grade": "JSS1", "topic": "Living things"}
    )
    assert resp.status_code == 200
    assert resp.json()["plan"]["title"] == VALID_PLAN["title"]


def test_generate_unusable_model_output_is_502(cfg):
    resp = _client(cfg, "not json").post(
        "/generate", json={"subject": "Basic Science", "grade": "JSS1", "topic": "Living things"}
    )
    assert resp.status_code == 502


def test_bad_grade_is_422(cfg):
    resp = _client(cfg, "{}").post(
        "/generate", json={"subject": "Maths", "grade": "Grade 9", "topic": "Fractions"}
    )
    assert resp.status_code == 422
