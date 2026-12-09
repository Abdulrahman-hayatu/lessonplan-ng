# lessonplan-ng

An open lesson-plan generator for the Nigerian (NERDC) curriculum, with the
evaluation harness to prove whether its plans are any good, and whether a
small fine-tuned model can match a large API model at a fraction of the cost.

> **Status: stage 1 of 4 (scaffold).** No results yet. Every number this README
> reports will come from a committed `results/` file.

## Why

I built a lesson-plan generator inside a school management system at work: in
its pilot, about 100 teachers use it and over 80% report it cut their
content-creation time by about 60%. This repository is an independent, open
rebuild using only public curriculum material, so the method and the numbers
can be checked by anyone. It contains no code or data from that product.

The questions it answers:

1. **Quality:** how good are generated plans, scored against a rubric teachers agree with?
2. **Trust in the judge:** does an LLM judge agree with real teachers well enough to replace them for routine evaluation?
3. **Cost:** can a fine-tuned 3B model match a 70B API model, and at what cost per plan?

## How it works

```
request (subject, class, topic, minutes)
  └─> generator (any OpenAI-compatible backend: Groq, HF router, local vLLM)
        └─> LessonPlan JSON, validated by Pydantic   (invalid = counted failure)
              ├─> deterministic checks: timing adds up, 2-5 objectives, ≥3 questions
              └─> LLM judge: 7-criterion rubric with 1/3/5 anchors
                    └─> compared against teacher ratings (QWK, Spearman, exact, within-1)
```

Every run records latency, tokens and cost per plan. Unknown prices are
reported as null, never guessed.

## Stages

| Stage | Deliverable | Status |
|---|---|---|
| 1 | Eval set of 150+ requests across subjects and classes, rubric, baseline run | In progress |
| 2 | Teacher ratings on a sample; judge-teacher agreement report | Not started |
| 3 | LoRA fine-tune of a 3B model; quality vs cost vs latency comparison | Not started |
| 4 | vLLM serving, Postgres request log, container deployment | Not started |

Details and "done when" criteria for each stage: [PLAN.md](PLAN.md).

## Quick start

```bash
pip install -e ".[dev]"
pytest

# Stage 1: validate and split the eval set
python scripts/validate_eval_set.py
python scripts/split_eval_set.py   # creates eval/requests_dev.jsonl, eval/requests_test.jsonl

cp .env.example .env          # add GROQ_API_KEY
export $(cat .env | xargs)    # Windows PowerShell: set the variable manually

python -m lessonplan.run_eval --model groq-llama-70b --limit 2                    # smoke test
python -m lessonplan.run_eval --model groq-llama-70b --judge groq-judge           # full run
python -m lessonplan.compare_judge --human eval/human_ratings/ratings.csv \
                                   --judged results/groq-llama-70b.jsonl          # stage 2

uvicorn api.main:app --reload   # http://127.0.0.1:8000/docs
```

## Repository structure

```
src/lessonplan/
  schemas.py        LessonRequest / LessonPlan contracts (Nigerian class names validated)
  prompts.py        versioned generator prompt
  config.py         model registry + cost calculation
  generate.py       one plan, with latency, tokens and cost
  checks.py         deterministic checks run before the judge
  judge.py          rubric-based LLM judge, strict output validation
  agreement.py      QWK, Spearman, exact and within-one agreement (pure functions)
  summary.py        per-run aggregates
  run_eval.py       CLI: generate + check + judge the eval set
  compare_judge.py  CLI: judge vs teacher agreement
eval/
  requests.jsonl    eval set (6 seeds; stage 1 grows it to 150+)
  requests_dev.jsonl    dev split (tune prompts here)
  requests_test.jsonl   test split (touch only for final numbers)
  split_info.json       split seed and coverage counts
  rubric.yaml       7 criteria with anchors, shared by judge and teachers
  human_ratings/    teacher rating template
scripts/
  validate_eval_set.py    schema, uniqueness, coverage checks
  split_eval_set.py       stratified dev/test split by subject × grade
configs/models.yaml every backend in one place
api/main.py         FastAPI service
finetune/           stage 3 plan
serve/              stage 4 plan + Postgres schema
```

## Limitations

- Seed topics are common Nigerian curriculum topics but are not yet mapped to
  NERDC scheme-of-work references (`curriculum_ref` is null). Stage 1 fills these
  in from the official documents.
- An LLM judge is only as trustworthy as its measured agreement with teachers;
  until stage 2 reports that, judge scores are indicative only.

## Author

**Abdulrahman Hayatu Usman**, ML Engineer · [GitHub](https://github.com/Abdulrahman-Hayatu) · [LinkedIn](https://linkedin.com/in/abdulrahman-hayatu)
