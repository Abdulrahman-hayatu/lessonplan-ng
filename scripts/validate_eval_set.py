#!/usr/bin/env python3
"""Validate eval/requests.jsonl: unique IDs, schema-valid, coverage by subject/level, flag null curriculum_ref."""

import json
import sys
from collections import Counter
from pathlib import Path

from lessonplan.schemas import LessonRequest


def validate(path: Path) -> int:
    """Validate the eval set. Returns exit code (0=ok, 1=errors)."""
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]

    # Parse and validate each request
    requests = []
    ids = []
    for i, ln in enumerate(lines, 1):
        try:
            req = LessonRequest.model_validate_json(ln)
        except Exception as exc:
            print(f"Line {i}: schema validation failed: {exc}")
            return 1
        requests.append(req)
        ids.append(req.id)

    # Check for duplicate IDs
    dup = [id_ for id_, count in Counter(ids).items() if count > 1]
    if dup:
        print(f"Duplicate IDs found: {dup}")
        return 1

    # Coverage counts
    by_subject = Counter(r.subject for r in requests)
    by_grade = Counter(r.grade for r in requests)
    by_subject_grade = Counter((r.subject, r.grade) for r in requests)

    # Null curriculum_ref
    null_refs = [r.id for r in requests if r.curriculum_ref is None]

    # Duration distribution
    durations = Counter(r.duration_minutes for r in requests)

    # Notes count
    with_notes = sum(1 for r in requests if r.notes)

    print("=== Eval Set Validation ===")
    print(f"Total requests: {len(requests)}")
    print(f"Unique IDs: {len(ids)} (duplicates: {len(dup)})")
    print()

    print("Subjects:")
    for subj, count in sorted(by_subject.items()):
        print(f"  {subj}: {count}")
    print()

    print("Grades:")
    for grade, count in sorted(by_grade.items()):
        print(f"  {grade}: {count}")
    print()

    print("Subject × Grade:")
    for (subj, grade), count in sorted(by_subject_grade.items()):
        print(f"  {subj} / {grade}: {count}")
    print()

    print("Durations:")
    for dur, count in sorted(durations.items()):
        print(f"  {dur} min: {count}")
    print()

    print(f"With teacher notes: {with_notes}")
    print(f"Null curriculum_ref: {len(null_refs)}")
    if null_refs:
        for id_ in null_refs:
            print(f"  {id_}")

    # Check constraints from PLAN.md
    errors = []
    if len(requests) < 150:
        errors.append(f"Only {len(requests)} requests (need 150+)")
    if len(by_subject) < 8:
        errors.append(f"Only {len(by_subject)} subjects (need 8+)")

    required_grades = {"Primary 1", "Primary 2", "Primary 3", "Primary 4", "Primary 5", "Primary 6",
                       "JSS1", "JSS2", "JSS3", "SS1", "SS2", "SS3"}
    missing_grades = required_grades - set(by_grade.keys())
    if missing_grades:
        errors.append(f"Missing grade levels: {sorted(missing_grades)}")

    if with_notes < 15:
        errors.append(f"Only {with_notes} requests with notes (need 15-20)")

    if errors:
        print()
        print("=== CONSTRAINT VIOLATIONS ===")
        for err in errors:
            print(f"  - {err}")
        return 1

    print()
    print("All checks passed!")
    return 0


if __name__ == "__main__":
    path = Path("eval/requests.jsonl")
    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)
    sys.exit(validate(path))