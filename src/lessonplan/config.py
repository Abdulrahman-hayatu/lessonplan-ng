"""Model registry loaded from configs/models.yaml.

Every backend (Groq, Hugging Face router, OpenAI, a local vLLM server) speaks the
OpenAI chat API, so one client covers all stages of the project.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class ModelConfig:
    name: str
    base_url: str
    model: str
    api_key_env: str
    # USD per million tokens. None means unknown: cost is reported as null, never guessed.
    input_cost_per_mtok: float | None = None
    output_cost_per_mtok: float | None = None
    json_mode: bool = True
    temperature: float = 0.3


def load_models(path: str | Path = "configs/models.yaml") -> dict[str, ModelConfig]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return {name: ModelConfig(name=name, **fields) for name, fields in raw["models"].items()}


def cost_usd(
    input_tokens: int | None,
    output_tokens: int | None,
    cfg: ModelConfig,
) -> float | None:
    if input_tokens is None or output_tokens is None:
        return None
    if cfg.input_cost_per_mtok is None or cfg.output_cost_per_mtok is None:
        return None
    return (input_tokens * cfg.input_cost_per_mtok + output_tokens * cfg.output_cost_per_mtok) / 1e6
