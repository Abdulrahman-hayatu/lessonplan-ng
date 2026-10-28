-- Request log for the /generate endpoint (Postgres).
CREATE TABLE IF NOT EXISTS generations (
    id              UUID PRIMARY KEY,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    model_name      TEXT NOT NULL,
    prompt_version  TEXT NOT NULL,
    subject         TEXT NOT NULL,
    grade           TEXT NOT NULL,
    topic           TEXT NOT NULL,
    duration_min    INTEGER NOT NULL,
    plan_valid      BOOLEAN NOT NULL,
    error           TEXT,
    latency_s       NUMERIC(8, 3) NOT NULL,
    input_tokens    INTEGER,
    output_tokens   INTEGER,
    cost_usd        NUMERIC(12, 8)
);

CREATE INDEX IF NOT EXISTS generations_model_time ON generations (model_name, created_at);
