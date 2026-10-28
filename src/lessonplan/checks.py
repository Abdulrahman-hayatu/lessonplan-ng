"""Deterministic checks that run before the LLM judge.

They are free, instant and never disagree with themselves, so anything that can be
checked in code is checked here instead of being left to the judge.
"""

from lessonplan.schemas import LessonPlan, LessonRequest

TIMING_TOLERANCE_MIN = 5


def run_checks(plan: LessonPlan, req: LessonRequest) -> dict[str, bool]:
    total = sum(a.minutes for a in plan.activities)
    return {
        "timing_matches_duration": abs(total - req.duration_minutes) <= TIMING_TOLERANCE_MIN,
        "objectives_2_to_5": 2 <= len(plan.objectives) <= 5,
        "at_least_3_assessment_questions": len(plan.assessment_questions) >= 3,
        "has_intro_and_conclusion": len(plan.activities) >= 3,
        "no_empty_items": all(
            s.strip() for s in plan.objectives + plan.assessment_questions + plan.materials
        ),
    }
