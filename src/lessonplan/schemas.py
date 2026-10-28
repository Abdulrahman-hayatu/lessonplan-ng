"""Data contracts shared by generation, evaluation and the API."""

from pydantic import BaseModel, Field

# Nigerian class names: Primary 1-6, JSS1-3, SS1-3.
GRADE_PATTERN = r"^(Primary [1-6]|JSS[1-3]|SS[1-3])$"


class LessonRequest(BaseModel):
    """What a teacher asks for. One line of eval/requests.jsonl."""

    id: str
    subject: str = Field(min_length=2, max_length=80)
    grade: str = Field(pattern=GRADE_PATTERN)
    topic: str = Field(min_length=2, max_length=200)
    duration_minutes: int = Field(default=40, ge=20, le=120)
    # Reference into the NERDC scheme of work (e.g. term and week). Fill from the
    # official document; leave null rather than guessing.
    curriculum_ref: str | None = None
    notes: str | None = Field(default=None, max_length=500)


class Activity(BaseModel):
    stage: str  # e.g. "Introduction", "Development", "Conclusion"
    minutes: int = Field(ge=1)
    description: str = Field(min_length=10)


class LessonPlan(BaseModel):
    """What the model must return. Parsed straight from its JSON output."""

    title: str
    objectives: list[str] = Field(min_length=1)
    prior_knowledge: list[str] = Field(default_factory=list)
    materials: list[str] = Field(default_factory=list)
    activities: list[Activity] = Field(min_length=1)
    assessment_questions: list[str] = Field(min_length=1)
    homework: str | None = None
