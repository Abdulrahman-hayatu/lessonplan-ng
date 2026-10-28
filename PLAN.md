# Project plan

Four stages, each one finished and published before the next starts. Each stage
on its own is something to show in an interview.

## Stage 1: eval set and baseline (week 1-2)

**Build**
- Grow `eval/requests.jsonl` from 6 seeds to **150+ requests**: at least 8 subjects,
  every level (Primary, JSS, SS), mixed durations (35, 40, 80 minutes), and 15-20
  requests with teacher notes ("no laboratory", "large class of 70", "mixed ability").
- Take topics from the public NERDC schemes of work and fill `curriculum_ref`
  from the document. Never guess a reference.
- Split once into `dev` (tune prompts on this) and `test` (touch only for final
  numbers), stratified by subject and level. Record the split seed.
- Run the baseline: `run_eval --model groq-llama-70b --judge groq-judge`.

**Done when**
- 150+ validated requests, split committed.
- Baseline summary committed: valid-plan rate, check pass rates, judge means,
  mean and p95 latency, cost per plan.
- README stage table updated with the baseline numbers.

## Stage 2: does the judge agree with teachers? (week 2-3)

**Build**
- Pick 40 plans from the dev split, balanced across subjects and spread of judge scores.
- Ask 3-5 teachers to rate them with `eval/rubric.yaml`, using
  `eval/human_ratings/ratings_template.csv`. Two teachers per plan if possible,
  so inter-teacher agreement gives a ceiling for the judge.
- Run `compare_judge`. Report QWK per criterion, judge-minus-teacher bias, and
  the inter-teacher QWK alongside it.
- If a criterion's QWK is low, revise its anchors or judge prompt on dev data,
  then re-measure. Report both the first and final numbers.

**Done when**
- Agreement table committed, with an honest note on which criteria the judge
  can and can't be trusted for.
- Teachers' consent to use their ratings recorded (names not published).

## Stage 3: fine-tune a small model (week 3-5)

See [finetune/README.md](finetune/README.md).

**Done when**
- Comparison table on the **test split**: 70B API model vs base 3B vs fine-tuned
  3B, on judge scores (only trusted criteria), check pass rates, valid-plan rate,
  p95 latency and cost per 1,000 plans.
- Model and adapter published on the Hugging Face Hub with a model card.

## Stage 4: serve it properly (week 5-6)

See [serve/README.md](serve/README.md).

**Done when**
- Fine-tuned model served by vLLM behind the FastAPI app, requests logged to
  Postgres, deployable with one command (Docker Compose; Kubernetes manifest as
  a stretch goal).
- Load test result: throughput and p95 latency at a stated concurrency.
- Write-up published (blog or LinkedIn) with the headline result.

## CV bullets to fill in as results land

- Built an open lesson-plan generator and evaluation harness for the Nigerian
  curriculum: [N]-request eval set, 7-criterion rubric, deterministic checks and
  an LLM judge with QWK [X] against teacher ratings.
- Fine-tuned a 3B model with LoRA that reached [X]% of a 70B model's rubric
  score at [N]x lower cost per plan; served with vLLM at p95 [X] ms.
