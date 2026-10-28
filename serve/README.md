# Stage 4: serving

## Model server

vLLM exposes an OpenAI-compatible API, so the existing client needs no code
change, only the `local-finetuned-3b` entry in `configs/models.yaml`:

```bash
vllm serve <base-model> --enable-lora \
  --lora-modules lessonplan-ng-3b=<path-or-hub-id-of-adapter> \
  --api-key "$VLLM_API_KEY" --port 8000
```

## Request log

`schema.sql` defines one table: every `/generate` call with its model, prompt
version, latency, tokens, cost and whether the plan was valid. This gives real
latency and cost numbers from live use, and the SQL queries for the write-up
(p95 latency by model, failure rate by subject, cost per day).

## Deployment

1. Docker Compose: `api`, `postgres` (vLLM runs on the GPU host or a hosted GPU).
2. Stretch: a Kubernetes Deployment + Service for the API, with liveness on `/health`.
3. Load test with a fixed concurrency and report throughput and p95 latency.
