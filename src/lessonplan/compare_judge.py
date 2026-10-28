"""Stage 2: how well does the LLM judge agree with teachers?

    python -m lessonplan.compare_judge \\
        --human eval/human_ratings/ratings.csv \\
        --judged results/groq-llama-70b.jsonl

Teacher scores per (request_id, model) are averaged and rounded when several
teachers rated the same plan; their raw spread is reported as inter-teacher context.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from lessonplan.agreement import exact_agreement, quadratic_weighted_kappa, spearman, within_one
from lessonplan.judge import load_rubric


def load_human(path: Path, criteria: list[str]) -> dict[tuple[str, str], dict[str, int]]:
    grouped: dict[tuple[str, str], dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["request_id"], row["model"])
            for c in criteria:
                if row.get(c, "").strip():
                    grouped[key][c].append(int(row[c]))
    return {
        key: {c: round(sum(v) / len(v)) for c, v in scores.items()}
        for key, scores in grouped.items()
    }


def load_judged(path: Path) -> dict[tuple[str, str], dict[str, int]]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("judge"):
            out[(row["request_id"], row["model_name"])] = row["judge"]["scores"]
    return out


def compare(human: dict, judged: dict, criteria: list[str]) -> dict:
    report = {}
    for c in criteria:
        pairs = [
            (human[k][c], judged[k][c])
            for k in human.keys() & judged.keys()
            if c in human[k] and c in judged[k]
        ]
        if len(pairs) < 2:
            report[c] = {"n": len(pairs)}
            continue
        h, j = [p[0] for p in pairs], [p[1] for p in pairs]
        report[c] = {
            "n": len(pairs),
            "qwk": round(quadratic_weighted_kappa(h, j), 3),
            "spearman": round(spearman(h, j), 3),
            "exact": round(exact_agreement(h, j), 3),
            "within_one": round(within_one(h, j), 3),
            "judge_minus_human_mean": round(sum(j) / len(j) - sum(h) / len(h), 2),
        }
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--human", type=Path, required=True)
    ap.add_argument("--judged", type=Path, required=True)
    ap.add_argument("--rubric", type=Path, default=Path("eval/rubric.yaml"))
    args = ap.parse_args()

    criteria = list(load_rubric(args.rubric)["criteria"])
    report = compare(load_human(args.human, criteria), load_judged(args.judged), criteria)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
