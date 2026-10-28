"""Generate, check and judge every request in the eval set for one model.

    python -m lessonplan.run_eval --model groq-llama-70b --limit 5
    python -m lessonplan.run_eval --model groq-llama-70b --judge groq-judge

Writes results/<model>.jsonl (one row per request) and results/<model>.summary.json.
"""

import argparse
import json
from pathlib import Path

from lessonplan.checks import run_checks
from lessonplan.config import load_models
from lessonplan.generate import generate, make_client
from lessonplan.judge import judge, load_rubric
from lessonplan.schemas import LessonPlan, LessonRequest
from lessonplan.summary import summarize


def load_requests(path: Path, limit: int | None = None) -> list[LessonRequest]:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    reqs = [LessonRequest.model_validate_json(ln) for ln in lines]
    return reqs[:limit] if limit else reqs


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="name from configs/models.yaml")
    ap.add_argument("--judge", help="judge model name; omit to skip judging")
    ap.add_argument("--requests", type=Path, default=Path("eval/requests.jsonl"))
    ap.add_argument("--rubric", type=Path, default=Path("eval/rubric.yaml"))
    ap.add_argument("--models-config", type=Path, default=Path("configs/models.yaml"))
    ap.add_argument("--out-dir", type=Path, default=Path("results"))
    ap.add_argument("--limit", type=int, help="only the first N requests (smoke test)")
    args = ap.parse_args()

    models = load_models(args.models_config)
    gen_cfg = models[args.model]
    gen_client = make_client(gen_cfg)
    judge_cfg = models[args.judge] if args.judge else None
    judge_client = make_client(judge_cfg) if judge_cfg else None
    rubric = load_rubric(args.rubric) if judge_cfg else None

    reqs = load_requests(args.requests, args.limit)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rows_path = args.out_dir / f"{args.model}.jsonl"

    rows = []
    with rows_path.open("w", encoding="utf-8") as f:
        for i, req in enumerate(reqs, 1):
            row = generate(req, gen_cfg, gen_client).to_dict()
            if row["plan"] is not None:
                plan = LessonPlan.model_validate(row["plan"])
                row["checks"] = run_checks(plan, req)
                if judge_cfg:
                    try:
                        row["judge"] = judge(plan, req, rubric, judge_cfg, judge_client)
                    except (ValueError, KeyError, json.JSONDecodeError) as exc:
                        # Logged, not hidden: a broken judgement is excluded from judge_mean.
                        row["judge_error"] = str(exc)
            rows.append(row)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            status = "ok" if row["plan"] is not None else row["error"]
            print(f"[{i}/{len(reqs)}] {req.id}: {status} ({row['latency_s']}s)")

    summary = summarize(rows)
    (args.out_dir / f"{args.model}.summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
