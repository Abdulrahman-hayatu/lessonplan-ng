#!/usr/bin/env python3
"""Deterministic, stratified dev/test split by subject × level.

Saves: eval/requests_dev.jsonl, eval/requests_test.jsonl
Records the split seed in eval/split_info.json.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

from lessonplan.schemas import LessonRequest


SPLIT_SEED = 42  # Fixed seed for reproducibility
DEV_FRACTION = 0.7  # 70% dev, 30% test


def split(path: Path) -> int:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    requests = [LessonRequest.model_validate_json(ln) for ln in lines]

    # Group by (subject, grade) for stratified split
    groups = defaultdict(list)
    for req in requests:
        groups[(req.subject, req.grade)].append(req)

    # Sort within each group for deterministic ordering
    for group in groups.values():
        group.sort(key=lambda r: r.id)

    dev = []
    test = []

    for (subject, grade), group in sorted(groups.items()):
        n = len(group)
        # Use consistent shuffling per group based on seed
        import random
        rng = random.Random(SPLIT_SEED + hash((subject, grade)) % (2**31))
        shuffled = list(group)
        rng.shuffle(shuffled)

        # Ensure at least 1 in dev and 1 in test if group has >1
        if n == 1:
            # Can't split a single item - put in dev, warn about test coverage
            dev.extend(shuffled)
            print(f"Warning: group {subject}/{grade} has only 1 item, putting in dev only")
        else:
            split_idx = max(1, int(n * DEV_FRACTION))
            split_idx = min(split_idx, n - 1)
            dev.extend(shuffled[:split_idx])
            test.extend(shuffled[split_idx:])

    # Write output files
    dev_path = Path("eval/requests_dev.jsonl")
    test_path = Path("eval/requests_test.jsonl")
    info_path = Path("eval/split_info.json")

    dev_path.write_text("\n".join(r.model_dump_json() for r in dev) + "\n", encoding="utf-8")
    test_path.write_text("\n".join(r.model_dump_json() for r in test) + "\n", encoding="utf-8")

    # Record split info
    info = {
        "seed": SPLIT_SEED,
        "dev_fraction": DEV_FRACTION,
        "n_total": len(requests),
        "n_dev": len(dev),
        "n_test": len(test),
        "dev_subject_grade_counts": {
            f"{s}/{g}": sum(1 for r in dev if r.subject == s and r.grade == g)
            for (s, g) in groups
        },
        "test_subject_grade_counts": {
            f"{s}/{g}": sum(1 for r in test if r.subject == s and r.grade == g)
            for (s, g) in groups
        },
    }
    info_path.write_text(json.dumps(info, indent=2), encoding="utf-8")

    print(f"Split complete (seed={SPLIT_SEED}, dev={DEV_FRACTION}):")
    print(f"  Dev:  {len(dev)} requests -> {dev_path}")
    print(f"  Test: {len(test)} requests -> {test_path}")
    print(f"  Info: {info_path}")

    return 0


if __name__ == "__main__":
    path = Path("eval/requests.jsonl")
    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)
    sys.exit(split(path))