"""Aggregate per-request results into the numbers that go in the README."""

from statistics import mean


def _p95(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))]


def summarize(rows: list[dict]) -> dict:
    """rows: one dict per request with generation fields plus optional checks and judge."""
    if not rows:
        raise ValueError("no rows to summarize")

    valid = [r for r in rows if r.get("plan") is not None]
    latencies = [r["latency_s"] for r in rows]
    costs = [r["cost_usd"] for r in rows if r.get("cost_usd") is not None]

    out = {
        "n": len(rows),
        "valid_plan_rate": len(valid) / len(rows),
        "latency_mean_s": round(mean(latencies), 3),
        "latency_p95_s": round(_p95(latencies), 3),
        # Null when any row has unknown cost, so a partial total is never shown as the real one.
        "total_cost_usd": round(sum(costs), 6) if len(costs) == len(rows) else None,
    }

    checked = [r["checks"] for r in valid if r.get("checks")]
    if checked:
        out["checks_pass_rate"] = {
            name: sum(c[name] for c in checked) / len(checked) for name in checked[0]
        }

    judged = [r["judge"]["scores"] for r in valid if r.get("judge")]
    if judged:
        out["judge_mean"] = {
            name: round(mean(s[name] for s in judged), 2) for name in judged[0]
        }
    return out
